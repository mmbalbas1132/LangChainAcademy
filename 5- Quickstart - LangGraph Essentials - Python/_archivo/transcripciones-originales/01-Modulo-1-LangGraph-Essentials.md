# Módulo 1 · LangGraph Essentials (Python)

> **Curso:** Quickstart: LangGraph Essentials - Python (LangChain Academy)
> **Fuentes:** vídeos del curso, transcripciones oficiales (`Course-Transcripts.txt`), texto "Getting Set Up" y repositorio `langchain-ai/lca-langgraph-essentials` (carpeta `python/`). Página: https://academy.langchain.com/courses/take/langgraph-essentials-python
> **Nota de fidelidad:** el código es el de los notebooks del repositorio, **sin modificar** (se omite solo la celda auxiliar `doublecheck_env`, que únicamente imprime las claves enmascaradas). Los resúmenes salen de los vídeos y notebooks; las transcripciones están traducidas. Nada está inventado.

## Índice

| Lección | Tema | Notebook |
|---|---|---|
| L1 | Nodes (estado y nodos) | `L1_nodes.ipynb` |
| L2 | Edges (aristas y ejecución paralela) | `L2_edges.ipynb` |
| L3 | Conditional Edges | `L3-L4_cedges_memory.ipynb` |
| L4 | Memory (checkpointers) | `L3-L4_cedges_memory.ipynb` |
| L5 | Interrupt, Human in the Loop | `L5_interrupt.ipynb` |
| L6 | Application — flujo de soporte por email | `L6_EmailAgent.ipynb` |

> El vídeo de la lección «Introducción» del módulo está en el documento 00.

---

## L1 · Nodes (estado y nodos)

**Objetivos**
- Definir el estado de un grafo (TypedDict; también dataclass o Pydantic).
- Escribir un nodo como función que recibe el estado y devuelve una actualización.
- Construir, compilar, dibujar (Mermaid) e invocar un `StateGraph`.

**Contexto:** Lab 1: un grafo con un solo nodo y una lista de cadenas `nlist`.

**Ideas clave**
- El estado es el dato que fluye por el grafo; los nodos son funciones; las aristas dan el flujo de control. Los grafos en sí no tienen estado.
- `builder.add_node`, `add_edge(START, "A")`, `add_edge("A", END)`, `builder.compile()`.
- `graph.get_graph().draw_mermaid_png()` / `.draw_mermaid()` para visualizar.
- Sin reductor, el valor devuelto por un nodo **sobrescribe** la clave del estado.

**Código del notebook** (`L1_nodes.ipynb`)

```python
from IPython.display import Image, display
import operator
from typing import Annotated, Literal, TypedDict
from langgraph.graph import END, START, StateGraph
from langgraph.types import Command, interrupt
```

```python
class State(TypedDict):
    nlist: list[str]
```

```python
def node_a(state: State) -> State:
    print(f"node a is receiving {state['nlist']}")
    note = "Hello World from Node a"
    return(State(nlist = [note]))
```

```python
builder = StateGraph(State)
builder.add_node("a", node_a)
builder.add_edge(START, "a")
builder.add_edge("a", END)
graph = builder.compile()
```

```python
display(Image(graph.get_graph().draw_mermaid_png()))
# print(graph.get_graph().draw_mermaid())
```

```python
initial_state = State(
    nlist = ["Hello Node a, how are you?"]
)
graph.invoke(initial_state)
```

<details>
<summary>📝 Transcripción del vídeo (traducida al español) — pulsa para desplegar</summary>

> Traducción de la transcripción oficial del curso (`Course-Transcripts.txt`). Se han quitado las marcas de tiempo y corregido errores evidentes de reconocimiento automático (p. ej. «SQL Light» = SQLite).

**Caspar:** LangGraph es increíblemente flexible; de hecho, puedes pensar en él como un lenguaje de programación. Me gusta usar estas analogías para describir sus componentes clave. Primero, el **estado** es el dato que fluye por el grafo. Los **nodos** son simplemente funciones que operan sobre los datos. Las **aristas** proporcionan el flujo de control; pueden ser estáticas o condicionales, y pueden ejecutarse en paralelo o en serie, igual que las ramas lógicas de un programa. El estado se puede persistir con *checkpointing*. Y, por último, el flujo de control se puede interrumpir y reanudar, lo que permite cosas como el human in the loop.

StateGraph, como indica su nombre, tiene estado y un grafo. El estado son simplemente datos, como acabamos de ver: se suministra al grafo, el grafo lo actualiza y se devuelve al usuario. Los propios grafos no tienen estado (*stateless*). Al definir un grafo, primero defines el estado sobre el que operará, compartido por todos los nodos. El estado suele ser una estructura de datos de Python; en nuestro ejemplo usaremos un diccionario tipado (`TypedDict`) con un único campo, una lista de cadenas. Cuando se invoca un grafo, se inicializa el estado. Durante la ejecución, el *runtime* de LangGraph elige un nodo, le suministra el estado actual, lo ejecuta y finalmente actualiza el estado con los resultados del nodo. Un nodo es realmente una función: su argumento principal es el estado y su salida es una actualización del estado; aquí, una actualización de nuestra lista de cadenas. El estado se puede persistir en el tiempo y, en particular, ante fallos de nodos: si un nodo fallara durante la ejecución, podría reiniciarse, restaurarse el estado y ejecutarse de nuevo la función desde el principio. Esto requiere cierta ayuda de la plataforma subyacente para detectar los fallos, pero persistir el estado es una característica clave de LangGraph que hace tus aplicaciones más resilientes. Vamos al notebook y creemos tu primer grafo.

Bienvenido a tu primer laboratorio. Cubriremos estados y nodos y construiremos este grafo de la derecha, que tiene un solo nodo. Primero importo los módulos necesarios. Todo el código de estos tutoriales se proporcionará, así que puedes seguirlo ejecutando el Jupyter Notebook en tu propio IDE. Yo lo ejecuto con la extensión de notebooks de Jupyter de VS Code, o puedes usar la interfaz web de Jupyter.

Lo primero al crear un grafo es definir el estado. Defino la clase `State` de tipo diccionario con un parámetro, `nlist`, que será una lista de cadenas. El estado también puede ser una `dataclass` de Python o un `BaseModel` de Pydantic; yo prefiero los diccionarios tipados por simplicidad. A continuación definimos un nodo: recibe el estado y devuelve una actualización. Los nodos son funciones. Definimos `node_a` para que reciba el estado y devuelva una actualización, que será la nueva cadena «Hello World from Node A», y devolvemos una instancia de estado donde `nlist` es una lista con nuestra nueva cadena. Añadimos también un log de depuración para ver el estado que recibe el nodo cuando se ejecuta por primera vez.

Luego construimos el grafo: instanciamos un objeto `StateGraph` con nuestro estado, añadimos el nodo que acabamos de crear (lo llamamos «A», con la función `node_a`), añadimos una arista desde `START` hasta A (`START` es solo una constante importada de LangGraph) y una arista de A a `END`. Son estas dos aristas. Y finalmente compilamos: `graph = builder.compile()`.

Puedes mostrar el grafo para comprobar que lo hemos hecho bien, con las utilidades de Mermaid de LangGraph: obtenemos la representación del grafo y llamamos a `draw_mermaid_png`. Si todo va bien vemos el grafo a la derecha; es una imagen renderizada en el notebook. Si quieres el código que genera el diagrama Mermaid directamente, llama al método `draw_mermaid` (`graph.get_graph().draw_mermaid()`); puedes pegarlo en el editor web de Mermaid o incrustarlo en tu web. Y finalmente ejecutamos el grafo con un estado inicial: `nlist` = «Hello Node a, how are you?» e invocamos el grafo. El nodo A imprime lo que vio al entrar, que es el valor inicial que pusimos, y al invocar el grafo devuelve el estado actualizado. Observa que `nlist` se **sobrescribe** con la nueva nota, «Hello World from Node a».

Conclusiones: al definir un grafo y su estado, todos los nodos pueden compartir el mismo estado; el estado puede ser un diccionario tipado, una dataclass de Python o un BaseModel de Pydantic; los nodos son solo funciones. Al ejecutar un grafo, el *runtime* de LangGraph inicializa el estado de entrada a partir de `invoke`, se lo suministra a los nodos, ejecuta los nodos y estos actualizan el estado con su valor de retorno, y el grafo devuelve el valor final del estado al terminar. Para probar después: añade otro nodo, modifica el mensaje del estado inicial e incluso añade otro valor al estado, porque no tiene por qué ser uno solo. Lo siguiente es explorar el flujo de control en LangGraph: cómo controlar el orden de ejecución de los nodos y cómo influir en la forma en que se actualiza el estado.

</details>

---

## L2 · Edges (aristas y ejecución paralela)

**Objetivos**
- Distinguir aristas estáticas y condicionales y entender los *super steps*.
- Usar un reductor (`Annotated[list[str], operator.add]`) para fusionar escrituras paralelas.

**Contexto:** Lab 2: grafo A → (B→BB, C→CC) → D con ejecución paralela de B y C.

**Ideas clave**
- Super step: todos los nodos activos de un paso terminan y guardan su estado antes del siguiente.
- **El control sigue a las aristas, los datos no**: un nodo ve el estado actual, incluso con valores escritos por ramas paralelas.
- Los reductores definen cómo se combinan varias escrituras sobre la misma clave; puedes crear uno personalizado.
- Se puede diferir la ejecución de un nodo para que se ejecute en el mismo super step que otro (mencionado en el vídeo).

**Código del notebook** (`L2_edges.ipynb`)

```python
from IPython.display import Image, display
import operator
from typing import Annotated, Literal, TypedDict
from langgraph.graph import END, START, StateGraph
from langgraph.types import Command, interrupt
```

```python
class State(TypedDict):
    nlist: Annotated[list[str], operator.add]
```

```python
def node_a(state: State) -> State:
    print(f"Adding 'A' to {state['nlist']}")
    return(State(nlist = ["A"]))

def node_b(state: State) -> State:
    print(f"Adding 'B' to {state['nlist']}")
    return(State(nlist = ["B"]))

def node_c(state: State) -> State:
    print(f"Adding 'C' to {state['nlist']}")
    return(State(nlist = ["C"]))

def node_bb(state: State) -> State:
    print(f"Adding 'BB' to {state['nlist']}")
    return(State(nlist = ["BB"]))

def node_cc(state: State) -> State:
    print(f"Adding 'CC' to {state['nlist']}")
    return(State(nlist = ["CC"]))

def node_d(state: State) -> State:
    print(f"Adding 'D' to {state['nlist']}")
    return(State(nlist = ["D"]))
```

```python
builder = StateGraph(State)

# Add nodes
builder.add_node("a", node_a)
builder.add_node("b", node_b)
builder.add_node("c", node_c)
builder.add_node("bb", node_bb)
builder.add_node("cc", node_cc)
builder.add_node("d", node_d)

# Add edges
builder.add_edge(START,"a")
builder.add_edge("a", "b")
builder.add_edge("a", "c")
builder.add_edge("b", "bb")
builder.add_edge("c", "cc")
builder.add_edge("bb", "d")
builder.add_edge("cc", "d")
builder.add_edge("d",END)

# Compile and display
graph = builder.compile()
display(Image(graph.get_graph().draw_mermaid_png()))
```

```python
initial_state = State(
    nlist = ["Initial String:"]
)
graph.invoke(initial_state)
```

<details>
<summary>📝 Transcripción del vídeo (traducida al español) — pulsa para desplegar</summary>

> Traducción de la transcripción oficial del curso (`Course-Transcripts.txt`). Se han quitado las marcas de tiempo y corregido errores evidentes de reconocimiento automático (p. ej. «SQL Light» = SQLite).

**Caspar:** Acabamos de aprender sobre estados y nodos. El otro componente clave son las **aristas** (*edges*). Una arista pasa el control de un nodo al siguiente. En el caso serie, al final del primer paso el *runtime* de LangGraph inicializa y ejecuta el segundo nodo. En el caso paralelo, los tres nodos siguientes se ejecutan en paralelo. Como se pueden ejecutar varios pasos simultáneamente, estos pasos de nodo a nodo se llaman **super steps** (superpasos); los cubriremos con más detalle en unos minutos, pero conviene recordar el término. Los ejemplos de la izquierda son aristas estáticas, que siempre se toman. A la derecha tenemos aristas condicionales, dibujadas como líneas discontinuas, muy potentes porque permiten tomar decisiones: el control pasa a un nodo según una condición. Aquí, la condición permitió tomar la arista izquierda y ejecutar ese nodo, mientras que la arista derecha no se tomó y su nodo no se ejecutó. Un caso especial de arista condicional es MapReduce, donde se crea un número variable de nodos posteriores y a cada uno se le pasa un valor único.

Describimos la idea de super step: todos los nodos activos de un paso han terminado y guardado sus valores en el estado antes de continuar con el siguiente. Aquí, el estado de entrada al nodo naranja es el resultado de todas las actualizaciones de los nodos azules. ¿Y si los caminos tienen longitudes distintas? LangGraph permite especificar cuándo se ejecuta el nodo de la derecha. Normalmente se activaría cuando termina el nodo verde y su salida estaría disponible como entrada del nodo morado; pero también puedes **diferir** la ejecución para que las salidas del nodo de la derecha se añadan al estado en el mismo super step que el nodo morado.

Veamos con más detalle la ejecución paralela y la escritura en el estado. Al comienzo de este paso, los nodos reciben el estado actual y, tras ejecutarse, actualizan el estado compartido. ¿Qué pasa cuando todos los nodos devuelven una actualización de la propiedad `nlist`? Por defecto, el valor escrito el último sobrescribe el anterior, como vimos en el primer laboratorio. Para resolverlo introducimos la **función reductora** (*reducer*). El nombre viene del término general MapReduce, y esta función especial nos permite definir cómo gestionar muchas escrituras sobre la misma clave del estado. Cuando los valores del estado se actualizan al final de la ejecución de un nodo, LangGraph puede usar la función reductora de esa clave para decidir cómo actualizar el estado. En nuestro ejemplo los valores se **añaden** a una lista en lugar de sobrescribir el valor anterior, porque hemos fijado `operator.add` como reductor. Esta función es tuya para definirla, e incluso puedes crear un reductor personalizado. Para ello anotamos las variables de estado al definirlo, con la sintaxis mostrada: el primer argumento es el tipo de la variable y el segundo son los metadatos, que LangGraph usa para especificar la operación del reductor.

Hagamos un laboratorio. Bienvenido al segundo laboratorio, donde exploraremos aristas y ejecución paralela. Este es el diagrama que vimos en las diapositivas, con tres nodos que se ejecutan en paralelo; es el grafo que construiremos. Explicaré los nodos extra en un momento, pero fíjate en que hay dos ramas distintas y veremos ejecución paralela de nodos, y entenderemos por qué y cómo ocurren las actualizaciones de estado. Primero importamos los módulos. Recreamos el mismo estado del laboratorio anterior, donde `nlist` es una lista de cadenas, pero esta vez introducimos un reductor con la sintaxis `Annotated` y `operator.add`, que concatena todas las actualizaciones de lista al estado en lugar de sobrescribir el valor anterior.

Definimos los nodos: cada uno recibe el estado, imprime su nombre y su entrada, y devuelve su propia etiqueta como actualización de `nlist`. Construimos el grafo: instanciamos `StateGraph` con el estado, añadimos los nodos y luego las aristas: de START a A, de A a B, de A a C, de B a BB, de C a CC, de BB a D, de CC a D y de D a END. Compilamos y lo mostramos con `draw_mermaid_png`. Es el mismo grafo que vemos a la derecha. Lo ejecutamos con un estado inicial que es una lista con una cadena, «Initial String».

Desglosemos la ejecución. Primero se ejecuta el nodo A y añade «A»; el único estado que observó fue el inicial pasado en `invoke`, porque es el primero. Luego los nodos C y B se ejecutan en el mismo super step; lo sabemos porque ambos observaron el mismo estado, lo que significa que uno no pudo ejecutarse antes que el otro. Después BB y CC se ejecutan en el siguiente super step, y ambos ven las actualizaciones de estado de B y C. Atención, porque este comportamiento destaca algo importante de LangGraph: **las aristas definen el flujo de control, pero no controlan los datos a los que tienen acceso los nodos.** Cuando un nodo se ejecuta tiene acceso al estado actual del grafo, incluso si incluye valores escritos en ramas paralelas. Es decir, BB tiene acceso a las actualizaciones hechas por B, pero también a las de C; igualmente CC ve las de B y C, y además las de A. BB y CC añaden sus etiquetas al estado; cuando se ejecuta D recibe el estado con todas las adiciones previas, añade «D», y finalmente el grafo devuelve el estado final fusionado con las etiquetas de todos los nodos.

Conclusiones: al configurar el estado puedes usar una función reductora en su definición para influir en cómo se acumula; al construir el grafo puedes usar `add_edge` para crear una ruta paralela; durante la ejecución, los nodos B y C se ejecutan en paralelo, nuestro grafo usa el reductor para fusionar los valores devueltos por cada nodo, y los resultados de B y C se guardan en el estado antes de iniciar BB y CC. Como dijimos, **el control sigue a las aristas, los datos no.** Para probar después: añade un tercer camino paralelo y, en lugar de unirlos en D, haz que BB y CC pasen el control a END, y mira si los valores siguen fusionándose. Hemos hecho una inmersión profunda en las aristas estáticas; en el siguiente laboratorio exploraremos las aristas condicionales.

</details>

---

## L3 · Conditional Edges

**Objetivos**
- Ramificar dinámicamente con `add_conditional_edges` y una función de arista.
- Alternativa: devolver un `Command(update=..., goto=...)` desde el nodo.

**Contexto:** Lab 3: bucle interactivo con entrada B, C o Q.

**Ideas clave**
- La función de arista recibe el estado y devuelve el nombre del siguiente nodo (`Literal["B","C",END]`).
- Con `Command`, el nodo actualiza el estado **y** decide el destino; `goto` solo se comprueba en ejecución (puede ser una lista).
- La anotación de retorno `Command[Literal[...]]` no afecta a la ejecución pero permite dibujar bien el grafo.

**Código del notebook** (`L3-L4_cedges_memory.ipynb`)

```python
from IPython.display import Image, display
import operator
from typing import Annotated, List, Literal, TypedDict
from langgraph.graph import END, START, StateGraph
from langgraph.types import Command, interrupt
```

```python
class State(TypedDict):
    nlist : Annotated[list[str], operator.add]
```

```python
def node_a(state: State) -> Command[Literal["b", "c", END]]:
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
        update = State(nlist = [select]),
        goto = [next_node]
    )

# def node_a(state: State):
#     return

def node_b(state: State) -> State:
    return(State(nlist = ["B"]))
    
def node_c(state: State) -> State:
    return(State(nlist = ["C"]))
```

```python
def conditional_edge(state: State) -> Literal["b", "c", END]:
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

```python
builder = StateGraph(State)

# Add nodes
builder.add_node("a", node_a)
builder.add_node("b", node_b)
builder.add_node("c", node_c)

# Add edges
builder.add_edge(START, "a")
builder.add_edge("b", END)
builder.add_edge("c", END)
# builder.add_conditional_edges("a", conditional_edge)

# Compile and display
graph = builder.compile()
display(Image(graph.get_graph().draw_mermaid_png()))
```

```python
user = input('b, c, or q to quit: ')

input_state = State(
    nlist = [user]
)
graph.invoke(input_state)
```

```python
while True:
    user = input('b, c, or q to quit: ')
    print(user)
    input_state = State(nlist =  [user])
    result = graph.invoke(input_state)
    print( result )
    if result['nlist'][-1] == "q":
        print("quit")
        break
```

```python
from langgraph.checkpoint.memory import InMemorySaver
memory = InMemorySaver()
config = {"configurable": {"thread_id": "1"}}
```

```python
graph = builder.compile(checkpointer=memory)
```

```python
while True:
    user = input('b, c, or q to quit: ')
    input_state = State(nlist = [user])
    result = graph.invoke(input_state, config )
    print( result )
    if result['nlist'][-1] == "q":
        print("quit")
        break
```

<details>
<summary>📝 Transcripción del vídeo (traducida al español) — pulsa para desplegar</summary>

> Traducción de la transcripción oficial del curso (`Course-Transcripts.txt`). Se han quitado las marcas de tiempo y corregido errores evidentes de reconocimiento automático (p. ej. «SQL Light» = SQLite).

**Narrador:** En el laboratorio tres exploraremos las aristas condicionales. Recordarás este diagrama de las diapositivas, donde una arista condicional bifurca al nodo izquierdo o al derecho según una condición. En este laboratorio generaremos este grafo; recuerda que las líneas discontinuas representan aristas condicionales y las continuas, aristas estáticas.

**Caspar:** Las que ya conocemos de los laboratorios uno y dos. Empecemos: importo los módulos necesarios. El estado será el mismo que la última vez, con la sintaxis anotada para acumular las actualizaciones en lugar de sobrescribir lo escrito previamente. En el laboratorio anterior definimos aristas estáticas entre nodos, pero esta vez dejaremos que el grafo decida dinámicamente qué aristas tomar. Definimos tres nodos: A, B y C. El nodo A solo retorna, sin actualizar el estado; B añade su etiqueta al estado, y C también.

Construimos el grafo: instanciamos `StateGraph` con el estado, añadimos los nodos, añadimos una arista de START a A, de B a END y de C a END. Compilamos y mostramos con `draw_mermaid_png`. Verás que el grafo se ve un poco raro, porque no hemos definido ninguna arista estática hacia o desde los nodos B y C. Es porque quiero aristas condicionales de A a END, a B y a C. Las defino con una **función de arista condicional** que recibe el estado y devuelve una cadena, el nodo al que queremos bifurcar a continuación. La defino arriba: recibe el estado del grafo y devuelve un `Literal`, que es `B`, `C` o `END` (la constante importada de LangGraph, la etiqueta reservada para el nodo final). La lógica toma el último valor escrito en el estado: si fue «B», bifurcamos al nodo B; si fue «C», al nodo C; si fue «Q», al nodo END; en cualquier otro caso, hay un *catch* y devolvemos END. Las aristas condicionales se añaden al construir el grafo con `add_conditional_edges`: añadimos una desde A y enlazamos nuestra función. Al renderizar el grafo, las aristas condicionales se identifican y dibujan correctamente.

Probemos la lógica. Tengo código que toma una entrada del usuario, crea un estado de entrada con ella e invoca el grafo. Si escribo B debería ir al nodo B y terminar; con C, al nodo C y terminar; con Q o cualquier otra cosa, directamente a END. Pruebo B: hemos ido al nodo B. C: hemos ido al nodo C. Q: no hemos visitado ninguno, hemos ido directamente a END.

Hemos visto cómo definir aristas condicionales con `add_conditional_edges`. Te presento otra forma de lograr la bifurcación condicional con los tipos de comando integrados de LangGraph: **`Command`**. Volvamos a la definición del nodo A. ¿Y si queremos que sea el propio nodo A quien elija el siguiente nodo, en lugar de usar una función de arista dinámica? Lo cambiamos así: la lógica de selección se incluye en el nodo A. Recibimos el estado del grafo y elegimos según el último valor escrito: si es B vamos a B; si es C, a C; si es Q, a END; en otro caso, a END. Y aquí está lo nuevo: en lugar de devolver solo un valor que actualiza el estado, devolvemos un **comando**. Un `Command` permite actualizar el estado como antes **y** especificar a qué nodo debe saltar el grafo a continuación (`update` y `goto`). Aquí actualizamos el estado duplicando el último valor.

Lo ejecutamos y ya no necesitamos la función de arista condicional: si eliminamos esa línea de código, las aristas siguen renderizándose correctamente. Algo importante: el valor especificado en `goto` solo se comprueba **en tiempo de ejecución**, así que hay que tener cuidado de que la cadena coincida con el nombre de nuestros nodos. Además, `goto` también puede ser una lista de nodos, y funciona igual. Y por último, fíjate en el tipo de retorno de la función: especificamos que devolverá un `Command` con B, C o END como valores posibles. Esta anotación de tipo de retorno no afecta al funcionamiento del grafo, pero permite que el paquete de dibujo cree un dibujo exacto. Si la quito, el grafo se ejecuta igual pero no se dibuja bien, así que la vuelvo a poner.

Para demostrar que funciona, he creado un bucle que en cada iteración toma la entrada del usuario, la imprime e invoca el grafo con ella; solo cuando el usuario pulsa Q salimos del bucle. Introduzco B, no le gusta; introduzco C, tampoco funciona; finalmente introduzco Q y vemos que hemos salido.

Conclusiones del laboratorio: al construir el grafo puedes añadir aristas condicionales con una función de arista condicional que recibe el estado del grafo y decide el siguiente nodo; también puedes usar un `Command` en la sentencia de retorno de los nodos para actualizar el estado del grafo con `update` y la ruta de control con `goto`. Ambos métodos son válidos, usa el que prefieras. Para probar: varía la cadena de entrada para cambiar la ruta de selección y experimenta con `add_conditional_edges` y con el tipo `Command` para añadir aristas condicionales a tu grafo. Lo siguiente: cómo añadir memoria a tu grafo para habilitar la persistencia a largo plazo con *checkpointers*.

</details>

---

## L4 · Memory (checkpointers)

**Objetivos**
- Persistir el estado entre invocaciones con un checkpointer y un `thread_id`.

**Contexto:** Lab 4: ampliación del lab 3 (**mismo notebook** `L3-L4_cedges_memory.ipynb`; el código está en L3, arriba).

**Ideas clave**
- Un checkpointer guarda una instantánea del estado al final de cada paso; el hilo (*thread*) es la colección de esos checkpoints.
- Beneficios: recuperarse de fallos, volver a un punto anterior, estado persistente y reanudar en cualquier paso.
- Implementaciones de serie: `InMemorySaver`, `PostgresSaver`, `SqliteSaver`.
- `graph = builder.compile(checkpointer=...)` y `config = {"configurable": {"thread_id": "1"}}`.

**Código del notebook:** ver L3 (`L3-L4_cedges_memory.ipynb`; las celdas de memoria —`InMemorySaver`, `thread_id` y `compile(checkpointer=...)`— están al final).

<details>
<summary>📝 Transcripción del vídeo (traducida al español) — pulsa para desplegar</summary>

> Traducción de la transcripción oficial del curso (`Course-Transcripts.txt`). Se han quitado las marcas de tiempo y corregido errores evidentes de reconocimiento automático (p. ej. «SQL Light» = SQLite).

**Caspar:** Hemos visto nuestros nodos ejecutarse en secuencia, paso a paso, donde en cada paso puedes tener varios nodos activos; por ejemplo, con nodos paralelos como exploramos en el laboratorio dos. Por eso llamamos a estos pasos *super steps*. Hemos aprendido que el estado se comparte en todo el grafo, se suministra a los nodos al inicio de un super step y estos lo actualizan al final de un super step.

Ahora introduzco el concepto de **persistencia** para conservar el estado de tu grafo entre ejecuciones. Puedes darle memoria con un *checkpointer*. Un checkpointer guarda el estado en un almacenamiento más persistente al final de cada paso, lo que es esencialmente tomar una instantánea del estado en ese punto. Un **hilo** (*thread*) es la colección de esos checkpoints a lo largo del tiempo: el historial completo del estado en cada paso de la ejecución. Los beneficios de usar un checkpointer son muchos. Primero, puedes recuperarte con elegancia de fallos: si un nodo falla, puedes restaurar el estado y reanudar la operación sin perder progreso. Segundo, puedes restaurar el estado a un punto anterior en el tiempo: si descubres que tu agente de larga duración se ha perdido, no hay problema, puedes volver atrás en el estado y reiniciar desde un punto anterior en el que tu agente estaba sano. El checkpointing permite un estado persistente, es decir, que el estado se conserva incluso cuando el grafo no se está ejecutando. Y finalmente, puedes restaurar el estado en cualquier paso: si la ejecución de un nodo se suspende, puedes retomar la ejecución exactamente donde la dejaste. Lo verás más cuando hablemos de interrupciones y human in the loop. Por ahora, pasemos al laboratorio cuatro y añadamos memoria a nuestros grafos.

Bienvenido al laboratorio cuatro, donde probaremos la memoria. Es una extensión del laboratorio tres, donde construimos el grafo de aristas condicionales, porque simplemente añadiremos un checkpointer a ese grafo para persistir el estado entre invocaciones. Habrás notado que, al ejecutar el ejemplo anterior en cada iteración del bucle, el valor previo no se conservaba en la siguiente invocación del grafo. Cambiémoslo. LangGraph ofrece de serie tres implementaciones de checkpointer: **InMemorySaver**, que guarda la información de los checkpoints en memoria, y **PostgresSaver** y **SqliteSaver**, que los guardan en esas bases de datos. InMemorySaver es el más sencillo de configurar, así que lo usaré en este notebook. Lo importamos de `langgraph.checkpoint.memory`, lo instanciamos y configuramos un `thread_id`. Esta estructura de diccionario con la clave `configurable` es realmente cómo pasamos una configuración a un grafo. Definimos el `thread_id` arbitrario «1». Y ahora solo incluimos el checkpointer al compilar el grafo. Así, sin más, el grafo tiene memoria. Si volvemos al ejemplo del laboratorio anterior y lo ejecutamos de nuevo, introduzco B, luego C, luego B otra vez y luego Q, y verás que el estado se ha acumulado entre iteraciones del bucle. Ahora tenemos memoria.

Es corto, pero ¿cuáles son las conclusiones? Al configurar la memoria instanciamos un checkpointer (aquí InMemorySaver, pero hay muchas opciones); al construir el grafo lo compilamos con ese checkpointer; y durante la ejecución invocamos el grafo con el `thread_id` fijado en la variable de configuración. Mientras usemos el mismo `thread_id`, el estado persistirá entre ejecuciones del grafo. Para probar después: ejecuta el grafo tú mismo y observa la acumulación de valores; mira qué pasa si usas un `thread_id` distinto y luego vuelves a un `thread_id` antiguo. Lo siguiente son las interrupciones y cómo lograr el human in the loop.

</details>

---

## L5 · Interrupt, Human in the Loop

**Objetivos**
- Pausar un grafo con `interrupt(...)` y reanudarlo con `Command(resume=...)`.
- Escribir un manejador de interrupciones.

**Contexto:** Lab 5: el valor ilegal lanza un interrupt; «continue» lleva a B.

**Ideas clave**
- La interrupción devuelve en el resultado la clave `__interrupt__` (una lista con valor e ID).
- Al reanudar, el nodo **se reejecuta desde el principio**; por eso conviene poner el `interrupt` al inicio del nodo.
- LangGraph guarda las respuestas a interrupciones y las reutiliza; puede haber varias seguidas o paralelas (de ahí la lista).
- Requiere checkpointer y el mismo `thread_id`.

**Código del notebook** (`L5_interrupt.ipynb`)

```python
from IPython.display import Image, display
import operator
from typing import Annotated, List, Literal, TypedDict
from langgraph.graph import END, START, StateGraph
from langgraph.types import Command, interrupt
```

```python
from langgraph.checkpoint.memory import InMemorySaver

memory = InMemorySaver()
config = {"configurable": {"thread_id": "1"}}
```

```python
class State(TypedDict):
    nlist : Annotated[list[str], operator.add]
```

```python
def node_a(state: State) -> Command[Literal["b", "c", END]]:
    print("Entered 'a' node")
    select = state["nlist"][-1]
    if select == "b":
        next_node = "b"
    elif select == "c":
        next_node = "c"
    elif select == "q":
        next_node = END
    else:
        admin = interrupt(f"Unexpected input '{select}'")
        print(admin)
        if admin == "continue":
            next_node = "b"
        else:
            next_node = END
            select = "q"
            
    return Command(
        update = State(nlist = [select]),
        goto = next_node
    )


def node_b (state: State) -> State:
    return(State(nlist = ["B"]))

def node_c (state: State) -> State:
    return(State(nlist = ["C"]))
```

```python
builder = StateGraph(State)

# Add nodes
builder.add_node("a", node_a)
builder.add_node("b", node_b)
builder.add_node("c", node_c)

# Add edges
builder.add_edge(START,"a")
builder.add_edge("b", END)
builder.add_edge("c", END)

# Compile
graph = builder.compile(checkpointer=memory)
```

```python
while True:
    user = input('b, c, or q to quit: ')
    input_state = State(nlist = [user])
    result = graph.invoke(input_state, config)

    if '__interrupt__' in result:
        print(f"Interrupt:{result}")
        msg = result['__interrupt__'][-1].value
        print(msg)
        human = input(f"\n{msg}: ")

        human_response = Command(
            resume = human
        )
        result = graph.invoke(human_response, config)
        
    if result['nlist'][-1] == "q":
        print("quit")
        break
```

<details>
<summary>📝 Transcripción del vídeo (traducida al español) — pulsa para desplegar</summary>

> Traducción de la transcripción oficial del curso (`Course-Transcripts.txt`). Se han quitado las marcas de tiempo y corregido errores evidentes de reconocimiento automático (p. ej. «SQL Light» = SQLite).

**Caspar:** Esto es lo que acabamos de ejecutar en el laboratorio: un bucle donde llamas al grafo y se ejecuta, vuelve al *runtime* de Python y se repite. En el laboratorio tres de ramificación condicional recogíamos entrada del usuario durante la ejecución. Pero a veces tu grafo puede necesitar leer entrada externa; un buen ejemplo es cuando necesitas la aprobación humana antes de ejecutar una herramienta o escribir en una base de datos. Una respuesta humana puede tardar, así que lo ideal es que la operación se suspenda mientras esperas y se reanude cuando se suministre la información. Para eso sirve exactamente **interrupt**: pausa la operación y suspende el grafo mientras espera, y continúa al reanudar. Esta operación de guardar y restaurar es posible gracias al checkpointer del que acabamos de hablar. Probémoslo.

Bienvenido al laboratorio cinco. Primero, felicidades: date una palmadita en la espalda por llegar hasta aquí. Sé que ha habido mucho que asimilar, pero sinceramente este es uno de mis laboratorios favoritos. Creo que las interrupciones son excepcionalmente potentes y la forma en que LangGraph las implementa es muy elegante.

Para demostrarlo usaremos el grafo de los dos laboratorios anteriores. Estoy en un notebook nuevo, así que importo módulos y configuro un checkpointer como antes. Usamos el mismo estado. Aquí es donde cambian las cosas: los nodos B y C se definen exactamente igual que antes, pero la definición del nodo A es ligeramente distinta. Primero, añadí una sentencia `print` al principio del nodo para que sea evidente cuando se ejecuta el nodo A (solo para depuración; tendrá más sentido cuando recorramos la ejecución del grafo). La lógica de ramificación condicional se mantiene en su mayor parte: ramificamos según el último elemento de `nlist`; si es B vamos al nodo B, si es C al nodo C, si es Q a END. Lo que cambia: antes teníamos un «catch all» que nos enviaba a END; ahora, en el caso de un valor ilegal, **lanzamos un interrupt**. La función `interrupt` se importa de `langgraph.types`. Cuando se encuentra esta línea de código, el grafo se detiene y devuelve este mensaje, «unexpected input» y el valor ilegal. Y cuando reanudamos el grafo, el resultado se pondrá en la variable `admin`, que luego imprimimos. Si ese valor de reanudación es «continue», el siguiente nodo será B (y naturalmente después END); si no, vamos directamente a END. Y como hicimos antes, devolvemos un `Command` donde actualizamos el estado e ir al siguiente nodo establecido. Ejecuto la celda y construyo el grafo como siempre: añado los nodos A, B y C, las aristas y compilo con el checkpointer definido antes.

Más abajo está el bucle de los dos laboratorios anteriores, que toma la entrada del usuario y se la da al grafo. Si invocamos el grafo con una entrada ilegal, deberíamos llegar a esa sentencia `interrupt`. Imprimimos el resultado, añadimos un `break` artificial y lo ejecutamos con «p». Vemos que se ejecutó el `print` («entered a node»), pero el resultado devuelto por el grafo incluye además una clave **`__interrupt__`**, que almacena una lista con la interrupción lanzada, cuyo valor es el mensaje, y con un ID asignado. Lo que realmente necesitamos es indicar al grafo cómo manejar estas interrupciones, con una implementación básica de un manejador de interrupciones, algo así: quito el `break` y el `print`. Si `__interrupt__` está en el resultado, extraemos el mensaje, lo imprimimos y pedimos una entrada al humano. Usamos esa entrada para formar una respuesta humana con el tipo `Command` que vimos antes, pero indicando la propiedad **`resume`**, que se fija con lo que el humano escriba. Finalmente invocamos el grafo con esta respuesta humana y la `config` que veníamos usando, porque recuerda que para que un grafo tenga memoria debe invocarse con el mismo `thread_id` de las ejecuciones previas de las que quieres restaurar el estado.

Lo ejecuto. Introduzco «P» otra vez y vemos que hemos entrado en el nodo, se lanza la interrupción y recibimos el mensaje «Unexpected input P»; fuera de cuadro, se me pide una entrada. Escribo «continue», porque se ve arriba que si el resultado del interrupt tras reanudar es «continue», iremos a B. Escribo `continue` y vemos que hemos continuado, hemos ido al nodo B y el bucle entra en una nueva iteración. Introduzco Q para salir del bucle.

Veamos los `print`. Habrás notado que, al reanudar desde una interrupción, el nodo se **reejecutó desde el principio**, porque se imprimió «entered a node» otra vez. Parece inesperado, ¿por qué ocurrió? Los nodos pueden ser grandes; durante la interrupción queremos poner el nodo fuera de línea, y si reanudáramos a mitad de un nodo tendríamos que mantener vivo todo el estado intermedio. Por eso las interrupciones **reejecutan desde el inicio del nodo**, y es el comportamiento que ves. También podrías preguntarte: ¿no volveremos a encontrar el interrupt? LangGraph guarda automáticamente en checkpoint las respuestas y las suministra cuando encuentra una interrupción ya vista; así puedes tener varios interrupts seguidos y LangGraph llevará la cuenta de en cuál estás, lo cual me parece muy elegante. Y finalmente, quizá te preguntes por qué este valor es una lista: un grafo puede lanzar varias interrupciones; por ejemplo, si dos nodos que se ejecutan en paralelo lanzan ambos un interrupt, esta lista contendrá las dos.

Conclusiones: añadimos una sentencia `interrupt` en la lógica de un nodo y, para gestionarla, añadimos un manejador de interrupciones. Durante la ejecución, vimos que cuando se invoca un interrupt la operación se pausa y el grafo devuelve un valor en el campo de interrupción; cuando se invoca el grafo con un `Command` que contiene un `resume`, se devuelve un valor al grafo y la operación continúa. Notamos que el nodo se reinicia desde el principio: el checkpointer reproduce las respuestas a las interrupciones, por eso ocurre. Para probar después: intenta devolver datos más complejos en el `resume`, e incluso añadir interrupciones adicionales para confirmar el comportamiento de repetición.

</details>

---

## L6 · Application — flujo de soporte por email

**Objetivos**
- Reunir estado, nodos, aristas, memoria e interrupts en un flujo tipo producción.

**Contexto:** Lab 6: tutorial acumulativo (`L6_EmailAgent.ipynb`). También se puede ejecutar en Studio (`studio/`).

**Ideas clave**
- Nodos: read_email → classify_intent → (search_documentation ∥ bug_tracking) → write_response → human_review / send_reply.
- `with_structured_output(EmailClassification)` para clasificar (intent, urgency, topic, summary).
- `Command` para enrutar tras redactar; revisión humana si urgencia `high`/`critical` o intención `complex`.
- Buenas prácticas del vídeo: capturar errores como cadena en el estado, valores por defecto claros («unknown», «medium»), un solo reductor por defecto cuando solo importa un correo.
- Prueba final por lotes con cinco correos y `thread_id` distintos.

**Código del notebook** (`L6_EmailAgent.ipynb`)

```python
import uuid
import os
from typing import Literal, TypedDict
from IPython.display import Image, display
from dotenv import load_dotenv

load_dotenv()
```

```python
class EmailClassification(TypedDict):
    intent: Literal["question", "bug", "billing", "feature", "complex"]
    urgency: Literal["low", "medium", "high", "critical"]
    topic: str
    summary: str

class EmailAgentState(TypedDict):
    # Raw email data
    email_content: str
    sender_email: str
    email_id: str

    # Classification result
    classification: EmailClassification | None

    # Bug tracking
    ticket_id: str | None

    # Raw search results
    search_results: list[str] | None
    customer_history: dict | None

    # Generated content
    draft_response: str | None
```

```python
from langchain_openai import ChatOpenAI
from langgraph.types import Command, interrupt
from langgraph.graph import END, START, StateGraph

def read_email(state: EmailAgentState) -> EmailAgentState:
    """Extract and parse email content"""
    pass

llm = ChatOpenAI(model="gpt-5-mini")

def classify_intent(state: EmailAgentState) -> EmailAgentState:
    """Use LLM to classify email intent and urgency, then route accordingly"""

    # Create structured LLM that returns EmailClassification dict
    structured_llm = llm.with_structured_output(EmailClassification)

    classification_prompt = f"""
    Analyze this customer email and classify it:

    Email: {state['email_content']}
    From: {state['sender_email']}

    Provide classification, including intent, urgency, topic, and summary
    """

    # Get structured response directly as a dict
    classification = structured_llm.invoke(classification_prompt)

    # Store classification as a single dict in state
    return {"classification": classification}

def search_documentation(state: EmailAgentState) -> EmailAgentState:
    """Search knowledge base for relevant information"""

    # Build search query from classification
    classification = state.get('classification', {})
    query = f"{classification.get('intent', '')} {classification.get('topic', '')}"

    try:
        # Implement search logic here
        search_results = [
            "--Search_result_1--",
            "--Search_result_2--",
            "--Search_result_3--"
        ]
    except SearchAPIError as e:
        # For recoverable search errors, store error and continue
        search_results = [f"Search temporarily unavailable: {str[e]}"]

    return {"search_results": search_results} # Raw search results or error

def bug_tracking(state: EmailAgentState) -> EmailAgentState:
    """Create or update bug tracking ticket"""

    # Create ticket in your bug tracking system
    ticket_id = f"BUG_{uuid.uuid4()}"

    return {"ticket_id": ticket_id}

def write_response(state: EmailAgentState) -> Command[Literal["human_review", "send_reply"]]:
    "Generate response using context and route based on quality"""

    classification = state.get('classification', {})

    # Format context from raw state data on demand
    context_sections = []

    if state.get('search_results'):
        # Format search results for the prompt
        formatted_docs = "\n".join([f"- {doc}" for doc in state['search_results']])
        context_sections.append(f"Relevant documentation:\n{formatted_docs}")

    if state.get('customer_history'):
        # Format customer data for the prompt
        context_sections.append(f"Customer tier: {state['customer_history'].get('tier', 'standard')}")

    # Build the prompt with formatted context
    draft_prompt = f"""
    Draft a response to this customer email:
    {state['email_content']}

    Email intent: {classification.get('intent', 'unkown')}
    Urgency level: {classification.get('urgency', 'medium')}

    {chr(10).join(context_sections)}

    Guidelines:
    - Be professional and helpful
    - Address their specific concern
    - Use the provided documentation when relevant
    - Be brief
    """

    response = llm.invoke(draft_prompt)

    # Determine if human review is needed based on urgency and intent
    needs_review = (
        classification.get('urgency') in ['high', 'critical'] or
        classification.get('intent') == 'complex'
    )

    # Route to the appropriate next node
    if needs_review:
        goto = "human_review"
        print("Needs approval")
    else:
        goto = "send_reply"

    return Command(
        update = {"draft_response": response.content},
        goto = goto
    )

def human_review(state: EmailAgentState) -> Command[Literal["send_reply", END]]:
    """Pause for human review using interrupt and route based on decision"""

    classification = state.get('classification', {})

    # Interrupt() must come first - any code before it will re-run on resume
    human_decision = interrupt({
        "email_id": state['email_id'],
        "original_email": state['email_content'],
        "draft_response": state.get('draft_response', ""),
        "urgency": classification.get('urgency'),
        "intent": classification.get('intent'),
        "action": "Please review and approve/edit this response"
    })

    # Now process the human's decision
    if human_decision.get("approved"):
        return Command(
            update = {"draft_response": human_decision.get("edited_response", state['draft_response'])},
            goto = "send_reply"
        )
    else:
        # Rejection means human will handle directly
        return Command(update = {}, goto = END)

def send_reply(state: EmailAgentState) -> EmailAgentState:
    """Send the email response"""
    # Integrate with a email service
    print(f"Sending reply: {state['draft_response'][:60]}...")
    return {}
```

```python
# Create the graph
builder = StateGraph(EmailAgentState)

# Add nodes
builder.add_node("read_email", read_email)
builder.add_node("classify_intent", classify_intent)
builder.add_node("search_documentation", search_documentation)
builder.add_node("bug_tracking", bug_tracking)
builder.add_node("write_response", write_response)
builder.add_node("human_review", human_review)
builder.add_node("send_reply", send_reply)

# Add edges
builder.add_edge(START, "read_email")
builder.add_edge("read_email", "classify_intent")
builder.add_edge("classify_intent", "search_documentation")
builder.add_edge("classify_intent", "bug_tracking")
builder.add_edge("search_documentation", "write_response")
builder.add_edge("bug_tracking", "write_response")
builder.add_edge("send_reply", END)

# Compile with checkpointer for persistence
from langgraph.checkpoint.memory import InMemorySaver
memory = InMemorySaver()
app = builder.compile(checkpointer = memory)
```

```python
display(Image(app.get_graph().draw_mermaid_png()))
```

```python
# Test with urgent billing issue
initial_state = {
    "email_content": "I was charged twice for my subscription! This is urgent!",
    "sender_email": "customer@example.com",
    "email_id": "email_123"
}

# Run with a thread_id for persistence
config = {"configurable": {"thread_id": "customer_123"}}
result = app.invoke(initial_state, config)
```

```python
# The graph will pause at human_review
print(f"Draft ready for review: {result['draft_response'][:60]}...\n")

# Provide human input to resume
human_response = Command(
    resume = {
        "approved": True
    }
)

# Resume execution
final_result = app.invoke(human_response, config)
print("Email sent successfully!")
```

```python
email_content = [
    "I was charged two times for my subscription! This is urgent!",
    "I was wondering if this was available in blue?",
    "Can you tell me how long the sale is on?",
    "The tire won't stay on the car!",
    "My subscription is going to end in a few months, what is the new rate?"
]
needs_approval = []

for i, content in enumerate(email_content): 

    initial_state = {
        "email_content": content,
        "sender_email": "customer@example.com",
        "email_id": f"email_{i}",
    }
    print(f"{initial_state['email_id']}: ", end="")

    thread_id = uuid.uuid4()
    config =  {"configurable": {"thread_id": thread_id}}
    result = app.invoke(initial_state, config)
    if "__interrupt__" in result.keys():
        result['thread_id'] = thread_id
        needs_approval.append(result)
```

<details>
<summary>📝 Transcripción del vídeo (traducida al español) — pulsa para desplegar</summary>

> Traducción de la transcripción oficial del curso (`Course-Transcripts.txt`). Se han quitado las marcas de tiempo y corregido errores evidentes de reconocimiento automático (p. ej. «SQL Light» = SQLite).

**Caspar:** Bienvenido al último laboratorio del curso, donde veremos cómo se puede usar LangGraph para construir un sistema de estilo producción. Usaremos todo lo aprendido —estados, nodos, aristas, memoria e interrupciones— para construir un agente que puede ingerir datos de correo en bruto y clasificar esos correos. Después, en paralelo, buscaremos respuestas en nuestra documentación interna mientras creamos un ticket de error en nuestro sistema de seguimiento de bugs. Luego construiremos una respuesta para el remitente original. Y, según cómo hayamos clasificado antes ese correo, solicitaremos revisión humana de ese borrador de respuesta o lo enviaremos inmediatamente.

Sin más preámbulos, vamos a ello. Importo los módulos necesarios. Como siempre, primero definimos el estado del grafo, porque nos ayuda a definir un contrato claro para entradas, intermedios y salidas. Para diseñar el esquema de nuestro agente me baso en el diagrama de nodos de la derecha. Empiezo con el esquema general del agente, que llamo `EmailAgentState`.

Mirando el primer nodo, `read_email`, probablemente querremos guardar tres claves: `email_content` (cadena), el remitente `sender_email` (cadena) y un ID para ese correo, `email_id`, que por ahora guardo como cadena pero que en realidad podría ser algún tipo de ID único. Para guardar el resultado del nodo `classify_intent` he creado un esquema de diccionario tipado aparte, porque es algo más complicado y conviene separarlo del estado principal; aun así lo referencio aquí. Es un tipo `EmailClassification` donde el rasgo `intent` puede ser `question`, `bug`, `billing`, `feature` o, si no encaja en ninguna de estas cajas, el LLM le asignará `complex`. La `urgency` puede ser `low`, `medium`, `high` o `critical`. El `topic` puede ser una cadena y el `summary` también. Creo que eso es suficiente para clasificar con precisión nuestros correos.

Para el nodo de seguimiento de bugs: lo esperable es que nuestro sistema de bugs se gestione en otro lugar y nuestro agente solo tenga que consultar una API; aquí solo necesitamos guardar una referencia al ID del ticket para poder recuperarlo después, así que guardo una única cadena `ticket_id`. Para guardar los resultados del nodo de búsqueda en la documentación he escrito dos propiedades: `search_results`, una lista de cadenas que presumiblemente guarda fragmentos recuperados de nuestra base de datos, y `customer_history`, un diccionario donde la clave es el correo del cliente y el valor puede ser cualquier resultado de búsqueda relativo a ese cliente. Esto será útil para que el LLM entienda cómo han sido nuestras interacciones previas con ese cliente: por ejemplo, si un cliente ha enviado varias veces un correo, probablemente querremos elevar la urgencia. Por último, para el nodo `write_response` necesitamos un modo de guardar la respuesta que el LLM ha redactado: la clave `draft_response`.

Ya hemos definido el estado. El grafo puede almacenar los datos brutos del correo, la clasificación, los resultados de búsqueda, los IDs de ticket y la respuesta redactada. Notarás que no usamos la sintaxis anotada de algunos laboratorios previos para ninguna clave del estado. Es por el diseño de nuestro agente: su funcionalidad central se limita a un solo correo; no nos importa el estado previo, por ejemplo cómo clasificó correos anteriores o borradores previos. Así que no hace falta un reductor personalizado como `operator.add`; nos basta con el reductor por defecto, que simplemente reemplaza el estado por el nuevo valor escrito.

A continuación implementamos las funciones de nodo para leer, clasificar, buscar, abrir ticket, redactar, revisión humana y envío. Cada nodo devolverá actualizaciones mínimas del estado o un comando para enrutar al siguiente paso en el caso de las aristas condicionales.

El primer nodo, `read_email`: en producción extraería y analizaría el contenido del correo con alguna lógica de aplicación; aquí, para el recorrido, simplemente hago `pass`, porque pasaremos el resultado del correo directamente al agente y no tendrá que extraer esos campos.

Después `classify_intent`. Primero creamos un LLM estructurado. Antes creamos un LLM con el modelo de chat `ChatOpenAI` de LangChain, pero aquí aplicamos `with_structured_output`, que automatiza el enlazado de un esquema a un modelo y el parseo de la salida para que se ajuste a ese esquema. Pasamos nuestro esquema `EmailClassification` y al modelo se le dice que debe responder en ese formato: un diccionario con claves `intent`, `urgency`, `topic` y `summary` que respeten las restricciones definidas arriba. Definimos un prompt de clasificación que proporciona el correo, el remitente y el contenido, e instruye al LLM a dar una clasificación con esas claves principales, que debería incluir de todos modos, pero siempre es bueno ser muy claro en las instrucciones cuando le pides a un LLM una tarea algo complicada. Finalmente obtenemos el resultado invocando el modelo con el prompt, y devolvemos una actualización de estado donde `classification` (definida en `EmailAgentState`) es el resultado de esa llamada al LLM.

Luego `search_documentation`: busca en nuestra base de conocimiento interna información relevante y la devuelve como actualización de estado. Obtenemos el resultado de clasificación del estado, que habrá fijado el nodo anterior, y construimos una consulta que, a efectos del ejemplo, incluye la intención y el tema. Aquí implementarías tu lógica de búsqueda real, pero yo devuelvo tres resultados arbitrarios. Lo envuelvo todo en un `try/except` porque quieres que tu agente sea robusto: puede ejecutarse durante mucho tiempo y no quieres que un error lo haga caer; quieres que pueda recuperarse de errores. Se puede hacer capturando el error como cadena y devolviéndolo en los resultados de búsqueda, de modo que cuando tu LLM redacte una respuesta con esos resultados vea que hubo un error al recuperar de la base de datos (o de donde sea), y potencialmente puedas codificar lógica para reenrutar al nodo de búsqueda y reintentar. En resumen, es bueno manejar errores así siempre que sea posible.

Después el nodo de seguimiento de bugs, también muy simple. Normalmente, en un sistema de producción llamaría a alguna API de seguimiento de bugs que probablemente devolvería un ticket que tu agente guarda como referencia, en lugar de ocuparse él mismo de crear y gestionar el ticket. Separación de responsabilidades: aquí solo generamos un UUID arbitrario que en producción generaría una API y lo guardamos en el estado del agente.

Acabo de escribir el nodo `write_response`. En lugar de devolver una actualización de estado, devolvemos un `Command` que va a `human_review` o a `send_reply`. Como recordarás, es para que la biblioteca de dibujo sepa que hay una arista condicional desde `write_response` hasta `human_review` o `send_reply` y pueda renderizarlas bien. Esto no afecta realmente a cómo se ejecuta el grafo, pero verás luego que es necesario para renderizar correctamente esas aristas. Obtenemos la clasificación del estado, los resultados de búsqueda y el historial del cliente, y construimos una lista `context_sections` uniendo con saltos de línea los resultados brutos y el historial, de modo que queden formateados como una lista de puntos de documentación. Lo hacemos para que el LLM tenga acceso a todo el contexto y pueda formar una respuesta informada. Luego construimos el prompt de redacción: incluimos la intención del correo y el nivel de urgencia; si no se pueden obtener (por algún motivo no se han fijado en el estado del agente), se usan valores por defecto aceptables. Es importante construir el agente de forma resiliente: si esos valores no están fijados, el LLM no se confunde. «unknown» para la intención del correo es mucho más claro que una cadena vacía, y urgencia «medium» también lo es más que una cadena vacía; si no está fijada, el LLM no sabrá qué hacer y tus resultados serán mucho más impredecibles. Seguimos: unimos las secciones de contexto con saltos de línea, damos algunas pautas al LLM e invocamos finalmente el LLM definido antes con este prompt de redacción. Después decidimos si hace falta revisión humana: aquí decidimos si enrutamos a `human_review` o directamente a `send_reply`. Lo hacemos mirando el estado y viendo si la urgencia es `high` o `critical`, o si al clasificar el correo no pudo encajarse en ninguna categoría y se marcó como `complex`. Es algo arbitrario, pero es un ejemplo de agente flexible donde la revisión humana puede ser deseable no solo para correos de urgencia alta, sino también cuando tu LLM recibe una entrada fuera de los límites de los datos que normalmente esperarías. Si hace falta revisión, enrutamos a `human_review` con `goto`; si no, a `send_reply`. Y observa que también tenemos la clave `update`, porque con un `Command` puedes actualizar el estado además de enrutar directamente a un nuevo nodo.

Acabo de terminar el nodo `human_review`. Recibe el estado y devuelve un `Command` que va a END o a `send_reply`. (Cometí un pequeño error ortográfico: debería ser `Literal`, y además `END` es una constante importada de LangGraph, así que no debemos ponerla entre comillas.) Este nodo pausa el grafo y espera una revisión humana; usamos `interrupt` para ello, y según el valor de reanudación enrutamos a END o a `send_reply`. Añadí una nota: los interrupts deben ir **primero** (quizá debería decir «deberían ir primero»), porque tus grafos seguirán funcionando aunque vayan al final del nodo, pero cualquier código anterior al interrupt se reejecutará cuando se reanude ese nodo. Para evitar la reejecución innecesaria de código, puedes empaquetar tus interrupts al inicio del nodo, que es lo que he hecho. He intentado que este interrupt sea lo más detallado posible para que el humano tenga toda la información para emitir un juicio: incluye el ID del correo original, el propio correo, la respuesta redactada por el LLM, la urgencia, la intención y una acción que pide al humano revisar y aprobar o editar la respuesta. Cuando se proporciona un `resume`, como hemos visto, progresamos más allá del interrupt, se resuelve y llegamos a este `if`: si el resume contiene `approved`, devolvemos un `Command` que primero actualiza el estado —la propiedad `draft_response` se fija en la respuesta editada si el humano proporcionó una y, si no, en el borrador original creado por el LLM— y luego va a `send_reply` para enviar un correo directamente. Si el humano no lo aprueba, no actualizamos el estado y vamos a END.

Ya hemos definido todos los nodos que ves a la derecha y estamos listos para construir el grafo. Primero, como sabemos, instanciamos `StateGraph` con `EmailAgentState`. Añadimos todos los nodos definidos arriba y luego las aristas estáticas: vemos nuestros caminos paralelos, y observa que no hemos definido las aristas especificadas con los tipos de retorno `Command`, porque se generan dinámicamente. Como en el laboratorio anterior, usamos el checkpointer `InMemorySaver`, lo instanciamos aquí y compilamos el grafo pasándolo. Y así, hemos construido nuestro grafo. Podemos usar la biblioteca de dibujo para mostrar el grafo y asegurarnos de que todo se ve correcto. Vemos que nuestro nodo de seguimiento de bugs no está bien conectado, porque no había añadido una arista aquí. Si reconstruimos el grafo y lo mostramos: ¡voilà!, es el grafo que vemos a la derecha.

Hemos definido toda la lógica de los nodos y compilado el grafo. Es hora de probar nuestro agente con valores reales. Más abajo hay una prueba que escribí de antemano: simulamos un problema de facturación urgente en el que al usuario le cobraron dos veces su suscripción. Ejecutamos nuestro agente con un `thread_id` para la persistencia y, si todo va bien, deberíamos categorizar este correo como urgente y que necesita revisión humana. Volvemos al nodo `write_response`: he añadido un `print` que, si el correo necesita revisión, imprime «Needs approval», y luego enruta a `human_review` e interrumpe el grafo. Bajando vemos que el agente ha identificado correctamente este correo como uno que necesita aprobación humana antes de enviar la respuesta. El grafo está interrumpido ahora mismo; lo visualizamos con este `print` que muestra los primeros 60 caracteres de la respuesta redactada por el LLM. Reanudamos invocando el grafo con un `Command` en el que `resume` es un diccionario con `approved: True`, porque es lo que buscamos arriba en el nodo de interrupción humana (`if human_decision.get("approved")` devolvemos un comando que enruta directamente a `send_reply`). Y así, el correo se envía con éxito.

Al final del notebook hay una última prueba por lotes: procesamos cinco correos variados con `thread_id` únicos y recogemos en la lista `needs_approval` las ejecuciones que se pausan para aprobación. Te dejo que lo ejecutes tú mismo para mantener este tutorial en una duración razonable, pues con esto marcamos el final del último laboratorio. Espero que hayas disfrutado de todos los laboratorios y de este recorrido de extremo a extremo, porque hemos construido algo realmente genial: con unas pocas líneas de código hemos creado un agente que realiza una tarea que habría sido extremadamente difícil con software convencional hace solo unos años. ¿Y ahora qué? Descarga los archivos fuente y mira qué puedes construir. Feliz experimentación. Ha sido un placer enseñarte LangGraph.

</details>

---

## Archivos de Studio

**`studio/langgraph.json`**

```json
{"dependencies": ["."], "graphs": {"email-workflow": "./email-agent.py:builder"}, "env": ".env"}
```

**`studio/studio-examples.txt`**

```
Information for the email-agent.py run within LangSmith Studio

Samples Inputs:
(EmailContent, SenderEmail, EmailID)

My subscription is going to end in a few months, what is the new rate?
customer@example.com
email_456

I was charged twice for my subscription! This is urgent!
customer@example.com
email_123

Can answer with:
JSON
{"approved": true}

If it doesn't like the user input:

AttributeError: 'str' object has no attribute 'get'
During task with name 'human_review' and id '293ebbbd-63c3-5ee4-f0a7-be941fc1ffbd'
Make sure you choose JSON format for the Human Review input.
```

**`studio/email-agent.py`**

```python
"""Email Agent for Studio."""

import uuid
import os
from typing import Literal, TypedDict
from IPython.display import Image, display
from langchain_openai import ChatOpenAI
from langgraph.types import Command, interrupt
from langgraph.graph import END, START, StateGraph

# # Define state schemas
class EmailClassification(TypedDict):
    intent: Literal["question", "bug", "billing", "feature", "complex"]
    urgency: Literal["low", "medium", "high", "critical"]
    topic: str
    summary: str

class EmailAgentState(TypedDict):
    # Raw email data
    email_content: str
    sender_email: str
    email_id: str

    # Classification result
    classification: EmailClassification | None

    # Bug tracking
    ticket_id: str | None

    # Raw search results
    search_results: list[str] | None
    customer_history: dict | None

    # Generated content
    draft_response: str | None


def read_email(state: EmailAgentState) -> EmailAgentState:
    """Extract and parse email content"""
    pass

llm = ChatOpenAI(model="gpt-5-mini")

def classify_intent(state: EmailAgentState) -> EmailAgentState:
    """Use LLM to classify email intent and urgency, then route accordingly"""

    # Create structured LLM that returns EmailClassification dict
    structured_llm = llm.with_structured_output(EmailClassification)

    classification_prompt = f"""
    Analyze this customer email and classify it:

    Email: {state['email_content']}
    From: {state['sender_email']}

    Provide classification, including intent, urgency, topic, and summary
    """

    # Get structured response directly as a dict
    classification = structured_llm.invoke(classification_prompt)

    # Store classification as a single dict in state
    return {"classification": classification}

def search_documentation(state: EmailAgentState) -> EmailAgentState:
    """Search knowledge base for relevant information"""

    # Build search query from classification
    classification = state.get('classification', {})
    query = f"{classification.get('intent', '')} {classification.get('topic', '')}"

    try:
        # Implement search logic here
        search_results = [
            "--Search_result_1--",
            "--Search_result_2--",
            "--Search_result_3--"
        ]
    except SearchAPIError as e:
        # For recoverable search errors, store error and continue
        search_results = [f"Search temporarily unavailable: {str[e]}"]

    return {"search_results": search_results} # Raw search results or error

def bug_tracking(state: EmailAgentState) -> EmailAgentState:
    """Create or update bug tracking ticket"""

    # Create ticket in your bug tracking system
    ticket_id = f"BUG_{uuid.uuid4()}"

    return {"ticket_id": ticket_id}

def write_response(state: EmailAgentState) -> Command[Literal["human_review", "send_reply"]]:
    "Generate response using context and route based on quality"""

    classification = state.get('classification', {})

    # Format context from raw state data on demand
    context_sections = []

    if state.get('search_results'):
        # Format search results for the prompt
        formatted_docs = "\n".join([f"- {doc}" for doc in state['search_results']])
        context_sections.append(f"Relevant documentation:\n{formatted_docs}")

    if state.get('customer_history'):
        # Format customer data for the prompt
        context_sections.append(f"Customer tier: {state['customer_history'].get('tier', 'standard')}")

    # Build the prompt with formatted context
    draft_prompt = f"""
    Draft a response to this customer email:
    {state['email_content']}

    Email intent: {classification.get('intent', 'unkown')}
    Urgency level: {classification.get('urgency', 'medium')}

    {chr(10).join(context_sections)}

    Guidelines:
    - Be professional and helpful
    - Address their specific concern
    - Use the provided documentation when relevant
    - Be brief
    """

    response = llm.invoke(draft_prompt)

    # Determine if human review is needed based on urgency and intent
    needs_review = (
        classification.get('urgency') in ['high', 'critical'] or
        classification.get('intent') == 'complex'
    )

    # Route to the appropriate next node
    if needs_review:
        goto = "human_review"
        print("Needs approval")
    else:
        goto = "send_reply"

    return Command(
        update = {"draft_response": response.content},
        goto = goto
    )

def human_review(state: EmailAgentState) -> Command[Literal["send_reply", END]]:
    """Pause for human review using interrupt and route based on decision"""

    classification = state.get('classification', {})

    # Interrupt() must come first - any code before it will re-run on resume
    human_decision = interrupt({
        "email_id": state['email_id'],
        "original_email": state['email_content'],
        "draft_response": state.get('draft_response', ""),
        "urgency": classification.get('urgency'),
        "intent": classification.get('intent'),
        "action": "Please review and approve/edit this response"
    })

    # Now process the human's decision
    if human_decision.get("approved"):
        return Command(
            update = {"draft_response": human_decision.get("edited_response", state['draft_response'])},
            goto = "send_reply"
        )
    else:
        # Rejection means human will handle directly
        return Command(update = {}, goto = END)

def send_reply(state: EmailAgentState) -> EmailAgentState:
    """Send the email response"""
    # Integrate with a email service
    print(f"Sending reply: {state['draft_response'][:60]}...")
    return {}

# # Build the graph

builder = StateGraph(EmailAgentState)

# Add nodes
builder.add_node("read_email", read_email)
builder.add_node("classify_intent", classify_intent)
builder.add_node("search_documentation", search_documentation)
builder.add_node("bug_tracking", bug_tracking)
builder.add_node("write_response", write_response)
builder.add_node("human_review", human_review)
builder.add_node("send_reply", send_reply)

# Add edges
builder.add_edge(START, "read_email")
builder.add_edge("read_email", "classify_intent")
builder.add_edge("classify_intent", "search_documentation")
builder.add_edge("classify_intent", "bug_tracking")
builder.add_edge("search_documentation", "write_response")
builder.add_edge("bug_tracking", "write_response")
builder.add_edge("send_reply", END)
```

---

## Resumen

| Lección | Idea central |
|---|---|
| L1 | Estado + nodos (funciones) + aristas; el grafo se compila e invoca |
| L2 | Super steps y reductores: el control sigue a las aristas, los datos no |
| L3 | Aristas condicionales o `Command(update, goto)` |
| L4 | Checkpointer + `thread_id` = memoria entre invocaciones |
| L5 | `interrupt` / `Command(resume)`; el nodo se reejecuta desde el inicio |
| L6 | Flujo completo de email con paralelismo, `Command` y human-in-the-loop |

## Checklist

- [ ] Preparé el entorno (`uv sync`, `.env`)
- [ ] L1 — grafo mínimo ejecutado
- [ ] L2 — reductor y paralelismo comprendidos
- [ ] L3 — probé `add_conditional_edges` y `Command`
- [ ] L4 — probé distintos `thread_id`
- [ ] L5 — probé un `resume` con datos complejos
- [ ] L6 — ejecuté la prueba individual y la de lote
- [ ] (Opcional) Probé el grafo en Studio

## Siguiente

Fin del curso 5. El curso 6 es la versión TypeScript (omitida por indicación tuya); el siguiente en Python sería el curso 7 (Introduction to Deep Agents, ya documentado) o el 8 (Project - Ambient Agents with LangGraph).

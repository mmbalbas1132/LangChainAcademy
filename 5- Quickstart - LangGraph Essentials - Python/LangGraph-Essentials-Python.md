# LangGraph: fundamentos de StateGraph

> Traducción al español de las diapositivas *«LangGraph Essentials – Python»* de LangChain Academy.
> Los diagramas originales se han convertido en descripciones, esquemas de texto y fragmentos de código.

## Índice del curso

1. [Orientación sobre LangGraph](#1-orientación-sobre-langgraph)
2. [Fundamentos de LangGraph](#2-fundamentos-de-langgraph)
3. [Construir una aplicación](#3-construir-una-aplicación)

---

## 1. Orientación sobre LangGraph

### Retos de los agentes y las aplicaciones con LLM

Fuente: <https://blog.langchain.com/building-langgraph>

| Reto | Cómo lo resuelve LangGraph |
|---|---|
| **Latencia de segundos**, no de milisegundos | **Paralelización**, que reduce la latencia *real*.<br>**Streaming**, que reduce la latencia *percibida*. |
| Los **agentes de larga duración pueden fallar**, y repetir el trabajo es caro y lento | **Checkpointing**, que abarata cada reintento. |
| La **naturaleza no determinista de la IA** exige puntos de control, aprobaciones y pruebas | **Human-in-the-loop**, que permite colaborar con el usuario.<br>**Trazas, observación y evaluación**, con LangSmith. |

### Diagrama de capas

```
┌───────────────────────────────────────────┐  ┌──────────┐  ┌────────────────────┐
│               Tu aplicación               │  │  Studio  │  │ LangSmith          │
├─────────────────────────────┬─────────────┤  │ (editor  │  │ (comercial)        │
│ LangGraph                   │  LangChain  │  │  visual  │  │ · Depuración       │
│  · StateGraph SDK           │             │  │  del     │  │ · Playground       │
│  · Functional SDK           │             │  │  grafo)  │  │ · Gestión prompts  │
│  · PregelLoop (runtime de   │             │  │          │  │ · Anotación        │
│    paso de mensajes)        │             │  │          │  │ · Pruebas          │
├─────────────────────────────┴─────────────┤  │          │  │ · Monitorización   │
│      Alojado en LangSmith Deployments     │  │          │  │                    │
└───────────────────────────────────────────┘  └──────────┘  └────────────────────┘
```

- **LangGraph** ofrece dos SDK: **StateGraph**, en el que se centra este curso, y **Functional**. Ambos se ejecutan sobre **PregelLoop**, un *runtime* basado en paso de mensajes.
- **LangChain** se usa junto a LangGraph para modelos, herramientas y otros componentes.
- La aplicación puede desplegarse en **LangSmith Deployments**.
- **Studio** permite ver y depurar el grafo de forma visual.
- **LangSmith**, la parte comercial, aporta depuración, playground, gestión de prompts, anotación, pruebas y monitorización.

---

## 2. Fundamentos de LangGraph

### StateGraph: componentes y capacidades

- **Estado (State):** los datos.
- **Nodos (Nodes):** las funciones.
- **Aristas (Edges):** el flujo de control.
  - En serie y en paralelo.
  - Condicionales.
- **Checkpointing / memoria.**
- **Human in the loop:** interrupciones.

### Nodos y estado

```
 START
   │
   ▼
 node_a  ──lee──▶  State  ◀── graph.invoke({...})
   │     ──escribe─▶
   ▼
  END
```

```python
from typing import List, TypedDict

class State(TypedDict):
    nlist: List[str]

def node_a(state: State):
    ...
    return {"nlist": [note]}
```

- El **estado** es un `TypedDict` compartido por todo el grafo. `graph.invoke({...})` le da sus valores iniciales.
- Un **nodo** es una función normal: **recibe el estado** y **devuelve un diccionario con las claves que quiere actualizar**. No hace falta devolver el estado completo.
- El flujo va de `START` a los nodos y de ahí a `END`.
- La segunda versión de la diapositiva muestra el nodo con una explosión (💥): un nodo puede hacer *cualquier cosa*, como llamar a un LLM, a una API o ejecutar código. Lo único que le importa a LangGraph es que lee y actualiza el estado.

### Aristas: flujo de control

| Tipo | Clase de arista | Descripción |
|---|---|---|
| **En serie** | Arista normal | Los nodos se ejecutan uno tras otro y cada uno ocupa su propio *superpaso*. |
| **En paralelo** | Arista normal | Un nodo se ramifica hacia varios nodos que se ejecutan **a la vez, en el mismo superpaso**. |
| **Condicional** | Arista condicional | Tras un nodo, una función decide **a qué rama** ir. Solo se ejecuta una de las posibles. |
| **Map-Reduce** | Arista condicional | Un nodo lanza un número **variable** de ramas (V1 … Vn), que después confluyen en un nodo que combina los resultados. |

### Superpasos (*super steps*)

Un **superpaso** es una «ronda» de ejecución del grafo. Todos los nodos activos en esa ronda se ejecutan **en paralelo**, y el estado se actualiza **al terminar** la ronda.

Las diapositivas muestran tres grafos:

1. `START → A → (B1, B2, B3 en paralelo) → C → END`
   - Superpasos: `{A}`, `{B1, B2, B3}`, `{C}`.
2. `START → A`, que se ramifica en dos caminos de distinta longitud:
   - `A → B → D`
   - `A → C`
   - Las dos ramas confluyen en `E → END`.
3. El mismo grafo que el 2, con los superpasos marcados:
   - `{A}`
   - `{B, C}`
   - `{D}`, cuando `C` ya ha terminado
   - `{E}`

   El nodo que espera a varias ramas solo se ejecuta cuando han terminado **todas** las que le llegan.

### Reductores (*reducers*)

**Problema:** si dos nodos paralelos escriben en la misma clave del estado durante el mismo superpaso, ¿qué valor gana?

```python
class State(TypedDict):
    nlist: List[str]          # ? ¿qué pasa si dos nodos escriben a la vez?
```

**Solución:** se asocia a la clave una **función reductora** con `Annotated`. Esa función define cómo se combina el valor actual con cada actualización que llega.

```python
import operator
from typing import Annotated

class State(TypedDict):
    nlist: Annotated[list[str], operator.add]
    #               └── tipo ─┘ └ función reductora ┘
```

Con `operator.add`, las listas que devuelve cada nodo **se concatenan** en lugar de sobrescribirse. Sin reductor, la última escritura sustituye al valor anterior, y LangGraph da error si hay escrituras simultáneas en paralelo.

### Aristas condicionales

La ramificación condicional puede expresarse de dos maneras:

- **Arista condicional** (`add_conditional_edges`): una función de enrutado recibe el estado y devuelve el nombre del siguiente nodo.
- **`Command`**: el propio nodo devuelve un `Command(update={...}, goto="siguiente_nodo")`, que actualiza el estado y decide el siguiente paso a la vez.

### Memoria / checkpointers

```
graph.invoke({...})
      │
   START ──▶ [superpaso 1] ──▶ [superpaso 2] ──▶ [superpaso 3] ──▶ END
                 │                 │                 │
             checkpoint        checkpoint        checkpoint
                 └──────────── thread (hilo) ────────┘
```

- Los nodos se ejecutan **en secuencia, superpaso a superpaso**.
- El estado se entrega al nodo **al inicio** de un paso y se actualiza **al final**.
- Al terminar cada superpaso, el estado se guarda en un **checkpoint** (memoria).
- Un **thread** (hilo, identificado por `thread_id`) agrupa una colección de checkpoints.

**Ventajas:**

- **Recuperarse de fallos sin perder el progreso:** se reanuda desde el último checkpoint.
- **Viaje en el tiempo:** se vuelve a un punto bueno conocido y se continúa desde ahí.
- **Estado persistente:** los datos se conservan aunque el grafo no se esté ejecutando.
- **Restaurar el estado en cualquier paso:** se retoma la ejecución desde donde se dejó.

### Interrupciones (Human in the loop)

En Python normal, pedir una entrada al usuario en mitad de un bucle `while True:` bloquea el proceso. LangGraph lo resuelve en tres fases:

1. **Interrumpir para pedir datos ⏰:** un nodo llama a `interrupt(...)` y el grafo se detiene en ese punto.
2. **Suspender mientras espera 💤:** el estado se guarda en el checkpoint. No se consumen recursos y la espera puede durar segundos o días.
3. **Reanudar:** se vuelve a invocar el grafo con `Command(resume=...)` y el mismo `thread_id`, y la ejecución continúa exactamente donde se quedó.

> Las interrupciones **requieren un checkpointer**, porque es lo que permite guardar y recuperar el estado entre la pausa y la reanudación.

---

## 3. Construir una aplicación

### Flujo de atención al cliente por correo electrónico

El objetivo es simular un flujo de soporte al cliente por correo electrónico, centrado en los aspectos propios de LangGraph:

- Estado y nodos.
- Aristas:
  - En serie.
  - En paralelo.
  - Condicionales.
- Memoria.
- Interrupciones.

**Grafo de la aplicación:**

```
__start__
    │
read_email                   (leer el correo)
    │
classify_intent              (clasificar la intención)
    │
    ├──────────────┬────────────────────────┐   (condicional / paralelo)
bug_tracking   search_documentation          │   (registrar error / buscar en la documentación)
    └──────┬───────┘                         │
     write_response           (redactar la respuesta)
           │
    ┌──────┴────────┐
human_review 🧑    │         (revisión humana mediante interrupción)
    │               │
    └──▶ send_reply ◀┘        (enviar la respuesta)
              │
          __end__
```

---

## Conclusión

**¡Enhorabuena!** 🎉 Ya conoces los fundamentos de StateGraph:

- Estado.
- Nodos.
- Aristas en serie, en paralelo y condicionales.
- Reductores.
- Superpasos.
- Memoria con checkpointers.
- Interrupciones para human-in-the-loop.

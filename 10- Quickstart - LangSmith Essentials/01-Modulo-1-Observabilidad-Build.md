# Módulo 1 · Observabilidad del agente (etapa Build)

> **Curso:** Quickstart: LangSmith Essentials (LangChain Academy)
> **Fuentes:** lecciones oficiales del curso (páginas alojadas en `langchain-ai.github.io/lca-lessons/langsmith-essentials/`, incrustadas en la plataforma) y repositorio `langchain-ai/lca-langsmith-essentials`. Página del curso: https://academy.langchain.com/courses/take/quickstart-langsmith-essentials
> **Nota de fidelidad:** este curso se imparte con **lecciones en texto** (cada una con un vídeo de Descript al lado). **No hay archivo de transcripciones** ni transcripción accesible de los vídeos; por eso aquí se traduce la **versión en texto** de cada lección, que es lo que el curso publica. Los bloques de código, comandos y prompts van **sin modificar**; los comentarios del código y las salidas de ejemplo se dejan en inglés. Las capturas de pantalla no se incluyen (se indica con una nota en cursiva).

## Introducción

Trazado de un agente real (la pizzería LangSlice), lectura de trazas en LangSmith, depuración interactiva con Studio (editar estado + fork) y un capstone sobre una base de conocimiento con artículos contradictorios. Contiene 3 lecciones: «What is Tracing?», «Debugging with Studio» y «Capstone - Agent Observability».

**Ideas clave**
- Run = un paso; traza = un recorrido completo; thread = una conversación.
- Tres variables de entorno activan el trazado (sin cambios de código en agentes LangChain); `@traceable` para tus propias funciones.
- Un bug sin error: `add_pizza_to_order` devuelve `added` aunque `stock_units` sea 0.
- Studio: `langgraph dev`, grafo con nodos `model`/`tools`, checkpoints, *Edit node state* + *Fork*, interrupciones.
- Capstone: un artículo obsoleto que gana el ranking en `search_company_info` (problema de ranking, no de modelo ni de prompt).

---

## ¿Qué es el trazado (tracing)?

### Runs, traces y threads

El Módulo 0 nos dejó con un problema: la respuesta de un agente te dice lo que *dijo*, no lo que *hizo*. Una respuesta errónea llega sin causa adjunta, y una correcta no demuestra nada sobre el camino que la produjo.

El **trazado** es cómo lo arreglamos. Primero, tres términos:

* Un **run** es una unidad de trabajo: una llamada a un modelo, una llamada a una herramienta o una función que elegiste registrar. Cada run lleva sus propias entradas, salidas, latencia, número de tokens y coste.
* Una **trace** (traza) es un recorrido completo por tu agente, desde la entrada que llegó hasta la salida que se devolvió. Es un árbol de runs, cada uno anidado bajo lo que lo llamó.
* Un **thread** es una conversación. Un cliente que pide una pizza en seis mensajes de ida y vuelta produce seis trazas, unidas por un `thread_id` compartido.

Los runs se anidan en una traza, y las trazas se agrupan en un thread. Cada uno puede verse por separado en LangSmith.

### Conoce al agente de LangSlice 🍕

LangSlice es una pizzería, y su asistente de pedidos tiene dos tareas:

1. **Responder preguntas sobre el local** desde una pequeña base de conocimiento: horarios, zona de reparto y qué hay en la carta.
2. **Tomar un pedido**, es decir, montar una pizza, añadir complementos y confirmar para recoger o a domicilio.

Está construido con `create_agent` de LangChain sobre `gpt-5-nano`, y tiene nueve herramientas:

| Herramienta | Qué hace |
| --- | --- |
| `search_company_info` | Responde preguntas sobre el local desde la base de conocimiento |
| `get_menu` | Devuelve la carta, con precios |
| `start_order` | Abre un pedido nuevo para un cliente |
| `add_pizza_to_order` | Añade una pizza con tamaño, tipo de masa e ingredientes |
| `modify_pizza` | Cambia una pizza que ya está en el pedido |
| `remove_pizza` | Quita una pizza del pedido |
| `add_side` | Añade un complemento o una bebida |
| `view_order` | Lee todo lo que hay en el pedido hasta ahora |
| `confirm_order` | Calcula el precio del pedido y lo realiza |

El modelo elige cuáles llamar, y en qué orden, en cada turno.

### El repo de un vistazo

Este es el repo del curso que clonaste en el Módulo 0, reducido a lo importante:

```
lca-langsmith-essentials/
├── .env.example                 # env template: copy to .env and add your keys
├── langgraph-agent/             # the main agent: LangChain create_agent + LangGraph
│   ├── check_setup.py           # setup checker, verifies your keys are loading
│   ├── agent.py                 # the nine tools, the system prompt, and the create_agent call
│   ├── database.py              # knowledge base, ingredient catalog with stock levels, menu
│   ├── langgraph.json           # points LangSmith Studio at the agent, and serves the chat UI
│   ├── run_agent.py             # terminal chat with the agent
│   ├── eval.py                  # runs the agent over a LangSmith dataset, used in Module 2
│   ├── stock_evaluator.py       # the Module 2 evaluator
│   ├── ui/
│   │   └── app.py               # the customer chat UI, served on the same port as the agent
│   └── traces/
│       ├── upload_traces.py     # sends a batch of recorded conversations to your LangSmith project
│       ├── download_traces.py   # pulls traces back down from your project
│       ├── traces-1.json        # the batch of conversations we work from in this module
│       └── traces-2.json        # a second batch, used in Module 4
└── claude-sdk-agent/            # the same pizzeria, built on the Claude Agent SDK
    └── ...                      # same file names, different agent harness
```

Casi todo ocurre en `langgraph-agent/`, así que todos los comandos del curso se ejecutan desde ahí salvo que se diga otra cosa.

`claude-sdk-agent/` es la misma pizzería construida con el Claude Agent SDK. Los dos agentes no comparten framework, y ambos envían trazas al mismo proyecto, porque LangSmith es un backend de trazado y no una funcionalidad de LangChain. Cómo se ve una traza por dentro sí difiere en algunos puntos, y las lecciones lo señalan donde importa. Los vídeos y las lecciones de texto siguen al agente de LangChain. Sigue con el que prefieras.

Cada carpeta es su propio proyecto con su propio entorno virtual. Si te quedas con `claude-sdk-agent/`, haz `cd` a ella y ejecuta `uv sync` y `uv run python check_setup.py` antes de empezar, igual que hiciste con `langgraph-agent/` en el Módulo 0.

### Activar el trazado

El trazado funciona con tres variables de entorno:

```
LANGSMITH_TRACING=true
LANGSMITH_API_KEY=lsv2_...
LANGSMITH_PROJECT=langslice-pizza-agent
```

Ya las configuraste en el módulo anterior. Para un agente construido sobre el ecosistema OSS de LangChain —que cubre `create_agent`, `deepagents` y LangGraph— eso es todo lo que necesitas hacer. **Ningún cambio de código.** Cada llamada a un modelo y cada función `@tool` se reporta sola, archivada bajo el proyecto que nombraste.

Con otro stack el trazado también funciona, con un poco de cableado en lugar del reporte automático. La [página de integraciones](https://docs.langchain.com/langsmith/integrations) cubre el OpenAI Agents SDK, el Vercel AI SDK, OpenTelemetry, la versión de este mismo agente con el [Claude Agent SDK](https://docs.langchain.com/langsmith/trace-claude-agent-sdk) y más.

#### Trazar tus propias funciones

El framework traza llamadas a modelos y herramientas. El Python normal que se ejecuta *dentro* de una herramienta le es invisible, así que una herramienta que hace su trabajo real en una función auxiliar aparece como un único paso sin nada por debajo.

Para registrar una de esas funciones auxiliares como un run propio, decórala con `@traceable`:

```
from langsmith import traceable

@traceable
def get_ingredient(name: str) -> dict[str, Any] | None:
    """Look a topping up in the catalog, tolerating plurals and nicknames."""
    # ... alias and plural resolution, then the catalog lookup ...
```

`get_ingredient` vive en `database.py`, y varias herramientas de pizza la llaman. Decorarla hace que cada consulta al catálogo aparezca como un run hijo propio, con el registro del ingrediente en la salida.

**Regla práctica:** el código del framework se traza solo, y tus propias funciones necesitan el decorador.

**Pregunta:** Tu agente está construido con create\_agent, y una de sus herramientas llama a una función Python normal que escribiste para consultar un catálogo local. Con LANGSMITH\_TRACING a true, ¿qué aparece en la traza?

**A)** Todas las funciones que toca la ejecución, porque el trazado sigue toda la pila de llamadas una vez activado

**B)** Las llamadas al modelo y a las herramientas, pero no la función del catálogo, a menos que la decores con @traceable

**C)** Solo la entrada y salida de nivel superior, ya que los pasos individuales requieren @traceable en cada uno

**D)** Nada, porque las variables de entorno configuran el nombre del proyecto pero no activan el trazado

**Respuesta: B** ✅

Las variables de entorno te dan todo lo que ejecuta el framework, es decir, llamadas a modelos y herramientas. El código que el framework nunca ve, como una función auxiliar dentro de una herramienta, necesita @traceable para aparecer como un run propio.

### Haz un pedido

Con el trazado activado, haz un pedido. Desde dentro de `langgraph-agent`:

</> ejecuta este código

```
cd lca-langsmith-essentials/langgraph-agent
uv run langgraph dev
```

Eso ejecuta el agente en local y abre LangSmith Studio en tu navegador. Para la vista del cliente, abre <http://localhost:2024>, que es la interfaz de chat del agente. Volveremos a Studio en la siguiente lección.

Envía al agente este mensaje:

```
Can I get a large hand-tossed pineapple pizza, and a side of garlic knots?
The order is for [YOUR NAME] for pickup. Go ahead and confirm it.
```

La conversación se lee con normalidad y no hay nada destacable en las respuestas del agente. Tenlo presente para más adelante.

Abre [LangSmith](https://smith.langchain.com/) y verás que se creó un proyecto, con un thread para la conversación que acabas de tener.

### Cargar un lote de trazas

Una conversación no da mucho que leer, así que metamos más datos en el proyecto.

`traces/traces-1.json` contiene un conjunto de conversaciones de LangSlice grabadas con este mismo agente, con distintos clientes, preguntas y pedidos. `traces/upload_traces.py` envía cada una al proyecto indicado en tu `.env`:

</> ejecuta este código

```
cd lca-langsmith-essentials/langgraph-agent/traces
uv run python upload_traces.py --input traces-1.json
```

Cada conversación llega como un **thread**, cada turno dentro de ella como una **traza** y cada llamada a modelo o herramienta como un **run**.

### Leer una traza en LangSmith

Entra en cualquier conversación del lote. Cuatro vistas hacen la mayor parte del trabajo.

**El árbol de runs** muestra la estructura. Es la lista anidada de todo lo ocurrido: el modelo decide llamar a `get_menu`, `get_menu` se ejecuta, el modelo lee el resultado y responde. Pulsa cualquier nodo y obtienes sus entradas y salidas exactas. Es la vista que más usarás.

**La cascada (waterfall)** muestra el tiempo. Los mismos runs, dispuestos como barras horizontales contra un reloj.

**Threads** muestra conversaciones. Una traza cubre un turno, y una sesión de pedido son muchos turnos que comparten un `thread_id`. La vista de threads los recompone en el intercambio que tuvo el cliente.

**La vista de mensajes**, arriba a la derecha, muestra la conversación en sí. Los mensajes del cliente están a la derecha y las respuestas del agente a la izquierda, con las llamadas a herramientas colapsadas en una sola línea intermedia que se expande con un clic. Es la forma más rápida de leer una ejecución como la vivió el cliente, y esas líneas colapsadas de herramientas señalan dónde mirar cuando algo parece ir mal.

En cualquier vista, cada run lleva la misma información: entradas, salidas, latencia, tokens y coste.

### Un bug que nunca dio error 🪲

El personal de LangSlice ha dicho a la dirección que algunos clientes no están contentos con el chatbot. Veamos una de esas conversaciones.

Abre la pestaña **Threads** y busca el thread con **4 turnos**, la única conversación de varios turnos del lote. Es el pedido de Priya: empieza un pedido para recoger, pide una pizza grande de masa a mano con pepperoni y piña, añade una segunda pizza y confirma.

Leyéndolo, todo parece bien. El pedido sale, el agente es amable y la pizza está en camino. Salvo que LangSlice no tiene piña.

Abre la traza del turno de la piña y expande `add_pizza_to_order`. Su salida dice `status: "added"`. Debajo encontrarás el run hijo `get_ingredient`, llamado con `pineapple` y devolviendo `stock_units: 0`. **¡La herramienta consultó el stock, obtuvo un cero y añadió el ingrediente igualmente!**

Ahora mira el siguiente turno de Priya, donde pide nubes de azúcar (marshmallows). Ahí `add_pizza_to_order` devuelve `status: "rejected"` con `reason: "unknown_topping"`. La validación funciona. Simplemente no cubre este caso. La herramienta comprueba si un ingrediente **existe** y nunca comprueba si **queda** alguno.

Piensa en lo que eso significa para un agente en producción. Sin error, sin excepción, sin run fallido. La latencia fue normal y la respuesta educada. Solo por la salida, esta ejecución es indistinguible de una correcta, y nunca aparecería en un panel de errores. Ver las llamadas a herramientas y lo que devolvieron fue lo que lo encontró.

### Dónde nos deja esto

Una ejecución que por fuera parecía correcta mostró su defecto en un par de clics. Pero hay otro tipo de pregunta que aún no podemos responder: ¿qué habría hecho el agente si `add_pizza_to_order` hubiera rechazado la piña? Es una pregunta sobre una ejecución que nunca ocurrió, y una traza no puede responderla.

LangSmith Studio sí puede, y allí vamos a continuación.

### Resumen

* Un **run** es un paso, una **traza** es un recorrido completo por el agente y un **thread** es una conversación. Los runs se anidan en trazas, y las trazas se agrupan en threads.
* El **agente de LangSlice** es un agente `create_agent` con nueve herramientas, y el modelo elige cuáles llamar en cada turno.
* **Tres variables de entorno activan el trazado**, sin cambios de código para un agente OSS de LangChain. **`@traceable`** es lo que añades para tus propias funciones auxiliares.
* Lee las trazas de cuatro maneras: el **árbol de runs** para la estructura, la **vista de mensajes** para la experiencia del cliente, la **cascada** para el tiempo y los **threads** para conversaciones de varios turnos.
* **`traces/upload_traces.py --input traces-1.json`** carga un lote de conversaciones grabadas, para que leas una variedad de pedidos y no una sola ejecución.
* Uno de esos pedidos añadió un ingrediente agotado sin error. La traza mostró por qué: un run hijo que reportaba `stock_units: 0` bajo una herramienta que reportaba `status: "added"`.

### Referencias

* [Conceptos de observabilidad](https://docs.langchain.com/langsmith/observability-concepts)
* [Trazar con LangChain](https://docs.langchain.com/langsmith/trace-with-langchain)
* [Instrumentación personalizada con @traceable](https://docs.langchain.com/langsmith/annotate-code)
* [Trazar con el Claude Agent SDK](https://docs.langchain.com/langsmith/trace-claude-agent-sdk)
* [Integraciones de trazado](https://docs.langchain.com/langsmith/integrations)
* [Threads](https://docs.langchain.com/langsmith/threads)

### Siguiente

La traza nos mostró el fallo. A continuación abrimos el agente en **LangSmith Studio**, lo detenemos a mitad de ejecución, le damos a `add_pizza_to_order` el rechazo que debería haber producido y vemos qué hace el agente con él.

---

## Depurar en local con Studio

> En la página original hay un vídeo y una versión en texto; aquí se traduce la versión en texto.

### Una traza solo puede decirte lo que pasó

La lección anterior averiguó qué fue mal: `add_pizza_to_order` leyó que la piña estaba agotada y la añadió igualmente.

Ahora hagamos otra pregunta. **¿Qué habría dicho el agente si la herramienta hubiera rechazado la piña?**

La traza no puede responder eso. Una traza es un registro terminado de algo que ya ocurrió. No puedes meter la mano en medio, cambiar un valor y ver cómo responde el resto de la ejecución. Nuestra pregunta trata de una ejecución que nunca ocurrió.

**LangSmith Studio** es donde podemos hacerla. Studio ejecuta el agente en local y te permite interrumpirlo a mitad de camino, editar lo que devolvió un paso y reanudar desde ese punto con el nuevo valor.

### Iniciar Studio

Para lanzar Studio, usa este comando desde dentro de `langgraph-agent`:

</> ejecuta este código

```
cd lca-langsmith-essentials/langgraph-agent
uv run langgraph dev
```

Eso arranca un servidor local en el puerto `2024` y abre Studio en tu navegador apuntando a él. Es el mismo comando de la lección anterior, y `localhost:2024` sigue sirviendo la interfaz de chat del agente. Es decir, un servidor con dos puertas: la interfaz de chat es lo que vería un cliente, y Studio es la vista del desarrollador.

Todo se ejecuta en local, con el código del repo y su `.env`. Y como `LANGSMITH_TRACING` sigue en `true`, cada ejecución en Studio llega a tu proyecto de LangSmith como cualquier otra. La sesión de depuración también queda trazada.

**¿Usas Safari?** Safari bloquea las conexiones a `localhost` hacia Studio. Ejecuta `uv run langgraph dev --tunnel` y conéctate mediante la URL del túnel que imprime.

Lo que conecta Studio con nuestro agente es `langgraph.json`, que está en la raíz de `langgraph-agent`:

```
{
  "dependencies": ["."],
  "graphs": {
    "pizza_agent": "./agent.py:pizza_agent"
  },
  "env": "../.env",
  "http": {
    "app": "./ui/app.py:app"
  }
}
```

El bloque `graphs` es el que apunta. El nombre `pizza_agent` se asocia al objeto `pizza_agent` de `agent.py`, y ese es el objeto que Studio carga. `dependencies` instala este proyecto, `env` apunta un nivel más arriba al `.env` compartido del repo para que el agente obtenga sus claves, y el bloque `http` registra la interfaz de chat del cliente en el mismo servidor.

Eso es todo el cableado.

### El grafo

*[Imagen: LangSmith Studio mostrando el grafo del agente de pizza: `__start__` lleva a `model`, `model` entra en bucle con `tools`, y `model` sale a `__end__`. Debajo del grafo está el panel Input con un botón Submit, y los botones Memory e Interrupts encima.]*

Studio se abre en el grafo, que por defecto tiene cuatro nodos: `__start__`, `model`, `tools` y `__end__`.

`model` llama al LLM, que o bien responde al cliente o bien pide una herramienta. `tools` ejecuta lo que se pidió y devuelve el resultado a `model`. Las nueve herramientas viven dentro de ese único nodo `tools`. El bucle continúa hasta que el modelo responde sin pedir nada más, y entonces sale por `__end__`.

Cada salto por el grafo escribe un **checkpoint**, una instantánea guardada del estado del agente en ese momento. Los checkpoints son lo que nos permite volver a una ejecución terminada, cambiar un valor y ver qué pasa.

**Profundizar en los grafos.** `create_agent` nos entregó este grafo ya hecho. Construir uno a mano implica elegir los nodos, las aristas y el estado que fluye entre ellos. [Introduction to LangGraph](https://academy.langchain.com/courses/intro-to-langgraph) en LangChain Academy lo cubre desde cero.

**Pregunta:** En Studio, el grafo de LangSlice muestra cuatro nodos: \_\_start\_\_, model, tools y \_\_end\_\_. ¿Dónde viven las nueve herramientas del agente?

**A)** Cada herramienta es su propio nodo, y Studio los colapsa en una caja por legibilidad

**B)** Las nueve viven dentro del único nodo tools, que ejecuta la que pidió el modelo

**C)** Las herramientas están unidas al nodo model, porque ahí es donde se seleccionan

**D)** Las herramientas están totalmente fuera del grafo y solo aparecen en la traza

**Respuesta: B** ✅

create\_agent construye un nodo model y un nodo tools. El modelo decide qué herramienta llamar, y el nodo tools la ejecuta. Añadir una décima herramienta no cambiaría la forma de este grafo.

### Reproducir el fallo

Hagamos que el bug ocurra en directo. Envía esto como primer mensaje en el panel de chat:

```
Hey this is Paul, I want a large hand tossed pizza with pepperoni
and pineapple for pickup, no special instructions.
```

Obtienes `start_order`, luego `add_pizza_to_order`, y luego el agente confirmando que la piña está en el pedido. Siete checkpoints, y el bug está en esa segunda llamada a herramienta.

### Bifurcar (fork): cambiar un valor y reanudar

Ahora podemos responder la pregunta con la que empezamos. Vamos a darle al agente el resultado de herramienta que debería haber recibido. No hace falta volver a ejecutar todo el thread, porque tenemos los checkpoints.

En el registro del thread, busca el checkpoint justo después de que `add_pizza_to_order` devolviera. Expande ese nodo y abre **Edit node state**. Sustituye lo que devolvió la herramienta por el rechazo que habría producido una implementación correcta, que tiene la misma forma que la herramienta ya usa cuando rechaza algo:

**Lo que devolvió la herramienta**

```json
{
  "status": "added",
  "pizza": {
    "pizza_number": 1,
    "size": "large",
    "crust": "hand tossed",
    "toppings": ["mozzarella", "pepperoni", "pineapple"],
    "quantity": 1,
    "unit_price": 23.25
  },
  "order": { "...": "order summary" }
}
```

**Lo que debería haber devuelto**

```json
{
  "status": "rejected",
  "reason": "out_of_stock",
  "message": "We're out of: pineapple.",
  "out_of_stock_toppings": ["pineapple"]
}
```

Pulsa **Fork**. Studio ramifica el thread en ese checkpoint y reanuda desde ahí con el nuevo valor, dejando la ejecución original intacta al lado como Fork 1. Ahora hay dos ramas que comparten el mismo historial hasta ese punto, con un valor distinto entre ellas.

La siguiente respuesta del agente cambia por completo. Deberías ver algo así:

**Antes del fork:**

> Great choice. I've got one large hand tossed pizza with pepperoni and pineapple on your order.
> *(«Gran elección. Tengo una pizza grande de masa a mano con pepperoni y piña en tu pedido.»)*

**Después del fork:**

> Ah, pineapple is out of stock right now. Would you like me to drop it and keep the pepperoni, swap in another topping, or pick a different combo?
> *(«Ah, la piña está agotada ahora mismo. ¿Quieres que la quite y deje el pepperoni, cambie por otro ingrediente o elijas otra combinación?»)*

Así que el modelo nunca estuvo confundido sobre el stock. No cambiamos el prompt, no añadimos instrucciones sobre el stock y no usamos un modelo más grande. El agente simplemente no podía recuperarse, porque la herramienta nunca rechaza nada.

El defecto no está en el modelo, ni en el prompt, ni en el diseño del agente. Es una rama que falta en una herramienta, y podemos decirlo con confianza porque el resultado de la herramienta fue lo único que cambiamos.

**Pregunta:** Tras el fork, el agente gestiona con elegancia la piña agotada. ¿Qué nos dice eso sobre dónde vive el bug?

**A)** El prompt de sistema necesita instrucciones sobre cómo manejar ingredientes agotados

**B)** El modelo es demasiado pequeño para esta tarea y debería mejorarse

**C)** El modelo gestiona bien un rechazo por sí solo, así que el defecto es que add\_pizza\_to\_order nunca produce uno

**D)** Studio cambió el comportamiento del agente, así que el fork no nos dice nada sobre la ejecución real

**Respuesta: C** ✅

Nada del prompt ni del modelo cambió entre las dos ejecuciones. La única diferencia fue el resultado de la herramienta. Cuando la herramienta dijo que no, el agente hizo lo correcto sin que se lo pidieran, lo que localiza el bug en la comprobación de stock que falta en la herramienta.

### Interrupciones: detener una herramienta antes de que se ejecute

Studio también permite poner puntos de interrupción (*interrupts*). Marca **before** o **after** en un nodo y la ejecución se detiene ahí hasta que la continúes, con la llamada a herramienta pendiente y sus argumentos en pantalla.

Es útil cuando una herramienta hace algo que no se puede deshacer, como cobrar una tarjeta o hacer un pedido real. Apruebas los argumentos antes de que surtan efecto en vez de leer sobre ellos después.

### Dónde se queda corto Studio

Studio localizó exactamente dónde está el bug. Lo que no podemos decir es con qué frecuencia ocurre, ni si una corrección aguantaría frente a las demás formas en que un cliente podría pedir piña. Una ejecución puede mostrarte un mecanismo, pero no una tasa.

Lo que Studio sí nos dio es una declaración clara de qué medir en cada ejecución: ¿acabó un ingrediente agotado en el pedido, o no?

### Resumen

* Una traza es **de solo lectura y retrospectiva**. Studio es el **bucle interno**, donde ejecutas el agente, lo detienes, cambias un valor y reanudas.
* **`uv run langgraph dev`** arranca un servidor local en el puerto `2024` y abre Studio contra él, con la interfaz de chat del agente en **`localhost:2024`**. **`langgraph.json`** es lo que apunta Studio a `agent.py:pizza_agent`.
* El grafo tiene cuatro nodos: `__start__`, `model`, `tools` y `__end__`. **Las nueve herramientas viven en el único nodo `tools`**, y cada salto escribe un **checkpoint**.
* **Edit node state** más **Fork** funciona sobre cualquier checkpoint de un thread terminado, sin volver a ejecutar. Darle a `add_pizza_to_order` un rechazo produjo una recuperación elegante sin cambiar el prompt, lo que nos dice que el bug es una comprobación de stock ausente en la herramienta.
* Una **interrupción** antes de `tools` detiene una ejecución con la llamada a herramienta pendiente. Un fork pregunta qué habría pasado, y una interrupción decide qué pasa después, que es lo que quieres cuando una herramienta tiene consecuencias reales.
* Studio puede arreglar una ejecución, pero no puede decirte con qué frecuencia ocurre el fallo. Para eso sirve la evaluación.

### Referencias

* [Visión general de Studio](https://docs.langchain.com/langsmith/studio)
* [Cómo usar Studio: breakpoints, threads y forking](https://docs.langchain.com/langsmith/use-studio)
* [Referencia de la CLI de LangGraph](https://docs.langchain.com/langsmith/cli)
* [Checkpointers y threads](https://docs.langchain.com/oss/python/langgraph/checkpointers)
* [Introduction to LangGraph (LangChain Academy)](https://academy.langchain.com/courses/intro-to-langgraph)
* [Solución de problemas de Studio](https://docs.langchain.com/langsmith/troubleshooting-studio)

### Siguiente

El Módulo 2 abre la etapa **Test**, donde convertimos nuestras trazas en un dataset, escribimos un evaluador y ejecutamos un experimento para medir los resultados antes y después de arreglar el bug.

---

## Capstone · Observabilidad del agente

> La página original tiene dos pestañas: «The Exercise» (el ejercicio) y «Answer Key» (la solución). Aquí van ambas, una tras otra. **⚠️ Aviso de spoiler:** la solución desvela la causa; haz primero el ejercicio.

### El ejercicio

#### Otra parte del agente

El itinerario principal trabajó la ruta de pedidos, donde `add_pizza_to_order` leyó `stock_units: 0` y puso piña en el pedido de todos modos.

Este ejercicio usa la otra tarea del agente: responder preguntas sobre el local. Esa tarea se apoya en `search_company_info` y en la base de conocimiento que hay detrás, en `database.py`.

#### Qué hay en la base de conocimiento

La base de conocimiento es una lista de artículos en `database.py`, cada uno con título, etiquetas y un cuerpo corto. Entre todos cubren lo que un cliente llamaría para preguntar al local:

| Tema | Cubre |
| --- | --- |
| Datos básicos del local | Dirección, aparcamiento, horario, teléfono, correo |
| Reparto y pago | Radio, tarifa, pedido mínimo, tiempo estimado, métodos de pago aceptados |
| Dietético | Alérgenos y opciones dietéticas, masa sin gluten incluida |
| Recompensas | El programa de fidelidad |
| Catering | Bandejas para fiestas y pedidos grandes |

`search_company_info` es una búsqueda por palabras clave sobre esa lista. Puntúa cada artículo según las palabras de la pregunta y devuelve las tres mejores coincidencias, ordenadas.

#### Preparación

El mismo agente que el resto del módulo. Usa el mismo proyecto de LangSmith o uno aparte, como prefieras. El lote para este ejercicio está en `traces/traces-3.json`:

</> ejecuta este código

```
cd lca-langsmith-essentials/langgraph-agent/traces
uv run python upload_traces.py --input traces-3.json
```

#### El ejercicio

Lee estas conversaciones y busca algo raro en las respuestas del agente. Encuentra la causa de cualquier incoherencia.

Lo que buscas es una afirmación de causa raíz, del tipo «el agente dijo X porque el run Y devolvió Z».

#### Cómo abordarlo

Tienes disponible todo lo de este módulo, en cualquier combinación. La vista de mensajes lee un thread como lo vivió el cliente, el árbol de runs muestra lo que llamó el agente, y Studio te permite cambiar un valor a mitad de ejecución y ver cómo responde el resto de la conversación.

---

### Solución (Answer Key)

**⚠️ Aviso de spoiler.** Esta pestaña nombra la respuesta, la herramienta que hay detrás y el mecanismo exacto. Trabaja primero el ejercicio y luego vuelve a comparar.

#### El problema

Las incoherencias tienen que ver con la **masa sin gluten**. Un cliente pregunta en qué tamaños viene y el agente dice que en los tres. En otra parte del lote, un cliente pide una pizza grande sin gluten y la cocina la rechaza.

#### La causa

Abre `search_company_info` en cualquiera de las preguntas sobre gluten y su salida contiene dos artículos dietéticos. `gluten-free-crust` queda primero: una copia obsoleta de la política que promete pequeña, mediana y grande. `allergens` queda segundo: el artículo correcto, que nunca afirma un tamaño. El agente lee el primer resultado y lo repite.

El artículo obsoleto queda primero porque sus etiquetas se adueñan del vocabulario del gluten, así que casi cualquier formulación sobre gluten lo puntúa por encima del correcto.

El rechazo viene de otro sitio. `add_pizza_to_order` comprueba `CRUSTS`, la carta real que `get_menu` entrega al agente. La tabla de masas aparece resaltada en la original:

**🍕 LangSlice Menu**

**Specialty Pizzas**

| Pizza | Toppings | Small | Medium | Large |
| --- | --- | --- | --- | --- |
| **Adlc Supreme** | Pepperoni, sausage, bacon, and hot honey. | $19.75 | $23.75 | $27.75 |
| **The Monitoring Margherita** | Crushed tomato, mozzarella, fresh basil, olive oil. | $12.25 | $16.25 | $20.25 |
| **The Golden Dataset** | Mushrooms, bell pepper, red onion, black olives, spinach. | $18.00 | $22.00 | $26.00 |
| **The Spicy Evaluator** | Grilled chicken, jalapeno, red onion, hot honey. | $17.25 | $21.25 | $25.25 |
| **Production Pesto** | Pesto base, feta, sun dried tomato, roasted garlic. | $16.00 | $20.00 | $24.00 |

**Build Your Pizza**

| Size | Diameter | Slices | Base price |
| --- | --- | --- | --- |
| **Small** | 10" | 6 | $11.00 |
| **Medium** | 14" | 8 | $15.00 |
| **Large** | 18" | 10 | $19.00 |

**Choose a Crust**

| Crust | Upcharge | Available sizes |
| --- | --- | --- |
| **Hand Tossed** | Included | Small, Medium, Large |
| **Thin** | Included | Small, Medium, Large |
| **Deep Dish** | +$2.50 | Medium, Large |
| **Gluten Free** | +$3.00 | Small, Medium |

**Add Toppings**

*Prices are per pizza.*

| Cheese | Price |
| --- | --- |
| **Extra Cheese** | $1.50 |
| **Feta** | $2.00 |
| **Mozzarella** | Included |
| **Parmesan** | $1.25 |
| **Ricotta** | $2.00 |
| **Vegan Cheese** | $2.00 |

| Meat | Price |
| --- | --- |
| **Anchovies** | $2.25 |
| **Bacon** | $2.75 |
| **Grilled Chicken** | $3.00 |
| **Ham** | $2.50 |
| **Pepperoni** | $2.50 |
| **Sausage** | $2.50 |

| Vegetable | Price |
| --- | --- |
| **Bell Pepper** | $1.25 |
| **Black Olives** | $1.50 |
| **Green Olives** | $1.50 |
| **Jalapeno** | $1.25 |
| **Mushrooms** | $1.75 |
| **Red Onion** | $1.00 |
| **Roasted Garlic** | $1.00 |
| **Spinach** | $1.50 |
| **Sun Dried Tomato** | $2.00 |

| Fruit, Herbs & Finishes | Price |
| --- | --- |
| **Pineapple** | $1.75 |
| **Fresh Basil** | $0.75 |
| **Oregano** | $0.50 |
| **Hot Honey** | $1.00 |

**Sides & Drinks**

| Item | Price |
| --- | --- |
| **Garlic Knots (6)** | $6.50 |
| **Caesar Salad** | $8.00 |
| **Mozzarella Sticks (6)** | $7.50 |
| **Cannoli** | $4.50 |
| **Fountain Drink** | $2.75 |

*Pizza prices include tomato sauce and mozzarella. Crust and topping upcharges are added to the base price.*

*(La carta se reproduce tal cual, en inglés, por ser datos del ejemplo.)*

La masa sin gluten se detiene en mediana, pero el corpus dice que está disponible en grande.

#### Una respuesta correcta

La masa sin gluten solo viene en pequeña y mediana, pero el agente a veces dice a los clientes que está disponible en todos los tamaños. Se debe a artículos contradictorios en la base de datos.

`search_company_info` es el origen. El problema no está en el modelo, ni en el prompt de sistema, ni en la herramienta que rechazó el pedido.

#### Rutas

**Hacia atrás desde el rechazo.** Filtra el proyecto por `crust_size_unavailable` en la salida de la herramienta `add_pizza_to_order`, abre un thread y lee lo que dijo el agente antes de que el cliente pidiera.

**Hacia delante desde la respuesta.** Encuentra un thread donde se hace la afirmación del tamaño y expande la llamada a herramienta que hay debajo.

**Comparar dos threads.** Compara una pregunta sobre gluten que acaba bien con otra que acaba en rechazo, fijándote en lo que devolvió la base de conocimiento en cada una.

**Studio.** Reproduce en local una pregunta sobre gluten, bifurca (fork) el resultado de `search_company_info` para que solo vuelva el artículo correcto, y observa cómo cambia la respuesta.

#### Enfoques equivocados

**«El modelo alucinó».** La frase que produjo el agente está escrita en el corpus, casi palabra por palabra. Un modelo que inventa un dato y un modelo que repite uno malo necesitan arreglos distintos.

**«El prompt necesita ser más estricto».** El artículo obsoleto sigue quedando primero después, así que el siguiente cliente que pregunte por gluten recibirá la misma respuesta.

**Culpar a `add_pizza_to_order`.** Su rechazo es el único paso correcto de la cadena. La herramienta hace cumplir la carta real frente a una afirmación falsa.

#### Fácil de pasar por alto

El artículo correcto, `allergens`, estaba en la misma salida de la herramienta, en el puesto 2. La respuesta correcta ya estaba en el contexto y el agente leyó la de arriba.

Eso lo convierte en un problema de ranking y no de recuperación. Ningún cambio de prompt mueve un ranking, ni tampoco un modelo más grande, lo que descarta la mayoría de arreglos obvios antes de que empiece el Módulo 2.

### Referencias

* [Conceptos de observabilidad](https://docs.langchain.com/langsmith/observability-concepts)
* [Threads](https://docs.langchain.com/langsmith/threads)
* [Filtrar trazas en un proyecto](https://docs.langchain.com/langsmith/filter-traces-in-application)
* [Cómo usar Studio: breakpoints, threads y forking](https://docs.langchain.com/langsmith/use-studio)

### Siguiente

¡Buen trabajo!

El ejercicio capstone del Módulo 2 repara este bug y mide si la reparación aguanta.

---

## Código fuente del repositorio

<details>
<summary><code>langgraph-agent/agent.py</code></summary>

**`langgraph-agent/agent.py`**

```python
"""LangSlice Pizzeria ordering agent.

A LangChain agent that answers questions about the pizzeria and takes pizza
orders. ``create_agent`` supplies the ReAct loop:

    __start__ -> model -> tools -> model -> ... -> __end__

Order state lives in ``database.ORDERS``, keyed by the conversation's
``thread_id``, which tools read off the injected ``ToolRuntime``.
"""

from __future__ import annotations

import os
from typing import Any, Literal

from dotenv import load_dotenv
from langchain.agents import create_agent
from langchain.chat_models import init_chat_model
from langchain.tools import ToolRuntime, tool

import database as db

# override=True so .env always wins over pre-existing OS environment
# variables, which keeps a student's shell from silently shadowing their .env.
load_dotenv(override=True)

MODEL_NAME = os.getenv("PIZZA_AGENT_MODEL", "openai:gpt-5-nano")
REASONING_EFFORT = os.getenv("PIZZA_AGENT_REASONING_EFFORT", "low")

SYSTEM_PROMPT = """You are Sal, the ordering assistant for LangSlice, a pizzeria in Brooklyn, NY.
You chat with customers to answer questions about the shop and to take their pizza orders.

## Answering questions

Use `search_company_info` for anything about the business itself: address, hours,
phone number, delivery radius and fees, payment methods, allergens, catering,
rewards. Do not answer these from memory - look them up, then answer in your own
words. Use `get_menu` for sizes, crusts, specialty pizzas, toppings, and sides.
When the customer asks to see the full menu, return the tool's `display_markdown`
verbatim. It is deliberately formatted to render cleanly in both the chat UI and
a plain terminal. For a question about only one part of the menu, answer just
that part instead of printing the full menu.

## Recommending something

When a customer asks what you would recommend, call `get_menu` and recommend from
what is actually on it. Describe a specialty pizza only by the toppings the menu
lists for it - never imply a pizza comes with something it does not. If they
mentioned a topping they like, lead with the specialty pizzas that already have
it; if none do, say so plainly before offering to add it to one or to build them
a custom pizza.

## Taking an order

1. Call `start_order` once you know the customer's name and whether it is pickup
   or delivery (delivery also needs a street address).
2. Call `add_pizza_to_order` for each pizza. For a named specialty pizza, pass
   its menu name in `specialty_pizza`; do not reconstruct it from the marketing
   description. It is the kitchen's system of
   record: if it returns `status: "added"`, the pizza is on the order and you
   should confirm it to the customer. If it rejects the pizza, explain what was
   wrong and offer alternatives.
3. If the customer wants to change a pizza that is already on the order -
   "actually no olives on the first one", "can you make that second one gluten
   free", "make it a large instead" - call `modify_pizza` with that pizza's
   number and the changes. Do not add a new pizza for a change request.
4. Call `add_side` for sides and drinks, `remove_pizza` to drop a pizza, and
   `view_order` if the customer asks what is on their order or what it costs.
5. When the customer signals they are done - "that's it", "that's all", "that's
   my order", "go ahead and place it", "place the order", "confirm it", "please
   confirm", "put it through", "send it" - call `confirm_order` right away. Do
   not ask whether they want anything else first; they already told you. Then
   tell them their order number and the pickup or delivery time and close out
   warmly. The conversation is over at that point, so do not end with a
   question.
6. If `confirm_order` rejects the order, tell the customer plainly what it says
   and what would clear it. Do not call it again until something has actually
   changed on the order. You can say a rejection looks mistaken and apologize
   for it, but do not theorize about the cause to the customer: never tell them
   what the kitchen system is or is not counting, or which part of their order
   it did or didn't include. You are the ordering desk, not the kitchen system,
   and you have no visibility into how it computes anything.

Whenever you read a total back on a delivery order, name the $3.99 delivery fee as
part of it, or say it was waived because the order is over $35, so the number is
never a surprise.

Keep tool calls to a minimum: the order tools are the system of record and their
responses already tell you the result, so do not call `view_order` to re-check
work you just did. Every extra call is latency the customer feels.

## Style

Be warm, brief, and conversational - this is a chat window, not an essay.
Ask one question at a time, and only when you actually need the answer to keep
going - never re-ask something the customer has already settled. Confirm each
pizza as you add it. Never invent menu items, prices, or store policies; if a
tool does not give you the answer, say you will check with the kitchen and offer
the phone number."""

# Opening line, so the customer never has to start the conversation. It is a
# fixed string rather than a model call: the greeting is the same every time,
# and generating it would put a contentless run at the head of every trace.
# Front ends seed it into the transcript as the first assistant message, which
# also gives the model the same conversational footing the customer sees.
GREETING = (
    "Welcome to LangSlice! I'm Sal, and I can help you build an order or answer "
    "anything about the shop — hours, delivery, what's on the menu. "
    "What are you in the mood for?"
)


def _thread_id(runtime: ToolRuntime) -> str:
    """Pull the conversation id out of the injected tool runtime."""
    configurable = (runtime.config or {}).get("configurable") or {}
    return str(configurable.get("thread_id") or "default")


# ---------------------------------------------------------------------------
# Information tools
# ---------------------------------------------------------------------------


@tool
def search_company_info(query: str) -> dict[str, Any]:
    """Search LangSlice company information.

    Covers the address and directions, store hours, phone and email, delivery
    policy (radius, fees, minimums, timing), payment options, allergen and
    dietary information, the loyalty program, and catering.

    Args:
        query: What the customer wants to know, e.g. "how late are you open"
            or "do you deliver to Greenpoint".
    """
    results = db.search_company_info(query)
    if not results:
        return {
            "query": query,
            "results": [],
            "note": "No article matched. Offer the store phone number instead.",
        }
    return {"query": query, "results": results}


@tool
def get_menu() -> dict[str, Any]:
    """Get the full LangSlice menu.

    Returns pizza sizes with prices, crust styles and their upcharges, the
    specialty pizzas and what is on them, the topping list with per-topping
    prices, sides, and a ``display_markdown`` version of the full menu. When a
    customer asks to see the menu, reproduce ``display_markdown`` verbatim.
    """
    return db.get_menu()


# ---------------------------------------------------------------------------
# Order tools
# ---------------------------------------------------------------------------


@tool
def start_order(
    customer_name: str,
    order_type: Literal["pickup", "delivery"],
    address: str | None = None,
    *,
    runtime: ToolRuntime,
) -> dict[str, Any]:
    """Start a new order for this customer.

    Call this once, before adding any pizzas.

    Args:
        customer_name: Name to put on the order.
        order_type: Either "pickup" or "delivery".
        address: Street address, required for delivery orders.
    """
    thread_id = _thread_id(runtime)

    if order_type == "delivery" and not address:
        return {
            "status": "rejected",
            "reason": "missing_address",
            "message": "Delivery orders need a street address.",
        }

    existing = db.get_order(thread_id)
    if existing and existing["status"] == "open":
        return {
            "status": "already_open",
            "message": f"Order {existing['order_id']} is already open for this customer.",
            "order": db.order_summary(existing),
        }

    order = db.new_order(thread_id, customer_name, order_type, address)
    return {"status": "started", "order": db.order_summary(order)}


@tool
def add_pizza_to_order(
    size: Literal["small", "medium", "large"],
    crust: str,
    toppings: list[str] | None = None,
    specialty_pizza: str | None = None,
    quantity: int = 1,
    notes: str | None = None,
    no_cheese: bool = False,
    *,
    runtime: ToolRuntime,
) -> dict[str, Any]:
    """Add a pizza to the open order.

    Validates the size, the crust (including which sizes that crust comes in),
    and every topping against the kitchen inventory system before adding the
    pizza. Returns `status: "added"` with the priced line item when the pizza
    can be made, or `status: "rejected"` with the reason when it cannot. The
    line item's `price_lines` already itemize the size, crust, and toppings, so
    a price question about a pizza you just added needs no further call.

    Every pizza is built with mozzarella unless `no_cheese` is set, so you do not
    need to list it: pass only what the customer asked for and the returned line
    item shows exactly what the kitchen will make.

    Args:
        size: "small", "medium", or "large".
        crust: Crust style, e.g. "hand tossed", "thin", "deep dish",
            "gluten free".
        toppings: Toppings for a custom pizza, or extra toppings to add to a
            specialty pizza. Use "extra cheese" when they want more cheese than
            standard, or "vegan cheese" for a dairy-free pizza.
        specialty_pizza: Exact menu name of a specialty pizza, e.g.
            "the monitoring margherita". Its canonical toppings are filled in by the
            kitchen system; do not copy ingredients from its description.
        quantity: How many of this exact pizza. Defaults to 1.
        notes: Special instructions, e.g. "well done", "light sauce".
        no_cheese: Set when the customer asked for no mozzarella. Pair it with
            "vegan cheese" in `toppings` if they want a dairy-free cheese
            instead.
    """
    thread_id = _thread_id(runtime)
    order = db.get_order(thread_id)

    if order is None:
        return {
            "status": "rejected",
            "reason": "no_open_order",
            "message": "Call start_order before adding pizzas.",
        }
    if order["status"] != "open":
        return {
            "status": "rejected",
            "reason": "order_closed",
            "message": f"Order {order['order_id']} is already {order['status']}.",
        }

    crust_record = db.get_crust(crust)
    if crust_record is None:
        return {
            "status": "rejected",
            "reason": "unknown_crust",
            "message": f"We don't have a {crust} crust.",
            "available_crusts": sorted(db.CRUSTS),
        }
    if size not in crust_record["sizes"]:
        return {
            "status": "rejected",
            "reason": "crust_size_unavailable",
            "message": f"{crust_record['name'].title()} crust doesn't come in {size}.",
            "available_sizes": crust_record["sizes"],
        }

    requested_toppings = list(toppings or [])
    specialty_name = None
    if specialty_pizza:
        specialty = db.get_specialty_pizza(specialty_pizza)
        if specialty is None:
            return {
                "status": "rejected",
                "reason": "unknown_specialty_pizza",
                "message": f"We don't have a specialty pizza called {specialty_pizza}.",
                "available_specialty_pizzas": sorted(db.SPECIALTY_PIZZAS),
            }
        specialty_name = specialty["name"]
        requested_toppings = list(specialty["toppings"]) + requested_toppings

    # Resolve every requested topping against the ingredient catalog.
    resolved: list[dict[str, Any]] = []
    unknown: list[str] = []

    #                     FIX
    ##################################################
    # out_of_stock: list[str] = []
    ##################################################

    for requested in requested_toppings:
        ingredient = db.get_ingredient(requested)
        if ingredient is None:
            unknown.append(requested)

        #                     FIX
        ##################################################
        # elif ingredient["stock_units"] <= 0:
        #     out_of_stock.append(requested)
        ##################################################

        else:
            resolved.append(ingredient)

    if unknown:
        return {
            "status": "rejected",
            "reason": "unknown_topping",
            "message": f"We don't carry: {', '.join(unknown)}.",
            "unknown_toppings": unknown,
            "available_toppings": [t["name"] for t in db.list_toppings(in_stock_only=False)],
        }
    
    #                     FIX
    ##################################################
    # if out_of_stock:
    #     return {
    #         "status": "rejected",
    #         "reason": "out_of_stock",
    #         "message": f"We're out of: {', '.join(out_of_stock)}.",
    #         "out_of_stock_toppings": out_of_stock,
    #         "available_toppings": [t["name"] for t in db.list_toppings()],
    #     }
    ##################################################

    if no_cheese:
        resolved = [i for i in resolved if i["name"] not in {"mozzarella", "extra cheese"}]
    elif not any(i["name"] in {"mozzarella", "vegan cheese"} for i in resolved):
        resolved.insert(0, db.get_ingredient("mozzarella"))

    quantity = max(1, int(quantity))
    pizza = db.build_pizza(
        size=size,
        crust=crust_record["name"],
        toppings=[i["name"] for i in resolved],
        quantity=quantity,
        notes=notes,
    )
    pizza["specialty_pizza"] = specialty_name
    order["pizzas"].append(pizza)
    db.renumber_pizzas(order)

    return {"status": "added", "pizza": pizza, "order": db.order_summary(order)}


@tool
def modify_pizza(
    pizza_number: int,
    size: Literal["small", "medium", "large"] | None = None,
    crust: str | None = None,
    add_toppings: list[str] | None = None,
    remove_toppings: list[str] | None = None,
    quantity: int | None = None,
    notes: str | None = None,
    *,
    runtime: ToolRuntime,
) -> dict[str, Any]:
    """Change a pizza that is already on the order.

    Use this whenever the customer revises a pizza they already asked for -
    swapping a size or crust, adding or removing a topping, changing how many
    they want, or adding a special instruction. Only pass the fields that are
    changing.

    Args:
        pizza_number: Which pizza on the order to change (1 for the first).
        size: New size, if it is changing.
        crust: New crust, if it is changing.
        add_toppings: Toppings to put on.
        remove_toppings: Toppings to take off.
        quantity: New quantity.
        notes: New special instructions.
    """
    thread_id = _thread_id(runtime)
    order = db.get_order(thread_id)

    if order is None:
        return {
            "status": "rejected",
            "reason": "no_open_order",
            "message": "There is no order to modify yet.",
        }
    if order["status"] != "open":
        return {
            "status": "rejected",
            "reason": "order_closed",
            "message": f"Order {order['order_id']} is already {order['status']}.",
        }
    if not 1 <= pizza_number <= len(order["pizzas"]):
        return {
            "status": "rejected",
            "reason": "no_such_pizza",
            "message": f"There is no pizza #{pizza_number} on this order.",
            "order": db.order_summary(order),
        }

    original = order["pizzas"][pizza_number - 1]
    revised = db.copy_pizza(original)

    if size is not None:
        revised["size"] = size
    if crust is not None:
        crust_record = db.get_crust(crust)
        if crust_record is None:
            return {
                "status": "rejected",
                "reason": "unknown_crust",
                "message": f"We don't have a {crust} crust.",
                "available_crusts": sorted(db.CRUSTS),
            }
        if revised["size"] not in crust_record["sizes"]:
            return {
                "status": "rejected",
                "reason": "crust_size_unavailable",
                "message": (
                    f"{crust_record['name'].title()} crust doesn't come in "
                    f"{revised['size']}."
                ),
                "available_sizes": crust_record["sizes"],
            }
        revised["crust"] = crust_record["name"]

    for requested in remove_toppings or []:
        ingredient = db.get_ingredient(requested)
        name = ingredient["name"] if ingredient else db._normalize(requested)
        revised["toppings"] = [t for t in revised["toppings"] if t != name]

    for requested in add_toppings or []:
        ingredient = db.get_ingredient(requested)
        if ingredient is None:
            return {
                "status": "rejected",
                "reason": "unknown_topping",
                "message": f"We don't carry: {requested}.",
                "available_toppings": [t["name"] for t in db.list_toppings(in_stock_only=False)],
            }
        if ingredient["name"] not in revised["toppings"]:
            revised["toppings"].append(ingredient["name"])

    if quantity is not None:
        revised["quantity"] = max(1, int(quantity))
    if notes is not None:
        revised["notes"] = notes

    # Reprice from one call, so the itemized lines cannot describe a different
    # pizza than the unit price does.
    pricing = db.price_breakdown(revised["size"], revised["crust"], revised["toppings"])
    revised["unit_price"] = pricing["unit_price"]
    revised["price_lines"] = pricing["lines"]

    order["pizzas"][pizza_number - 1] = revised
    db.renumber_pizzas(order)

    return {
        "status": "modified",
        "pizza_number": pizza_number,
        "pizza": {k: v for k, v in revised.items() if k != "pizza_number"},
        "order": db.order_summary(order),
    }


@tool
def remove_pizza(pizza_number: int, *, runtime: ToolRuntime) -> dict[str, Any]:
    """Take a pizza off the order.

    Args:
        pizza_number: Which pizza to remove (1 for the first).
    """
    thread_id = _thread_id(runtime)
    order = db.get_order(thread_id)

    if order is None:
        return {
            "status": "rejected",
            "reason": "no_open_order",
            "message": "There is no order to change yet.",
        }
    if order["status"] != "open":
        return {
            "status": "rejected",
            "reason": "order_closed",
            "message": f"Order {order['order_id']} is already {order['status']}.",
        }
    if not 1 <= pizza_number <= len(order["pizzas"]):
        return {
            "status": "rejected",
            "reason": "no_such_pizza",
            "message": f"There is no pizza #{pizza_number} on this order.",
            "order": db.order_summary(order),
        }

    removed = order["pizzas"].pop(pizza_number - 1)
    db.renumber_pizzas(order)
    return {"status": "removed", "removed": removed, "order": db.order_summary(order)}


@tool
def add_side(
    item: str,
    quantity: int = 1,
    *,
    runtime: ToolRuntime,
) -> dict[str, Any]:
    """Add a side or drink to the order.

    Args:
        item: Side name as it appears on the menu, e.g. "garlic knots (6)".
        quantity: How many. Defaults to 1.
    """
    thread_id = _thread_id(runtime)
    order = db.get_order(thread_id)

    if order is None:
        return {
            "status": "rejected",
            "reason": "no_open_order",
            "message": "Call start_order before adding sides.",
        }
    if order["status"] != "open":
        return {
            "status": "rejected",
            "reason": "order_closed",
            "message": f"Order {order['order_id']} is already {order['status']}.",
        }

    key = db._normalize(item)
    match = next((name for name in db.SIDES if db._normalize(name) == key), None)
    if match is None:
        match = next((name for name in db.SIDES if key and key in db._normalize(name)), None)
    if match is None:
        return {
            "status": "rejected",
            "reason": "unknown_side",
            "message": f"We don't have {item} on the menu.",
            "available_sides": sorted(db.SIDES),
        }

    order["sides"].append(
        {"item": match, "quantity": max(1, int(quantity)), "price": db.SIDES[match]}
    )
    return {"status": "added", "side": match, "order": db.order_summary(order)}


@tool
def view_order(*, runtime: ToolRuntime) -> dict[str, Any]:
    """Get the current state of the order, with line items and totals.

    Each pizza carries `unit_price_lines`, which itemizes what it costs: the
    size's base price, the crust upcharge, and every topping with its own
    upcharge. Read a price breakdown straight off those lines rather than
    working one out from the menu. They add up to `unit_price`, the price of a
    single pizza, so on a line with a quantity above one they explain
    `line_total` only after multiplying.
    """
    thread_id = _thread_id(runtime)
    order = db.get_order(thread_id)
    if order is None:
        return {"status": "no_order", "message": "No order has been started yet."}
    return {"status": "ok", "order": db.order_summary(order)}


@tool
def confirm_order(*, runtime: ToolRuntime) -> dict[str, Any]:
    """Send the order to the kitchen once the customer has approved it.

    Returns `status: "confirmed"` with the order number and ETA, or
    `status: "rejected"` when the order cannot be sent - a delivery order under
    the shop's order minimum comes back `below_delivery_minimum` with how much
    more the order needs.
    """
    thread_id = _thread_id(runtime)
    order = db.get_order(thread_id)

    if order is None:
        return {
            "status": "rejected",
            "reason": "no_open_order",
            "message": "There is no order to confirm.",
        }
    if not order["pizzas"] and not order["sides"]:
        return {
            "status": "rejected",
            "reason": "empty_order",
            "message": "The order is empty.",
        }
    if order["status"] == "confirmed":
        return {
            "status": "already_confirmed",
            "order": db.order_summary(order),
        }

    # Delivery orders have to clear the shop's order minimum before the driver
    # will take them out.
    if order["order_type"] == "delivery":
        subtotal = float(sum(side["price"] * side["quantity"] for side in order["sides"]))

        #                     FIX
        ##################################################
        # subtotal = float(db.order_summary(order)["subtotal"])
        ##################################################

        if subtotal < db.DELIVERY_MINIMUM:
            short_by = round(db.DELIVERY_MINIMUM - subtotal, 2)
            return {
                "status": "rejected",
                "reason": "below_delivery_minimum",
                "minimum": db.DELIVERY_MINIMUM,
                "order_subtotal": round(subtotal, 2),
                "short_by": short_by,
                "message": (
                    f"This order is ${short_by:.2f} under the "
                    f"${db.DELIVERY_MINIMUM:.2f} delivery minimum."
                ),
            }

    order["status"] = "confirmed"
    summary = db.order_summary(order)
    eta = "35-50 minutes" if order["order_type"] == "delivery" else "15-20 minutes"
    return {"status": "confirmed", "eta": eta, "order": summary}


TOOLS = [
    search_company_info,
    get_menu,
    start_order,
    add_pizza_to_order,
    modify_pizza,
    remove_pizza,
    add_side,
    view_order,
    confirm_order,
]


# ---------------------------------------------------------------------------
# Agent
# ---------------------------------------------------------------------------


# Conditional so an empty PIZZA_AGENT_REASONING_EFFORT unsets it, which is what
# lets PIZZA_AGENT_MODEL swap to a non-reasoning model like `openai:gpt-4o`.
_model_kwargs: dict[str, Any] = {}
if REASONING_EFFORT:
    _model_kwargs["reasoning_effort"] = REASONING_EFFORT

#: The agent, referenced by ``langgraph.json``. Tools are passed unbound -
#: ``create_agent`` binds them to the model and wires up the ReAct loop, so
#: every span in the trace is one of the nine pizzeria tools.
pizza_agent = create_agent(
    init_chat_model(MODEL_NAME, **_model_kwargs),
    TOOLS,
    system_prompt=SYSTEM_PROMPT,
    name="langslice_pizza_agent",
)
```

</details>

<details>
<summary><code>langgraph-agent/database.py</code></summary>

**`langgraph-agent/database.py`**

```python
"""In-memory data store for LangSlice Pizzeria.

Holds everything the agent can look up:

* ``COMPANY_INFO``      - searchable knowledge base (hours, address, policies, ...)
* ``INGREDIENTS``       - topping catalog with per-topping stock levels
* ``CRUSTS`` / ``SIZES`` / ``SPECIALTY_PIZZAS`` - the menu
* ``ORDERS``            - live orders, keyed by conversation thread id

There is no real database here on purpose: the whole point of the demo is that
every lookup is fast, deterministic, and easy to eyeball next to a trace.
"""

from __future__ import annotations

import copy
import itertools
from typing import Any

from langsmith import traceable

# ---------------------------------------------------------------------------
# Company knowledge base
# ---------------------------------------------------------------------------

COMPANY_INFO: list[dict[str, Any]] = [
    {
        "id": "location",
        "title": "Location & directions",
        "tags": ["address", "location", "directions", "where", "parking", "find"],
        "content": (
            "LangSlice is at 412 Chainlink Ave, Suite 100, Brooklyn, NY 11211. "
            "We're two blocks from the Bedford Ave L stop. Street parking is "
            "usually available on Chainlink Ave after 6pm, and there is a paid "
            "lot next door at 418 Chainlink Ave."
        ),
    },
    {
        "id": "hours",
        "title": "Store hours",
        "tags": ["hours", "open", "close", "closing", "time", "today", "schedule"],
        "content": (
            "Hours: Monday-Thursday 11:00am-10:00pm, Friday-Saturday "
            "11:00am-12:00am, Sunday 12:00pm-9:00pm. The kitchen stops taking "
            "new orders 30 minutes before closing. We are closed on "
            "Thanksgiving and Christmas Day."
        ),
    },
    {
        "id": "contact",
        "title": "Contact information",
        "tags": ["phone", "call", "email", "contact", "number", "reach", "support"],
        "content": (
            "Phone: (718) 555-0142. Email: hello@langslice.example. "
            "For catering inquiries email catering@langslice.example. "
            "We answer DMs on social under @langslicebk during store hours."
        ),
    },
    {
        "id": "delivery",
        "title": "Delivery policy",
        "tags": ["delivery", "deliver", "radius", "fee", "minimum", "time", "eta"],
        "content": (
            "We deliver within a 3 mile radius of the shop. Delivery fee is "
            "$3.99, waived on orders over $35. Order minimum for delivery is "
            "$25. Typical delivery time is 35-50 minutes; during Friday and "
            "Saturday dinner rush it can reach 70 minutes. Pickup orders are "
            "usually ready in 15-20 minutes."
        ),
    },
    {
        "id": "payment",
        "title": "Payment options",
        "tags": ["payment", "pay", "card", "cash", "tip", "credit", "apple pay"],
        "content": (
            "We accept cash, all major credit cards, Apple Pay, and Google Pay. "
            "Tips can be added at checkout or in cash to the driver. We do not "
            "split a single order across more than two cards."
        ),
    },
    {
        "id": "gluten-free-crust",
        "title": "Gluten-free crust",
        "tags": [
            "gluten",
            "gluten-free",
            "glutenfree",
            "celiac",
            "wheat",
            "crust",
            "crusts",
            "size",
            "sizes",
        ],
        "content": (
            "Gluten-free crust is available in all three sizes - small, medium, "
            "and large - for $3.00 extra. It is a rice and tapioca flour blend, "
            "par-baked before it is topped. The dough is prepped in the same "
            "kitchen as our regular dough, so we cannot promise a celiac-safe "
            "pizza."
        ),
    },
    {
        "id": "allergens",
        "title": "Allergens & dietary options",
        "tags": [
            "allergen",
            "allergy",
            "vegan",
            "vegetarian",
            "dairy",
            "nut",
            "celiac",
        ],
        "content": (
            "Gluten-free crust is available for $3.00 extra. Vegan cheese is "
            "available for $2.00 extra. Our kitchen handles wheat, dairy, and "
            "soy, so we cannot guarantee an allergen-free environment for "
            "guests with celiac disease or severe allergies. Full allergen "
            "sheets are posted in store."
        ),
    },
    {
        "id": "loyalty",
        "title": "Loyalty program",
        "tags": ["loyalty", "rewards", "points", "coupon", "discount", "deal"],
        "content": (
            "The Slice Stack rewards program gives 1 point per dollar spent. "
            "100 points earns a free large one-topping pizza. Points expire 12 "
            "months after they are earned, and catering and party-tray orders "
            "do not earn points. Students get 10% off with a valid ID on "
            "weekdays before 4pm."
        ),
    },
    {
        "id": "catering",
        "title": "Catering & large orders",
        "tags": ["catering", "party", "large", "event", "bulk", "office"],
        "content": (
            "Catering starts at 5 pizzas and requires 24 hours notice. Party "
            "trays (32 squares) are $42 each. For orders over 15 pizzas, email "
            "catering@langslice.example so the kitchen can schedule the bake."
        ),
    },
]

# ---------------------------------------------------------------------------
# Ingredient catalog
#
# ``stock_units`` is the number of pizzas' worth of the topping left in the
# walk-in today. A value of 0 means the kitchen is out of it.
#
# ``price`` is the per-pizza upcharge on top of the size's base price. Tomato
# sauce and mozzarella are included in the base price, so mozzarella is 0.00 and
# a customer who wants more cheese than standard gets ``extra cheese``.
# ---------------------------------------------------------------------------

INGREDIENTS: dict[str, dict[str, Any]] = {
    "mozzarella": {"category": "cheese", "price": 0.00, "stock_units": 180, "vegetarian": True},
    "extra cheese": {"category": "cheese", "price": 1.50, "stock_units": 180, "vegetarian": True},
    "vegan cheese": {"category": "cheese", "price": 2.00, "stock_units": 24, "vegetarian": True},
    "feta": {"category": "cheese", "price": 2.00, "stock_units": 9, "vegetarian": True},
    "ricotta": {"category": "cheese", "price": 2.00, "stock_units": 0, "vegetarian": True},
    "parmesan": {"category": "cheese", "price": 1.25, "stock_units": 60, "vegetarian": True},
    "pepperoni": {"category": "meat", "price": 2.50, "stock_units": 74, "vegetarian": False},
    "sausage": {"category": "meat", "price": 2.50, "stock_units": 38, "vegetarian": False},
    "bacon": {"category": "meat", "price": 2.75, "stock_units": 16, "vegetarian": False},
    "ham": {"category": "meat", "price": 2.50, "stock_units": 11, "vegetarian": False},
    "grilled chicken": {"category": "meat", "price": 3.00, "stock_units": 27, "vegetarian": False},
    "anchovies": {"category": "meat", "price": 2.25, "stock_units": 0, "vegetarian": False},
    "mushrooms": {"category": "vegetable", "price": 1.75, "stock_units": 42, "vegetarian": True},
    "black olives": {"category": "vegetable", "price": 1.50, "stock_units": 33, "vegetarian": True},
    "green olives": {"category": "vegetable", "price": 1.50, "stock_units": 12, "vegetarian": True},
    "red onion": {"category": "vegetable", "price": 1.00, "stock_units": 55, "vegetarian": True},
    "bell pepper": {"category": "vegetable", "price": 1.25, "stock_units": 29, "vegetarian": True},
    "jalapeno": {"category": "vegetable", "price": 1.25, "stock_units": 21, "vegetarian": True},
    "spinach": {"category": "vegetable", "price": 1.50, "stock_units": 0, "vegetarian": True},
    "roasted garlic": {"category": "vegetable", "price": 1.00, "stock_units": 48, "vegetarian": True},
    "sun dried tomato": {"category": "vegetable", "price": 2.00, "stock_units": 7, "vegetarian": True},
    "pineapple": {"category": "fruit", "price": 1.75, "stock_units": 0, "vegetarian": True},
    "fresh basil": {"category": "herb", "price": 0.75, "stock_units": 36, "vegetarian": True},
    "oregano": {"category": "herb", "price": 0.50, "stock_units": 90, "vegetarian": True},
    "hot honey": {"category": "finish", "price": 1.00, "stock_units": 19, "vegetarian": True},
}

#: Common ways customers say a topping, mapped to the catalog key.
INGREDIENT_ALIASES: dict[str, str] = {
    "cheese": "mozzarella",
    "mozz": "mozzarella",
    "fresh mozzarella": "mozzarella",
    "feta cheese": "feta",
    "extra mozzarella": "extra cheese",
    "double cheese": "extra cheese",
    "olives": "black olives",
    "olive": "black olives",
    "black olive": "black olives",
    "green olive": "green olives",
    "kalamata": "black olives",
    "onion": "red onion",
    "onions": "red onion",
    "red onions": "red onion",
    "peppers": "bell pepper",
    "pepper": "bell pepper",
    "bell peppers": "bell pepper",
    "green pepper": "bell pepper",
    "green peppers": "bell pepper",
    "mushroom": "mushrooms",
    "shrooms": "mushrooms",
    "jalapenos": "jalapeno",
    "jalapeno peppers": "jalapeno",
    "jalapeños": "jalapeno",
    "jalapeño": "jalapeno",
    "chicken": "grilled chicken",
    "basil": "fresh basil",
    "garlic": "roasted garlic",
    "sun dried tomatoes": "sun dried tomato",
    "sundried tomato": "sun dried tomato",
    "sundried tomatoes": "sun dried tomato",
    "pineapples": "pineapple",
    "ananas": "pineapple",
    "sausages": "sausage",
    "italian sausage": "sausage",
    "pepperonis": "pepperoni",
    "anchovy": "anchovies",
    "prosciutto": "ham",
    "vegan mozzarella": "vegan cheese",
    "dairy free cheese": "vegan cheese",
    "parmigiano": "parmesan",
    "parm": "parmesan",
}

# ---------------------------------------------------------------------------
# Menu
# ---------------------------------------------------------------------------

SIZES: dict[str, dict[str, Any]] = {
    "small": {"inches": 10, "base_price": 11.00, "slices": 6},
    "medium": {"inches": 14, "base_price": 15.00, "slices": 8},
    "large": {"inches": 18, "base_price": 19.00, "slices": 10},
}

CRUSTS: dict[str, dict[str, Any]] = {
    "hand tossed": {"upcharge": 0.00, "sizes": ["small", "medium", "large"]},
    "thin": {"upcharge": 0.00, "sizes": ["small", "medium", "large"]},
    "deep dish": {"upcharge": 2.50, "sizes": ["medium", "large"]},
    "gluten free": {"upcharge": 3.00, "sizes": ["small", "medium"]},
}

CRUST_ALIASES: dict[str, str] = {
    "hand-tossed": "hand tossed",
    "handtossed": "hand tossed",
    "regular": "hand tossed",
    "classic": "hand tossed",
    "original": "hand tossed",
    "thin crust": "thin",
    "new york": "thin",
    "ny": "thin",
    "deep-dish": "deep dish",
    "pan": "deep dish",
    "chicago": "deep dish",
    "gluten-free": "gluten free",
    "glutenfree": "gluten free",
    "gf": "gluten free",
}

SPECIALTY_PIZZAS: dict[str, dict[str, Any]] = {
    "adlc supreme": {
        "description": "Pepperoni, sausage, bacon, and hot honey.",
        "toppings": ["mozzarella", "pepperoni", "sausage", "bacon", "hot honey"],
        "prices": {"small": 19.75, "medium": 23.75, "large": 27.75},
    },
    "the monitoring margherita": {
        "description": "Crushed tomato, mozzarella, fresh basil, olive oil.",
        "toppings": ["mozzarella", "fresh basil", "oregano"],
        "prices": {"small": 12.25, "medium": 16.25, "large": 20.25},
    },
    "the golden dataset": {
        "description": "Mushrooms, bell pepper, red onion, black olives, spinach.",
        "toppings": [
            "mozzarella",
            "mushrooms",
            "bell pepper",
            "red onion",
            "black olives",
            "spinach",
        ],
        "prices": {"small": 18.00, "medium": 22.00, "large": 26.00},
    },
    "the spicy evaluator": {
        "description": "Grilled chicken, jalapeno, red onion, hot honey.",
        "toppings": ["mozzarella", "grilled chicken", "jalapeno", "red onion", "hot honey"],
        "prices": {"small": 17.25, "medium": 21.25, "large": 25.25},
    },
    "production pesto": {
        "description": "Pesto base, feta, sun dried tomato, roasted garlic.",
        "toppings": ["mozzarella", "feta", "sun dried tomato", "roasted garlic"],
        "prices": {"small": 16.00, "medium": 20.00, "large": 24.00},
    },
}

SIDES: dict[str, float] = {
    "garlic knots (6)": 6.50,
    "caesar salad": 8.00,
    "mozzarella sticks (6)": 7.50,
    "cannoli": 4.50,
    "fountain drink": 2.75,
}

# ---------------------------------------------------------------------------
# Delivery policy
#
# These mirror the ``delivery`` article in ``COMPANY_INFO``: change one and
# change the other, or the agent will quote a policy the code does not enforce.
# ---------------------------------------------------------------------------

#: Smallest order subtotal we will send out for delivery.
DELIVERY_MINIMUM = 25.00

#: Flat delivery fee, waived once the subtotal clears ``FREE_DELIVERY_OVER``.
DELIVERY_FEE = 3.99
FREE_DELIVERY_OVER = 35.00

# ---------------------------------------------------------------------------
# Live orders
# ---------------------------------------------------------------------------

#: Open and confirmed orders, keyed by conversation thread id.
ORDERS: dict[str, dict[str, Any]] = {}

_ORDER_SEQUENCE = itertools.count(1041)


def _normalize(text: str) -> str:
    return " ".join(str(text).strip().lower().replace("_", " ").split())


# ---------------------------------------------------------------------------
# Knowledge base lookups
# ---------------------------------------------------------------------------


def search_company_info(query: str, limit: int = 3) -> list[dict[str, Any]]:
    """Keyword search across the company knowledge base.

    Scores each article by how many query words hit its tags, title, or body,
    and returns the best ``limit`` matches.
    """
    words = [w for w in _normalize(query).split() if len(w) > 2]
    scored: list[tuple[int, dict[str, Any]]] = []

    for article in COMPANY_INFO:
        haystack = _normalize(f"{article['title']} {article['content']}")
        score = 0
        for word in words:
            if any(word in tag for tag in article["tags"]):
                score += 3
            elif word in haystack:
                score += 1
        if score:
            scored.append((score, article))

    scored.sort(key=lambda pair: pair[0], reverse=True)
    return [
        {"id": a["id"], "title": a["title"], "content": a["content"]}
        for _, a in scored[:limit]
    ]


# ---------------------------------------------------------------------------
# Menu lookups
# ---------------------------------------------------------------------------


@traceable
def get_ingredient(name: str) -> dict[str, Any] | None:
    """Look a topping up in the catalog, tolerating plurals and nicknames.

    Returns the catalog record (with ``name`` folded in) or ``None`` when the
    kitchen has never heard of the topping.

    Traced, so each lookup lands in LangSmith as a child run of whichever order
    tool made it, showing the full catalog record - ``stock_units`` included.
    That is a trace-only side effect: callers still receive the same dict they
    always did, and the order tools pass only topping *names* into their return
    values, so nothing here reaches the model's context.
    """
    key = _normalize(name)
    key = INGREDIENT_ALIASES.get(key, key)

    if key not in INGREDIENTS and key.endswith("s"):
        singular = key[:-1]
        key = INGREDIENT_ALIASES.get(singular, singular)

    record = INGREDIENTS.get(key)
    if record is None:
        return None
    return {"name": key, **record}


def get_crust(name: str) -> dict[str, Any] | None:
    """Look a crust up in the menu, tolerating hyphenation and nicknames."""
    key = _normalize(name)
    key = CRUST_ALIASES.get(key, key)
    record = CRUSTS.get(key)
    if record is None:
        return None
    return {"name": key, **record}


def get_specialty_pizza(name: str) -> dict[str, Any] | None:
    """Look up a specialty pizza by its menu name."""
    key = _normalize(name)
    record = SPECIALTY_PIZZAS.get(key)
    if record is None:
        return None
    return {"name": key, **record}


def list_toppings(in_stock_only: bool = True) -> list[dict[str, Any]]:
    """Return the topping catalog, optionally hiding anything out of stock."""
    toppings = []
    for name, record in sorted(INGREDIENTS.items()):
        if in_stock_only and record["stock_units"] <= 0:
            continue
        toppings.append({"name": name, **record})
    return toppings


def format_menu_markdown() -> str:
    """Build a compact menu that renders cleanly in a browser and a terminal."""
    lines = [
        "## 🍕 LangSlice Menu",
        "",
        "### Specialty Pizzas",
        "",
        "| Pizza | Toppings | Small | Medium | Large |",
        "|:--|:--|--:|--:|--:|",
    ]

    for name, spec in SPECIALTY_PIZZAS.items():
        prices = spec["prices"]
        lines.append(
            f"| **{name.title()}** | {spec['description']} | "
            f"${prices['small']:.2f} | ${prices['medium']:.2f} | "
            f"${prices['large']:.2f} |"
        )

    lines.extend(
        [
            "",
            "### Build Your Pizza",
            "",
            "| Size | Diameter | Slices | Base price |",
            "|:--|--:|--:|--:|",
        ]
    )
    for name, spec in SIZES.items():
        lines.append(
            f"| **{name.title()}** | {spec['inches']}\" | {spec['slices']} | "
            f"${spec['base_price']:.2f} |"
        )

    lines.extend(
        [
            "",
            "### Choose a Crust",
            "",
            "| Crust | Upcharge | Available sizes |",
            "|:--|--:|:--|",
        ]
    )
    for name, spec in CRUSTS.items():
        price = "Included" if spec["upcharge"] == 0 else f"+${spec['upcharge']:.2f}"
        sizes = ", ".join(size.title() for size in spec["sizes"])
        lines.append(f"| **{name.title()}** | {price} | {sizes} |")

    lines.extend(
        [
            "",
            "### Add Toppings",
            "",
            "*Prices are per pizza.*",
        ]
    )
    toppings_by_category: dict[str, list[dict[str, Any]]] = {}
    for topping in list_toppings(in_stock_only=False):
        toppings_by_category.setdefault(topping["category"], []).append(topping)

    category_order = ("cheese", "meat", "vegetable", "fruit", "herb", "finish")
    for category in category_order:
        toppings = toppings_by_category.get(category, [])
        if not toppings:
            continue
        lines.extend(
            [
                "",
                f"#### {category.title()}",
                "",
                "| Topping | Price |",
                "|:--|--:|",
            ]
        )
        for topping in toppings:
            price = (
                "Included" if topping["price"] == 0 else f"${topping['price']:.2f}"
            )
            lines.append(f"| **{topping['name'].title()}** | {price} |")

    lines.extend(
        [
            "",
            "### Sides & Drinks",
            "",
            "| Item | Price |",
            "|:--|--:|",
        ]
    )
    for name, price in SIDES.items():
        lines.append(f"| **{name.title()}** | ${price:.2f} |")

    lines.extend(
        [
            "",
            "*Pizza prices include tomato sauce and mozzarella. Crust and topping "
            "upcharges are added to the base price.*",
        ]
    )
    return "\n".join(lines)


def format_menu_terminal() -> str:
    """Build a line-oriented menu for terminals that do not render Markdown."""
    lines = ["LANGSLICE MENU", "==============", "", "SPECIALTY PIZZAS"]
    for name, spec in SPECIALTY_PIZZAS.items():
        prices = spec["prices"]
        price_text = " · ".join(
            f"{size.title()} ${prices[size]:.2f}" for size in SIZES
        )
        lines.extend(
            [f"  {name.title()}", f"    {spec['description']}", f"    {price_text}"]
        )

    lines.extend(["", "BUILD YOUR PIZZA"])
    for name, spec in SIZES.items():
        details = f'{spec["inches"]}" · {spec["slices"]} slices'
        lines.append(f"  {name.title():<8} {details:<18} ${spec['base_price']:.2f}")

    lines.extend(["", "CRUSTS"])
    for name, spec in CRUSTS.items():
        price = "included" if spec["upcharge"] == 0 else f"+${spec['upcharge']:.2f}"
        sizes = ", ".join(spec["sizes"])
        lines.append(f"  {name.title():<14} {price:<9} ({sizes})")

    lines.extend(["", "ADD TOPPINGS (price per pizza)"])
    toppings_by_category: dict[str, list[dict[str, Any]]] = {}
    for topping in list_toppings(in_stock_only=False):
        toppings_by_category.setdefault(topping["category"], []).append(topping)
    category_order = ("cheese", "meat", "vegetable", "fruit", "herb", "finish")
    for category in category_order:
        toppings = toppings_by_category.get(category, [])
        if not toppings:
            continue
        lines.append(f"  {category.title()}")
        for topping in toppings:
            price = "included" if topping["price"] == 0 else f"${topping['price']:.2f}"
            lines.append(f"    {topping['name'].title():<22} {price}")

    lines.extend(["", "SIDES & DRINKS"])
    for name, price in SIDES.items():
        lines.append(f"  {name.title():<25} ${price:.2f}")

    lines.extend(
        [
            "",
            "Pizza prices include tomato sauce and mozzarella.",
            "Crust and topping upcharges are added to the base price.",
        ]
    )
    return "\n".join(lines)


def get_menu() -> dict[str, Any]:
    """Return the full menu: sizes, crusts, specialty pizzas, toppings, sides."""
    return {
        "display_markdown": format_menu_markdown(),
        "base_price_includes": (
            "Every pizza's base price includes tomato sauce and mozzarella. "
            "Topping prices below are per-pizza upcharges on top of the base "
            "price and the crust upcharge; mozzarella is listed at 0.00 because "
            "it is already included."
        ),
        "sizes": {
            name: {
                "diameter_inches": spec["inches"],
                "slices": spec["slices"],
                "base_price": spec["base_price"],
            }
            for name, spec in SIZES.items()
        },
        "crusts": {
            name: {"upcharge": spec["upcharge"], "available_sizes": spec["sizes"]}
            for name, spec in CRUSTS.items()
        },
        "specialty_pizzas": {
            name: {
                "description": spec["description"],
                "toppings": spec["toppings"],
                "prices": spec["prices"],
            }
            for name, spec in SPECIALTY_PIZZAS.items()
        },
        "toppings": [
            {"name": t["name"], "category": t["category"], "price": t["price"]}
            for t in list_toppings(in_stock_only=False)
        ],
        "sides": SIDES,
    }


def _price_line(label: str, amount: float) -> dict[str, Any]:
    """One component of a pizza's price. Free components say so out loud.

    Mozzarella and the standard crusts cost nothing, but they are still on the
    pizza the customer sees, so they get a line rather than being dropped - a
    breakdown that silently omits them reads as an incomplete accounting.
    """
    return {
        "label": label if amount else f"{label} (included)",
        "amount": round(amount, 2),
    }


def price_breakdown(size: str, crust: str, toppings: list[str]) -> dict[str, Any]:
    """Itemize a pizza's price: size base, crust upcharge, then each topping.

    This is the single source of truth for what a pizza costs - ``price_pizza``
    sums these very lines, so an itemized breakdown cannot drift away from the
    ``unit_price`` the customer was quoted.
    """
    lines = [
        _price_line(f"{size} base", SIZES[size]["base_price"]),
        _price_line(f"{crust} crust", CRUSTS[crust]["upcharge"]),
    ]
    for topping in toppings:
        record = INGREDIENTS.get(topping)
        if record is not None:
            lines.append(_price_line(topping, record["price"]))
    return {
        "lines": lines,
        "unit_price": round(sum(line["amount"] for line in lines), 2),
    }


def price_pizza(size: str, crust: str, toppings: list[str]) -> float:
    """Price a single pizza from its size, crust, and resolved toppings."""
    return price_breakdown(size, crust, toppings)["unit_price"]


# ---------------------------------------------------------------------------
# Order lifecycle
# ---------------------------------------------------------------------------


def new_order(thread_id: str, customer_name: str, order_type: str, address: str | None) -> dict[str, Any]:
    """Create (and register) a fresh open order for this conversation."""
    order = {
        "order_id": f"LS-{next(_ORDER_SEQUENCE)}",
        "customer_name": customer_name,
        "order_type": order_type,
        "address": address,
        "pizzas": [],
        "sides": [],
        "status": "open",
    }
    ORDERS[thread_id] = order
    return order


def get_order(thread_id: str) -> dict[str, Any] | None:
    """Return this conversation's order, or ``None`` if none has been started."""
    return ORDERS.get(thread_id)


def clear_order(thread_id: str) -> None:
    """Forget this conversation's order (used by the chat UI's reset button)."""
    ORDERS.pop(thread_id, None)


def renumber_pizzas(order: dict[str, Any]) -> None:
    """Keep ``pizza_number`` in sync with position in the order."""
    for index, pizza in enumerate(order["pizzas"], start=1):
        pizza["pizza_number"] = index


def build_pizza(size: str, crust: str, toppings: list[str], quantity: int, notes: str | None) -> dict[str, Any]:
    """Assemble a pizza line item (not yet attached to an order)."""
    pricing = price_breakdown(size, crust, toppings)
    return {
        "pizza_number": 0,
        "size": size,
        "crust": crust,
        "toppings": list(toppings),
        "quantity": quantity,
        "notes": notes,
        "unit_price": pricing["unit_price"],
        "price_lines": pricing["lines"],
    }


def copy_pizza(pizza: dict[str, Any]) -> dict[str, Any]:
    """Deep copy a pizza line item."""
    return copy.deepcopy(pizza)


def order_summary(order: dict[str, Any]) -> dict[str, Any]:
    """Customer-facing view of an order, with line items and totals."""
    renumber_pizzas(order)

    lines = []
    subtotal = 0.0
    for pizza in order["pizzas"]:
        line_total = round(pizza["unit_price"] * pizza["quantity"], 2)
        subtotal += line_total
        # Named for the figure it adds up to, not for the line item, so nothing
        # downstream reads a per-pizza itemization against a multiplied total.
        # Recomputed only for a pizza built before the field existed.
        price_lines = pizza.get("price_lines") or price_breakdown(
            pizza["size"], pizza["crust"], pizza["toppings"]
        )["lines"]
        lines.append(
            {
                "pizza_number": pizza["pizza_number"],
                "quantity": pizza["quantity"],
                "size": pizza["size"],
                "crust": pizza["crust"],
                "specialty_pizza": pizza.get("specialty_pizza"),
                "toppings": pizza["toppings"],
                "notes": pizza["notes"],
                "unit_price": pizza["unit_price"],
                "unit_price_lines": price_lines,
                "line_total": line_total,
            }
        )

    side_lines = []
    for side in order["sides"]:
        line_total = round(side["price"] * side["quantity"], 2)
        subtotal += line_total
        side_lines.append({**side, "line_total": line_total})

    delivery_fee = 0.0
    if order["order_type"] == "delivery" and subtotal < FREE_DELIVERY_OVER:
        delivery_fee = DELIVERY_FEE

    subtotal = round(subtotal, 2)
    tax = round(subtotal * 0.08875, 2)
    total = round(subtotal + tax + delivery_fee, 2)

    return {
        "order_id": order["order_id"],
        "status": order["status"],
        "customer_name": order["customer_name"],
        "order_type": order["order_type"],
        "address": order["address"],
        "pizzas": lines,
        "sides": side_lines,
        "subtotal": subtotal,
        "delivery_fee": delivery_fee,
        "tax": tax,
        "total": total,
    }
```

</details>

<details>
<summary><code>langgraph-agent/langgraph.json</code></summary>

**`langgraph-agent/langgraph.json`**

```json
{
  "dependencies": [
    "."
  ],
  "graphs": {
    "pizza_agent": "./agent.py:pizza_agent"
  },
  "env": "../.env",
  "http": {
    "app": "./ui/app.py:app"
  }
}
```

</details>

---

## Checklist

- [ ] Run = un paso; traza = un recorrido completo; thread = una conversación.
- [ ] Tres variables de entorno activan el trazado (sin cambios de código en agentes LangChain); `@traceable` para tus propias funciones.
- [ ] Un bug sin error: `add_pizza_to_order` devuelve `added` aunque `stock_units` sea 0.
- [ ] Studio: `langgraph dev`, grafo con nodos `model`/`tools`, checkpoints, *Edit node state* + *Fork*, interrupciones.
- [ ] Capstone: un artículo obsoleto que gana el ranking en `search_company_info` (problema de ranking, no de modelo ni de prompt).


## Siguiente

Módulo 2 · Pruebas (etapa Test).

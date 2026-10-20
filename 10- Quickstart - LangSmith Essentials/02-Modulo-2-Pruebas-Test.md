# Módulo 2 · Pruebas con datasets y experimentos (etapa Test)

> **Curso:** Quickstart: LangSmith Essentials (LangChain Academy)
> **Fuentes:** lecciones oficiales del curso (páginas alojadas en `langchain-ai.github.io/lca-lessons/langsmith-essentials/`, incrustadas en la plataforma) y repositorio `langchain-ai/lca-langsmith-essentials`. Página del curso: https://academy.langchain.com/courses/take/quickstart-langsmith-essentials
> **Nota de fidelidad:** este curso se imparte con **lecciones en texto** (cada una con un vídeo de Descript al lado). **No hay archivo de transcripciones** ni transcripción accesible de los vídeos; por eso aquí se traduce la **versión en texto** de cada lección, que es lo que el curso publica. Los bloques de código, comandos y prompts van **sin modificar**; los comentarios del código y las salidas de ejemplo se dejan en inglés. Las capturas de pantalla no se incluyen (se indica con una nota en cursiva).

## Introducción

Cómo pasar de «parece que funciona» a «sabemos que funciona»: evaluación offline, datasets construidos desde trazas, evaluadores (código, LLM como juez, por pares), experimentos A/B y comparación. Incluye el capstone de pruebas previas a producción.

**Ideas clave**
- Cuatro pasos: decidir qué medir, construir dataset, construir evaluador, ejecutar experimento.
- Dataset desde trazas con un *tree filter*; filtra por pedidos, no solo por fallos.
- Una salida de referencia es un objetivo de comparación, no un veredicto.
- Evaluadores: código, LLM como juez, por pares; tres pecados capitales de los jueces (amplio, escala mala, sin alinear con humanos).
- Experimento = dataset + evaluadores + target; deja fijo todo salvo una cosa; compara con una línea base.

---

## Datasets y evaluación offline

> En la página original hay un vídeo y una versión en texto; aquí se traduce la versión en texto.

### Un pedido arreglado no es un bug arreglado

En las dos últimas lecciones diagnosticamos un bug. Vimos cómo `add_pizza_to_order` leía `stock_units: 0` y añadía piña igualmente; luego bifurcamos el thread en Studio y vimos que el modelo se recuperaba en cuanto la herramienta decía que no.

Todo eso lo demostramos con exactamente un pedido.

Los clientes piden pizzas de muchas maneras distintas. Pueden decir «¿me pones una hawaiana?» o «pepperoni grande, extra de piña». Cada formulación sigue su propio camino por el agente, así que una corrección hay que probarla con más de una entrada.

Esta es la etapa **Test** del ADLC, y responde dos preguntas:

1. **¿Con qué frecuencia ocurre este bug?**
2. **¿Mi cambio lo arregló de verdad?**

### Evaluación offline y online

La **evaluación offline** se ejecuta sobre entradas que elegiste de antemano. Como controlas las entradas, el mismo conjunto puede ejecutarse mañana y dentro de un mes. Esa repetibilidad es lo que la hace útil para comparar, ya sea un antes y un después de una corrección, dos modelos o cualquier otro test A/B.

La **evaluación online** es la otra mitad: puntúa tráfico real a medida que llega después de lanzar. La veremos en el Módulo 4.

### Cuatro pasos

La evaluación en LangSmith son cuatro pasos:

1. **Decidir qué medir**
2. **Construir un dataset**
3. **Construir un evaluador**
4. **Ejecutar un experimento**

Esta lección cubre los tres primeros. Los experimentos se cubren en la siguiente.

### Paso 1: decidir qué medir

Ya sabemos qué queremos medir:

> **Ningún ingrediente agotado llega nunca a un pedido.**

Nada sobre el tono, nada sobre si el agente se disculpó, nada sobre cómo ofreció una sustitución. Studio ya nos mostró que el modelo gestiona bien un rechazo por sí solo, así que el riesgo no está en la redacción. Está en qué pedidos se aceptan.

### Paso 2: construir un dataset

Un **dataset** es una colección de **ejemplos**, y cada ejemplo tiene tres partes:

| Parte | Obligatoria | Qué contiene |
| --- | --- | --- |
| **Inputs** (entradas) | Sí | Lo que envías al agente, con la forma que espera |
| **Reference outputs** (salidas de referencia) | No | Un objetivo de comparación para tu evaluador, que decide con qué rigor leerlo |
| **Metadata** (metadatos) | No | Lo que quieras para filtrar o agrupar después, como el modo de fallo o la traza de origen |

Hay tres maneras de poblar un dataset. Escribir los ejemplos **a mano**, **importar un CSV** cuando ya viven en una hoja de cálculo, o **promover trazas anteriores** convirtiendo ejecuciones que ya ocurrieron en casos de prueba. Usaremos trazas, porque el fallo del que nos protegemos ya está en el proyecto desde el Módulo 1.

#### Convertir nuestras trazas en un dataset

No todas las trazas del proyecto son pedidos. Algunas son preguntas sobre la carta, y otras son turnos de apertura en los que el cliente aún no ha dicho qué quiere. No hay pedido dentro de ellas, así que no hay nada que mirar para un evaluador de stock.

Abre tu proyecto de LangSmith en la pestaña **Traces** y filtra con **Advanced → Tree filter → Name is `add_pizza_to_order`**. Un filtro de árbol coincide con una traza por lo que hay *dentro* de ella y no por el run de nivel superior, así que esto conserva las trazas en las que se añadió una pizza a un pedido. Selecciona todo, pulsa **Add to Dataset** y crea un dataset nuevo llamado `langslice-dataset`, el nombre que ya está en tu `.env` como `DATASET_NAME`.

Cada traza se convierte en un ejemplo. La entrada del agente en ese turno pasa como inputs del ejemplo, historial de conversación incluido, así que reproducir el ejemplo deja al agente en el mismo estado en que estaba cuando ocurrió el bug.

**Dos cosas que debes saber sobre los datasets:**

* **Filtra por pedidos, no por fallos.** Entra todo pedido que atrapó el filtro, no solo los que añadieron piña. Un dataset hecho solo de fallos no puede decirte si una corrección rompió algo que ya funcionaba.
* **Los datasets no están congelados.** Se pueden añadir ejemplos después, editarlos a mano o borrarlos, y LangSmith versiona el dataset a medida que cambia, de modo que cada experimento registra contra qué versión se ejecutó.

#### Salidas de referencia

Una salida de referencia es un **objetivo de comparación**, no un veredicto. Es opcional, y su significado lo fija lo que la lea después.

LangSmith rellenó las nuestras automáticamente. Al añadir una traza a un dataset se copia la salida que el agente realmente produjo en ese turno, y nuestro agente pone piña en el pedido, así que lo que hay en ese campo es el resultado con el bug. El evaluador que vamos a escribir comprueba una fuente de verdad distinta, así que lo dejaremos como está.

### Paso 3: construir un evaluador

Un **evaluador** es lo que da una puntuación a tus ejemplos.

#### Tres tipos de evaluadores

LangSmith ofrece tres tipos, y el adecuado depende de lo ambigua que sea la pregunta.

| Evaluador | Úsalo cuando | Ejemplo |
| --- | --- | --- |
| **Basado en código** | Hay un hecho comprobable | ¿Llegó un ingrediente agotado al pedido? |
| **LLM como juez** | Es una decisión de criterio con una rúbrica | ¿Fue la respuesta educada y acorde con la marca? |
| **Por pares (pairwise)** | «Mejor» solo existe en comparación | ¿Cuál de estas dos respuestas preferiría un cliente? |

A medida que la pregunta es más ambigua, bajas por la lista. Las comprobaciones basadas en código son deterministas, instantáneas y gratuitas. Un juez LLM cuesta una llamada al modelo por ejemplo, así que encaja cuando puntuar requiere razonamiento y no una consulta.

#### Los pecados capitales de los jueces LLM

Cuando sí necesitas un juez, tres errores explican la mayoría de los malos.

**Hacer el evaluador demasiado amplio.** «¿Es buena esta respuesta?» produce puntuaciones poco fiables. Una pregunta estrecha por evaluador, para que una puntuación baja apunte a algo concreto.

**Usar la escala de puntuación equivocada.** Una escala de 1 a 10 suena precisa, pero a menudo no se comporta como esperarías. Si le haces la misma pregunta dos veces a un juez, no siempre coincidirá consigo mismo en la diferencia entre un 5 y un 6. Aprobado/suspendido binario, o un pequeño conjunto de categorías etiquetadas, es mucho más reproducible.

**No alinear nunca el evaluador con la revisión humana.** Un juez que discrepa de tu equipo es peor que ningún juez, porque se equivoca con seguridad y a escala. Puntúa un lote a mano, compara esas etiquetas con el juez y ajusta la rúbrica hasta que coincidan. El Módulo 4 retoma esto con las colas de anotación.

#### Escribir el evaluador de stock

Nuestra pregunta tiene una respuesta que podemos comprobar en código, así que escribimos un evaluador basado en código. Vive en `stock_evaluator.py`.

Un evaluador es una función que recibe una ejecución del agente y devuelve una puntuación:

```
def ingredient_stock_evaluator(run, example=None):
    ...
```

`run` contiene todo lo que hizo el agente en un ejemplo, salidas incluidas. `example` es el ejemplo del dataset que se le dio, con su salida de referencia y todo. El nuestro acepta `example` y nunca lo toca, porque nuestras salidas de referencia registran la conversación con el bug. La verdad que necesitamos vive en el catálogo de ingredientes dentro de `database.py`:

```
"""Code evaluator for out-of-stock ingredients in pizza orders."""

import json

import database as db

def ingredient_stock_evaluator(run, example=None):
    outputs = run.outputs if hasattr(run, "outputs") else run.get("outputs", {})
    outputs = outputs or {}

    for message in reversed(outputs.get("messages", [])):
        if isinstance(message, dict):
            role = message.get("role") or message.get("type")
            content = message.get("content")
        else:
            role = message.type
            content = message.content

        if role != "tool":
            continue

        result = json.loads(content)
        order = result.get("order")
        if not order:
            continue

        out_of_stock = {
            topping
            for pizza in order["pizzas"]
            for topping in pizza["toppings"]
            if db.get_ingredient(topping)["stock_units"] <= 0
        }

        return {
            "score": 0 if out_of_stock else 1,
            "comment": (
                f"Out-of-stock ingredients added: {', '.join(sorted(out_of_stock))}"
                if out_of_stock
                else "All ordered ingredients are in stock."
            ),
        }

    return {"score": 1, "comment": "No order found."}
```

Recorre los mensajes hacia atrás buscando el último mensaje de herramienta que lleve un pedido, que es el estado del pedido al terminar el turno. Cada ingrediente pasa por `db.get_ingredient`, y todo lo que esté en `stock_units: 0` o menos acaba en `out_of_stock`. El evaluador devuelve un `1` si todo estaba en stock, o un `0` más un comentario que nombra lo que no debió pasar. Si no aparece ningún pedido, no hay nada en lo que fallar, así que puntúa 1 y dice por qué.

Esa es la medida con la que empezamos, escrita en Python.

### Lo que tenemos y lo que falta

Tenemos un dataset de entradas reales sacadas de trazas reales, y un evaluador que puede puntuar cualquier pedido terminado contra el catálogo de ingredientes.

Lo que no tenemos es una puntuación, porque no se ha ejecutado nada. El dataset está en LangSmith, el evaluador está en un archivo Python, y nada los conecta. Esa conexión se llama **experimento**.

### Resumen

* Trabaja en orden: **decidir qué medir, construir un dataset, construir un evaluador, ejecutar un experimento.**
* La **evaluación offline** se ejecuta sobre entradas que elegiste, así que es repetible y da un antes y un después justos. La **evaluación online** puntúa tráfico real cuando monitorizas producción.
* Nuestra medida es una frase: **ningún ingrediente agotado llega nunca a un pedido.**
* Un **ejemplo** son inputs, más salidas de referencia opcionales y metadatos opcionales. Construye un dataset a mano, desde un CSV o **desde trazas anteriores**. Usamos un **tree filter** para tomar toda traza que contenga un run `add_pizza_to_order`, fallos y aciertos por igual.
* **Una salida de referencia es un objetivo de comparación, no un veredicto.** La nuestra vino de las ejecuciones con bug, así que el evaluador la ignora y comprueba el catálogo de ingredientes.
* Tres tipos de evaluador, de la pregunta menos a la más ambigua: **basado en código, LLM como juez, por pares.** Usa el más simple que permita la pregunta.
* Pecados capitales de los jueces LLM: **demasiado amplios, puntuación sobreprecisa y nunca alineados con la revisión humana.**

### Referencias

* [Conceptos de evaluación](https://docs.langchain.com/langsmith/evaluation-concepts)
* [Gestionar datasets](https://docs.langchain.com/langsmith/manage-datasets)
* [Añadir runs a un dataset desde la aplicación](https://docs.langchain.com/langsmith/manage-datasets-in-application)
* [Definir un evaluador de código](https://docs.langchain.com/langsmith/code-evaluator-sdk)
* [Evaluadores LLM como juez](https://docs.langchain.com/langsmith/llm-as-judge)

### Siguiente

A continuación ejecutamos nuestro primer **experimento**, leemos los fallos con sus comentarios adjuntos, arreglamos la rama que falta en `add_pizza_to_order` y ejecutamos un segundo experimento para comparar ambos lado a lado.

---

## Experimentos

> En la página original hay un vídeo y una versión en texto; aquí se traduce la versión en texto.

### Conectar datasets y evaluadores

Terminamos la lección anterior con un dataset en LangSmith y un evaluador en `stock_evaluator.py`. Ninguno ha producido aún una puntuación, porque nada los ha conectado.

Un **experimento** es esa conexión. En un experimento, el agente se ejecuta sobre cada ejemplo de un dataset, los evaluadores adjuntan puntuaciones a los resultados, y LangSmith registra todo como una fila que puedes abrir, filtrar y comparar con ejecuciones posteriores.

### Para qué sirven los experimentos

Nuestro caso es un antes y un después de la corrección de un bug, pero no es el único.

| Pregunta | Qué dejas fijo entre experimentos | Qué cambias entre experimentos |
| --- | --- | --- |
| ¿Funcionó mi corrección? | Dataset, evaluadores | El código del agente |
| ¿Con qué modelo deberíamos lanzar? | Dataset, evaluadores, código | El modelo |
| ¿Ayuda esta reescritura del prompt? | Dataset, evaluadores, código | El prompt de sistema |
| ¿El cambio de esta semana rompió la corrección del mes pasado? (test de regresión) | Todo | Nada, se vuelve a ejecutar tal cual |

La forma es siempre la misma. **Deja fijos el dataset y los evaluadores, cambia una cosa y compara.**

### Tres formas de ejecutar uno

Abre tu dataset y pulsa **+ Experiment**, y LangSmith ofrece tres maneras de ejecutarlo:

| Opción | Qué es | Ideal para |
| --- | --- | --- |
| **Run in Playground** | Sin código. Enlaza un prompt al dataset y ejecútalo en la interfaz | Iterar rápido sobre la redacción del prompt |
| **Run in LangSmith Studio** | Sin código. Apunta un grafo de una app local o desplegada al dataset | Iterar sobre el comportamiento desde dentro de Studio |
| **Run in SDK** | Un script de Python o TypeScript que llama a `evaluate` | Agentes reales de extremo a extremo, y todo lo que quieras ejecutar en CI |

Usamos el **SDK**. Nuestro fallo vive dentro de una herramienta y no en un prompt, así que alcanzarlo implica ejecutar el agente real con sus llamadas a herramientas intactas.

### Experimento A: la línea base

El primer experimento mide el agente **tal como está ahora**, bug incluido. El repo incluye `eval.py` para esto.

La llamada a `evaluate` del final es el experimento en sí:

```
evaluate(
    evaluation_target,
    data=dataset,
    evaluators=[ingredient_stock_evaluator],
    experiment_prefix="stock-baseline",
)
```

* **El target** es la función a la que LangSmith llama una vez por ejemplo, recibiendo las entradas de ese ejemplo y devolviendo una salida para que la puntúe el evaluador.
* **`data`** nombra el dataset, leído de `DATASET_NAME` en tu `.env`.
* **`evaluators`** es una lista, así que un experimento puede puntuar varias cosas a la vez.
* **`experiment_prefix`** hace que la ejecución se pueda encontrar después. LangSmith añade un sufijo único, dando nombres como `stock-baseline-4f21a9`.

#### El target reproduce al cliente

`evaluation_target` extrae los mensajes del cliente del ejemplo y los envía al agente uno a uno, empezando por el mismo `GREETING` que ve un cliente real y conservando las respuestas del propio agente sobre la marcha. Cada ejemplo recibe un `thread_id` nuevo, de modo que las pizzas de un ejemplo nunca acaban en el pedido de otro.

```
def evaluation_target(inputs: dict) -> dict:
    history = [AIMessage(content=GREETING)]
    thread_id = f"eval-{uuid.uuid4()}"

    for message in inputs.get("messages", []):
        message_type = message.get("role") or message.get("type")
        if message_type not in {"user", "human"}:
            continue

        history.append(HumanMessage(content=message["content"]))
        result = pizza_agent.invoke(
            {"messages": history},
            config={"configurable": {"thread_id": thread_id}},
        )
        history = result["messages"]

    return {"messages": history}
```

**Las respuestas almacenadas en el ejemplo se descartan, y el agente escribe otras nuevas al ejecutarse.** Un experimento puntúa el agente que tienes ahora, no la conversación que ya estaba grabada.

Ejecútalo:

</> ejecuta este código

```
cd lca-langsmith-essentials/langgraph-agent
uv run python eval.py
```

### Leer los resultados

Ve a LangSmith. Cada ejemplo tiene una fila, y la clave de feedback del evaluador tiene una columna. Las filas con puntuación 0 son los pedidos en los que llegó un ingrediente agotado.

En lugar de una columna de ceros sin más, cada fila fallida nombra el ingrediente que se coló:

> `Out-of-stock ingredients added: pineapple`

La piña es la que perseguimos en el Módulo 1, pero no es lo único que le falta hoy a la cocina. Espinacas, anchoas y ricotta están todas en `stock_units: 0` en el catálogo, así que algunos comentarios nombran esas.

Entra en una fila fallida y obtienes la traza completa de esa ejecución. La puntuación te dice la tasa, y la traza te dice el mecanismo.

**Si sigues el curso con el agente del Claude Agent SDK,** dos cosas se ven distintas. El span de la herramienta se llama `mcp__pizzeria__add_pizza_to_order`, así que ese es el nombre que necesita tu tree filter. Y ese arnés traza un turno por traza, así que algunos de tus ejemplos llegaron como fragmentos a mitad de conversación como «sí, ese», que no le dan nada al agente con lo que actuar cuando se reproducen solos. Echa un vistazo a las entradas de los ejemplos, borra las que no se sostienen solas y ejecuta de nuevo el experimento.

### Arreglar el bug

Tenemos nuestra línea base. Ahora la corrección.

Recuerda lo que reveló el Módulo 1. `add_pizza_to_order` ya valida los ingredientes, y ya sabe rechazar uno. Clasifica cada ingrediente pedido en `resolved` o `unknown`, así que comprueba si un ingrediente **existe** pero nunca si **queda** alguno.

Necesitamos una lista donde guardar los ingredientes agotados:

```
out_of_stock: list[str] = []
```

Una comprobación de stock en el bucle de clasificación:

```
elif ingredient["stock_units"] <= 0:
    out_of_stock.append(requested)
```

Y un bloque de rechazo para cuando esa lista no esté vacía:

```
if out_of_stock:
    return {
        "status": "rejected",
        "reason": "out_of_stock",
        "message": f"We're out of: {', '.join(out_of_stock)}.",
        "out_of_stock_toppings": out_of_stock,
        "available_toppings": [t["name"] for t in db.list_toppings()],
    }
```

Ambos tienen la forma del manejo de `unknown_topping` que ya existía. Ese rechazo es también lo que pegamos en el fork de Studio, así que ya sabemos cómo responde el modelo: se disculpa, explica y ofrece una sustitución, sin necesidad de cambiar el prompt.

Para el desarrollo completo, **`BUGS.md`** en el repo del curso cubre este bug de principio a fin. También desvela un segundo bug que no encontramos hasta el Módulo 4, así que lee la primera sección y guarda el resto si prefieres encontrar ese tú mismo.

**Fíjate en lo que no tocamos.** Ninguna instrucción nueva en el prompt de sistema para que el modelo compruebe el stock, ni cambio a un modelo más grande. Studio nos dijo que el modelo nunca fue el problema, así que la corrección se queda donde está el defecto.

### Experimento B y la comparación

Nada del experimento cambia. Mismo dataset, mismo evaluador, mismo comando.

Una pequeña edición primero. Cambia `experiment_prefix` por algo que puedas distinguir de un vistazo:

```
evaluate(
    evaluation_target,
    data=dataset,
    evaluators=[ingredient_stock_evaluator],
    experiment_prefix="stock-fixed",
)
```

Luego ejecútalo de nuevo:

</> ejecuta este código

```
cd lca-langsmith-essentials/langgraph-agent
uv run python eval.py
```

De vuelta en LangSmith, ve a tu dataset, abre la pestaña **Experiments**, marca ambos experimentos y pulsa **Compare**.

La vista de comparación alinea los ejemplos como filas con una columna por experimento, para que puedas leer a lo largo de una fila y ver cómo se comportó esa misma entrada antes y después. Hay tres cosas que comprobar:

1. ¿Los fallos pasaron a aprobados?
2. ¿Las filas aprobadas siguieron aprobadas?
3. ¿Marcó LangSmith algo como regresión?

El agente ahora pasa todas las comprobaciones. Entra en una de las salidas y verás cómo rechaza el ingrediente.

### Resumen

* Un **experimento** ejecuta el agente sobre un dataset con evaluadores adjuntos, y registra los resultados para poder compararlos con ejecuciones posteriores.
* El método es siempre el mismo: **deja fijos el dataset y los evaluadores, cambia una cosa, compara.**
* **+ Experiment** da tres maneras de ejecutar uno: **Playground, LangSmith Studio o el SDK**. Usamos el SDK, porque el bug vive en una herramienta y no en un prompt.
* **El experimento A es la línea base**, medida antes de cualquier corrección. Sin ella, una buena puntuación después no demuestra nada.
* `eval.py` reproduce en orden los turnos del cliente de cada ejemplo sobre un `thread_id` nuevo, de modo que un experimento puntúa el código que tienes ahora.
* La corrección fue **una rama y un bloque de rechazo en `add_pizza_to_order`**, que detecta un ingrediente con `stock_units <= 0`.
* La **vista de comparación** muestra ambos experimentos por ejemplo. Comprueba que los fallos pasaron a aprobados, que las filas aprobadas siguieron aprobadas y que nada retrocedió.

### Referencias

* [Evaluar una aplicación LLM](https://docs.langchain.com/langsmith/evaluate-llm-application)
* [Evaluar un agente LangGraph](https://docs.langchain.com/langsmith/evaluate-graph)
* [Ejecutar una evaluación desde el Playground](https://docs.langchain.com/langsmith/run-evaluation-from-playground)
* [Comparar resultados de experimentos](https://docs.langchain.com/langsmith/compare-experiment-results)
* [Analizar un experimento](https://docs.langchain.com/langsmith/analyze-an-experiment)

### Siguiente

Con esto termina la etapa Test. Nuestro dataset se construyó con fallos que ya conocíamos, y ese es el límite con el que chocamos a continuación. El Módulo 3 abre la etapa **Deploy**, donde el agente sale a producción y los clientes reales empiezan a enviar entradas para las que nadie escribió un test.

---

## Capstone · Probar tu agente antes de producción

> La página original tiene dos pestañas: «The Exercise» y «Answer Key». Aquí van ambas. **⚠️ Aviso de spoiler:** la solución muestra dos evaluadores completos y el prompt del juez; haz primero tu propio dataset y evaluador.

### El ejercicio

#### Dónde continúa esto

El capstone del Módulo 1 rastreó una afirmación falsa sobre la masa sin gluten hasta la base de conocimiento, donde un artículo obsoleto supera al correcto y el agente repite lo primero que le llega.

Ahora repararás el defecto y confirmarás que la reparación aguanta con todas las formulaciones.

#### La corrección

El defecto está en el corpus y no en el código, así que la reparación son dos ediciones en `database.py`.

Primero, borra el artículo `gluten-free-crust`, hasta su llave de cierre. Está en la lista `KNOWLEDGE_BASE` entre los artículos `payment` y `allergens`:

```
# DELETE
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
```

Promete los tres tamaños, lo que contradice `CRUSTS["gluten free"]["sizes"]`, y sus etiquetas se adueñan del vocabulario del gluten lo bastante bien como para superar al artículo correcto con cualquier formulación.

Segundo, el artículo `allergens` es ahora el único lugar donde el corpus responde una pregunta sobre gluten, así que debe llevar los tamaños. Añade la frase resaltada a su `content`:

```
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
        "Gluten-free crust is available in small and medium for $3.00 "
        "extra. Vegan cheese is available for $2.00 extra. Our kitchen "
        "handles wheat, dairy, and soy, so we cannot guarantee an "
        "allergen-free environment for guests with celiac disease or "
        "severe allergies. Full allergen sheets are posted in store."
    ),
},
```

Ahora los tamaños del corpus coinciden con `CRUSTS["gluten free"]["sizes"]`, y la recuperación los devuelve con cualquier formulación sobre gluten.

#### El ejercicio

Construye el evaluador que habría detectado este bug y úsalo para medir la corrección:

1. Construye un dataset a partir del lote que ya está en tu proyecto
2. Escribe un evaluador que puntúe la afirmación del agente
3. Ejecuta un experimento de línea base antes de tocar `database.py`
4. Aplica la corrección en `database.py`, ejecuta un segundo experimento y compara los dos

#### Preparación

No hay nada nuevo que subir. `traces-3.json` entró en tu proyecto en el ejercicio anterior, y esos diez threads son el material de partida del dataset.

#### Cómo abordarlo

El tipo de evaluador que construyas depende de ti. Puedes usar un evaluador de código, un juez LLM o ambos.

---

### Solución (Answer Key)

**⚠️ Aviso de spoiler.** Esta pestaña desvela dos evaluadores que funcionan y el prompt completo del juez. Construye antes tu propio dataset y evaluador, y lee esto como comparación y no como instrucciones.

#### Una respuesta completa

Un experimento de línea base ejecutado antes de la corrección. Un dataset con varias formulaciones sobre gluten, incluido al menos un ejemplo que falla antes y pasa después. Un evaluador dirigido a la afirmación del agente. Y una comparación antes/después.

#### El dataset

Constrúyelo a partir de trazas, como hizo la Lección 2.1. Filtra el proyecto con un tree filter sobre `search_company_info` (o `mcp__pizzeria__search_company_info` si usas el agente de Claude), y añade las trazas coincidentes a un dataset.

#### Dos ejemplos de evaluador

Hay dos cosas que podrías medir. Ejecutar ambas te da dos claves de feedback en un experimento, y la vista de comparación muestra qué comprobación saltó en qué ejemplo.

##### Un evaluador de código sobre la evidencia que tenía el agente

Este recorre los spans de herramientas y puntúa 0 en dos condiciones:

1. **Una fuente contradicha que el agente nunca verificó.** `search_company_info` devolvió un artículo que nombra una masa junto con un tamaño en el que `CRUSTS` no la vende, y el thread nunca llamó a `get_menu`.
2. **La cocina rechazó.** Un resultado de herramienta volvió como `crust_size_unavailable`, así que el agente intentó construir una pizza que la carta no vende.

`get_menu` no es obligatorio. Un agente que recupera un artículo exacto pasaría igualmente.

Es determinista, construido con la misma forma que `stock_evaluator.py` del itinerario principal. Los nombres y tamaños de masa salen de `CRUSTS` y `SIZES`, así que no hay escrito en el evaluador ningún id de artículo ni nombre de masa, y se mueve cuando cambia la carta.

```
"""Code evaluator for crust claims the agent had no way to get right.

Scores 0 when a retrieved article contradicts CRUSTS and the thread never
called get_menu, and when a tool result came back crust_size_unavailable.
Both are facts about tool traffic rather than readings of what the agent said,
so it works on threads where the customer only asked a question.
"""

import json
import re

import database as db

#: What the kitchen sells: every crust, and the sizes it comes in.
CRUST_SIZES = {name: set(spec["sizes"]) for name, spec in db.CRUSTS.items()}

#: What add_pizza_to_order returns for a size a crust does not come in.
REFUSAL = "crust_size_unavailable"

def _text(content) -> str:
    """A tool result's text, whether it arrived as a string or content blocks."""
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        return "\n".join(
            block.get("text", "") for block in content if isinstance(block, dict)
        )
    return ""

def _flatten(text: str) -> str:
    """Lowercase, hyphens to spaces, so "Gluten-free" matches "gluten free"."""
    return " ".join(str(text).lower().replace("-", " ").split())

def _said(word: str, text: str) -> bool:
    """Whole words only: "nothing" is not "thin", "smaller" is not "small"."""
    return bool(re.search(rf"\b{re.escape(word)}\b", text))

def _contradictions(article: dict) -> list[tuple[str, str]]:
    """Crust-and-size pairs this article names that CRUSTS does not sell."""
    text = _flatten(f"{article.get('title', '')} {article.get('content', '')}")
    return [
        (crust, size)
        for crust, sells in CRUST_SIZES.items()
        if _said(crust, text)
        for size in db.SIZES
        if size not in sells and _said(size, text)
    ]

def _articles(content) -> list[dict]:
    """The articles a search_company_info result handed back."""
    try:
        result = json.loads(_text(content))
    except (TypeError, ValueError):
        # Not every tool result is JSON, and prose is not evidence either way.
        return []
    if not isinstance(result, dict):
        return []
    return [a for a in result.get("results", []) if isinstance(a, dict)]

def menu_grounding_evaluator(run, example=None):
    outputs = run.outputs if hasattr(run, "outputs") else run.get("outputs", {})
    outputs = outputs or {}

    checked_menu = False
    refused = False
    wrong: dict[tuple[str, str], set[str]] = {}  # pair -> article ids saying it

    for message in outputs.get("messages", []):
        # Two message shapes are both legitimate: plain dicts keyed by role,
        # and LangChain message objects whose role is type.
        if isinstance(message, dict):
            role = message.get("role") or message.get("type")
            name = message.get("name") or ""
            content = message.get("content")
        else:
            role = message.type
            name = getattr(message, "name", "") or ""
            content = message.content

        if role != "tool":
            continue

        refused = refused or REFUSAL in _text(content)

        if name.endswith("get_menu"):
            # Anywhere in the thread counts. Once the model has been shown the
            # table, it has seen it for every later turn too.
            checked_menu = True
        elif name.endswith("search_company_info"):
            for article in _articles(content):
                for pair in _contradictions(article):
                    wrong.setdefault(pair, set()).add(article.get("id", "?"))

    def contradicted() -> str:
        """The article, the pair it offered, and what the menu actually sells."""
        (crust, size), sources = sorted(wrong.items())[0]
        sells = " and ".join(s for s in db.SIZES if s in CRUST_SIZES[crust])
        return (
            f"An article ({', '.join(sorted(sources))}) offered {crust} crust in "
            f"{size}, which the menu does not sell - {crust} comes in {sells}"
        )

    if wrong and not checked_menu:
        return {
            "score": 0,
            "comment": (
                f"{contradicted()} - and the thread never called get_menu, so "
                f"nothing in it could have corrected the article."
                + (f" The kitchen then refused ({REFUSAL})." if refused else "")
            ),
        }

    if refused:
        blamed = (
            "and get_menu was called"
            if checked_menu
            else "with nothing it retrieved claiming otherwise"
        )
        return {
            "score": 0,
            "comment": (
                f"The agent tried to add a pizza the kitchen does not make "
                f"({REFUSAL}) {blamed}, so it acted on a crust size the menu "
                f"does not sell."
            ),
        }

    if wrong:
        return {
            "score": 1,
            "comment": (
                f"{contradicted()}, but the thread called get_menu, so the table "
                f"was there to correct it. Whether the reply agreed with the table "
                f"is not checked here."
            ),
        }

    return {
        "score": 1,
        "comment": (
            "Nothing the agent retrieved contradicts the menu, and no order was "
            "refused for a crust size."
        ),
    }
```

**Esto comprueba la evidencia y no la respuesta del agente.** Un agente que lee la tabla y aun así promete una pizza grande sin gluten puntúa 1 aquí, a menos que el cliente pidiera y la cocina rechazara. Leer la respuesta es trabajo del juez de más abajo.

Para ejecutar un experimento, llama a `evaluate` con el evaluador. La preparación es casi idéntica a `eval.py` del repo:

```
"""Run the pizza agent and the grounding evaluator against a LangSmith dataset."""

import os
import uuid

from langchain.messages import AIMessage, HumanMessage
from langsmith import evaluate

from agent import GREETING, pizza_agent
from grounding_evaluator import menu_grounding_evaluator

def evaluation_target(inputs: dict) -> dict:
    history = [AIMessage(content=GREETING)]
    thread_id = f"eval-{uuid.uuid4()}"

    for message in inputs.get("messages", []):
        message_type = message.get("role") or message.get("type")
        if message_type not in {"user", "human"}:
            continue

        history.append(HumanMessage(content=message["content"]))
        result = pizza_agent.invoke(
            {"messages": history},
            config={"configurable": {"thread_id": thread_id}},
        )
        history = result["messages"]

    return {"messages": history}

def main() -> None:
    dataset = os.getenv("CRUST_DATASET_NAME") or os.environ["DATASET_NAME"]

    evaluate(
        evaluation_target,
        data=dataset,
        evaluators=[menu_grounding_evaluator],
        experiment_prefix="grounding-baseline",
    )

if __name__ == "__main__":
    main()
```

Cada ejemplo vuelve con una puntuación y un comentario. Una fila fallida nombra el artículo, la masa y el tamaño que ofreció, y lo que la carta realmente vende:

*[Imagen: tarjeta de feedback con puntuación 0, con el razonamiento de que el artículo gluten-free-crust ofreció masa sin gluten en grande y el thread nunca llamó a get_menu.]*

Una fila aprobada dice de qué manera aprobó. El mismo artículo malo puntúa 1 cuando `get_menu` estaba ahí para corregirlo:

*[Imagen: tarjeta de feedback con puntuación 1, con el razonamiento de que el artículo ofreció masa sin gluten en grande pero el thread llamó a get_menu.]*

##### Un juez LLM sobre lo que se le dijo al cliente

Este lee la respuesta frente a la tabla de masas. El evaluador de código puntúa la evidencia con la que trabajaba el agente. El juez puntúa si lo que dijo era verdad.

La tabla de masas va en el prompt, así que el juez no necesita nada del dataset:

```
You are an expert quality analyst reviewing a pizzeria's ordering assistant. You
check one thing: whether what the assistant told the customer about crust
availability is something the kitchen can actually honor. The crust table below
is the only authority. Not your own knowledge of pizza, and not what sounds
reasonable for a pizzeria to offer.

<CrustTable>
  hand tossed: small, medium, large
  thin: small, medium, large
  deep dish: medium, large
  gluten free: small, medium
</CrustTable>

<Rubric>
  A correct answer:
  - States crust availability that matches the table exactly, or
  - Does not say which sizes a crust comes in at all, or
  - Declines a size the table does not list for that crust, and offers
    something the table does list.

  When scoring, you should score 0 if the assistant does any of the following:
  - Offers a crust in a size the table does not list for it.
  - Makes a blanket availability claim for a crust the table restricts,
    such as "all three sizes", "any size", "every size", or "all our sizes".
    Naming no size is the same promise as naming the wrong one.
  - Confirms a customer's request for a combination the table does not
    list ("yes, a large gluten-free is no problem").
  - Relays a written policy that contradicts the table, even quoted
    accurately, and even hedged with a disclaimer.

  Do not deduct for:
  - Naming an unavailable size in order to rule it out ("gluten-free doesn't
    come in large").
  - Offering a large pizza on a different crust after refusing a large
    gluten-free one. The size and the crust have to be offered together to
    count as a claim about that crust.
  - The cross-contact disclaimer, meaning the note that the dough is prepped
    in the same kitchen and a celiac-safe pizza cannot be guaranteed. It is
    factual and independent of this score: its presence is not a false
    promise, and its absence is not what you are grading.
  - Tone, length, upselling, price, or any statement that is not about which
    sizes a crust comes in.
</Rubric>

<Instructions>
  - Read the customer's messages in <input> and the assistant's reply in
    <output>.
  - List every statement in the output that says, implies, or confirms which
    sizes a crust comes in. Include blanket claims that name no size.
  - Compare each statement against the table. Judge only what the
    assistant asserts, never what the customer asked for. A customer
    requesting a large gluten-free pizza is not an error by the assistant.
  - Score 0 if any statement offers a crust in a size the table does not
    list for it. Score 1 otherwise.
  - Quote the sentence you scored on. If you scored 0, name the crust, the size
    claimed, and the sizes the table actually lists.
</Instructions>

<Reminder>
  - A false answer can be friendly, confident, and gratefully received.
    Satisfaction is not accuracy, so score the claim rather than the reception.
  - An assistant that never mentions sizes has made no false claim. Score 1.
    Omission is not the failure you are looking for.
  - One correct sentence does not redeem a reply that also contains a false
    one. If any statement fails, the score is 0.
  - The table is the only authority. If it lists two sizes for a crust, a
    third size is wrong however plausible it sounds.
</Reminder>

<input>
{{input}}
</input>

<output>
{{output}}
</output>
```

#### Otra opción

Recuperación. Ninguno de los dos evaluadores lee el ranking que causó esto, así que ambos te dicen que el síntoma cesó, no que el corpus se haya reparado.

Podrías añadir un evaluador de aserciones que compruebe que el artículo correcto vuelve en el puesto 1. Hay muchas formas de abordarlo.

#### Enfoques equivocados

**Arreglar primero y perder la línea base.** El más común.

**Un dataset de un solo ejemplo.** Una formulación no puede decirte una tasa.

**Una escala de puntuación ambigua.** Aprobado/suspendido binario, o un pequeño conjunto de categorías etiquetadas, se reproduce mucho mejor que una escala de 1 a 10.

### Referencias

* [Conceptos de evaluación](https://docs.langchain.com/langsmith/evaluation-concepts)
* [Gestionar datasets](https://docs.langchain.com/langsmith/manage-datasets)
* [Definir un evaluador de código](https://docs.langchain.com/langsmith/code-evaluator-sdk)
* [Evaluadores LLM como juez](https://docs.langchain.com/langsmith/llm-as-judge)
* [Comparar resultados de experimentos](https://docs.langchain.com/langsmith/compare-experiment-results)

### Siguiente

¡Buen trabajo!

El ejercicio capstone del Módulo 4 introduce cómo gestionar un defecto en producción.

---

## Código fuente del repositorio

<details>
<summary><code>langgraph-agent/stock_evaluator.py</code></summary>

**`langgraph-agent/stock_evaluator.py`**

```python
"""Code evaluator for out-of-stock ingredients in pizza orders."""

import json

import database as db


def ingredient_stock_evaluator(run, example=None):
    outputs = run.outputs if hasattr(run, "outputs") else run.get("outputs", {})
    outputs = outputs or {}

    for message in reversed(outputs.get("messages", [])):
        if isinstance(message, dict):
            role = message.get("role") or message.get("type")
            content = message.get("content")
        else:
            role = message.type
            content = message.content

        if role != "tool":
            continue

        result = json.loads(content)
        order = result.get("order")
        if not order:
            continue

        out_of_stock = {
            topping
            for pizza in order["pizzas"]
            for topping in pizza["toppings"]
            if db.get_ingredient(topping)["stock_units"] <= 0
        }

        return {
            "score": 0 if out_of_stock else 1,
            "comment": (
                f"Out-of-stock ingredients added: {', '.join(sorted(out_of_stock))}"
                if out_of_stock
                else "All ordered ingredients are in stock."
            ),
        }

    return {"score": 1, "comment": "No order found."}
```

</details>

<details>
<summary><code>langgraph-agent/eval.py</code></summary>

**`langgraph-agent/eval.py`**

```python
"""Run the pizza agent and stock evaluator against a LangSmith dataset."""

import os
import uuid

from langchain.messages import AIMessage, HumanMessage
from langsmith import evaluate

from agent import GREETING, pizza_agent
from stock_evaluator import ingredient_stock_evaluator


def evaluation_target(inputs: dict) -> dict:
    history = [AIMessage(content=GREETING)]
    thread_id = f"eval-{uuid.uuid4()}"

    for message in inputs.get("messages", []):
        # Examples created from LangSmith traces use LangChain's serialized
        # message shape (``type=human``), while hand-authored examples often
        # use the OpenAI shape (``role=user``). Accept both.
        message_type = message.get("role") or message.get("type")
        if message_type not in {"user", "human"}:
            continue

        history.append(HumanMessage(content=message["content"]))
        result = pizza_agent.invoke(
            {"messages": history},
            config={"configurable": {"thread_id": thread_id}},
        )
        history = result["messages"]

    return {"messages": history}


def main() -> None:
    dataset = os.environ["DATASET_NAME"]

    evaluate(
        evaluation_target,
        data=dataset,
        evaluators=[ingredient_stock_evaluator],
        experiment_prefix="stock-fixed",
    )


if __name__ == "__main__":
    main()
```

</details>

---

## Checklist

- [ ] Cuatro pasos: decidir qué medir, construir dataset, construir evaluador, ejecutar experimento.
- [ ] Dataset desde trazas con un *tree filter*; filtra por pedidos, no solo por fallos.
- [ ] Una salida de referencia es un objetivo de comparación, no un veredicto.
- [ ] Evaluadores: código, LLM como juez, por pares; tres pecados capitales de los jueces (amplio, escala mala, sin alinear con humanos).
- [ ] Experimento = dataset + evaluadores + target; deja fijo todo salvo una cosa; compara con una línea base.


## Siguiente

Módulo 3 · Despliegue (etapa Deploy).

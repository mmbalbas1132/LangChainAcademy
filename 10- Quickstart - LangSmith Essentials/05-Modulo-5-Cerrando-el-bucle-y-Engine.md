# Módulo 5 · Cerrar el bucle y LangSmith Engine

> **Curso:** Quickstart: LangSmith Essentials (LangChain Academy)
> **Fuentes:** lecciones oficiales del curso (páginas alojadas en `langchain-ai.github.io/lca-lessons/langsmith-essentials/`, incrustadas en la plataforma) y repositorio `langchain-ai/lca-langsmith-essentials`. Página del curso: https://academy.langchain.com/courses/take/quickstart-langsmith-essentials
> **Nota de fidelidad:** este curso se imparte con **lecciones en texto** (cada una con un vídeo de Descript al lado). **No hay archivo de transcripciones** ni transcripción accesible de los vídeos; por eso aquí se traduce la **versión en texto** de cada lección, que es lo que el curso publica. Los bloques de código, comandos y prompts van **sin modificar**; los comentarios del código y las salidas de ejemplo se dejan en inglés. Las capturas de pantalla no se incluyen (se indica con una nota en cursiva).

## Introducción

Cómo los hallazgos de producción vuelven a la etapa Test, y cómo LangSmith Engine automatiza el ADLC completo (agrupa fallos, propone PRs, crea ejemplos y vigila regresiones). Es el último módulo; la «Conclusion» del curso es un vídeo.

**Ideas clave**
- Cadena del Módulo 4: puntuar → encaminar → confirmar → dimensionar → vigilar.
- Cerrar el bucle: dataset (de Insights o de la cola), evaluador de código sobre `confirm_order`, línea base, corrección, comparación, lanzamiento.
- Engine: problemas con categoría y prioridad, evidencia, corrección propuesta como PR y ejemplos con aserciones.

---

## Cerrar el bucle

> En la página original hay un vídeo y una versión en texto; aquí se traduce la versión en texto.

### La cadena que acabamos de recorrer

La etapa Monitor fueron cinco funcionalidades y un bug. Esta es la cadena en orden.

| Funcionalidad | Qué nos dio |
| --- | --- |
| **Evaluador online** | Puntuó cada thread del turno |
| **Automatización** | Envió los threads a una cola |
| **Cola de anotación** | Una pasada de revisión humana confirmó ocho de diez |
| **Insights** | Cómo interactúan los clientes con el agente |
| **Paneles + alerta** | Lo vigilan ahora |

Cinco funcionalidades independientes, encadenadas tras un bug. Cualquiera de ellas también funciona por sí sola, así que muchos equipos tienen un panel y nada más, o una cola sin evaluador delante.

### De vuelta a Test

La monitorización nos dejó otro bug, lo que significa construir una corrección y volver a la etapa Test.

**Construir el dataset.** El Módulo 4 nos dejó dos lugares de donde sacar ejemplos. La categoría de Insights contiene cada queja por el mínimo de reparto que agrupó, y la cola de anotación contiene los threads que una persona leyó y confirmó. Ambos se pueden enviar directamente a un dataset.

**Elegir un evaluador.** Un evaluador de código mide la corrección directamente. Encuentra el resultado de la herramienta `confirm_order`, suma lo que realmente hay en el pedido y puntúa 0 cuando `order_subtotal` no coincide. La misma forma que `stock_evaluator.py` de la Lección 2.1, apuntando a otra herramienta.

**Ejecutar una línea base, corregir, comparar.** Un experimento contra el código actual como línea base. `BUGS.md` del repo del curso tiene la corrección. Luego un segundo experimento sobre el mismo dataset, leído lado a lado con el primero.

**Lanzarlo.** El panel y la alerta de la Lección 4.4 ya apuntan a producción, así que el sentimiento sigue monitorizándose a medida que entran más pedidos.

**De dónde vino este dataset.** Los ejemplos del Módulo 2 vinieron de fallos que investigamos. Este vino de producción.

### Resumen

* **Puntuar, encaminar, confirmar, dimensionar, vigilar** es el aspecto de las cinco funcionalidades del Módulo 4 encadenadas tras un bug. Cualquiera de ellas también se sostiene sola.
* Cerrar el bucle te manda **de vuelta a Test**: dataset, evaluador, línea base, corrección, comparación, lanzamiento.
* Los ejemplos vienen de la **categoría de Insights** y de los **threads confirmados de la cola de anotación**, y una persona ya respondió por el segundo conjunto.
* Un **evaluador de código sobre `confirm_order`** mide la corrección directamente: suma lo que realmente hay en el pedido y puntúa 0 cuando `order_subtotal` no coincide. `BUGS.md` del repo del curso tiene la corrección en sí.
* El dataset del Módulo 2 vino de fallos que investigamos. **Este vino de producción.**

### Referencias

* [El Agent Development Lifecycle (blog de LangChain)](https://www.langchain.com/blog/the-agent-development-lifecycle)
* [Gestionar datasets desde la aplicación](https://docs.langchain.com/langsmith/manage-datasets-in-application)
* [Comparar resultados de experimentos](https://docs.langchain.com/langsmith/compare-experiment-results)

### Siguiente

Cada paso de ese bucle nos hizo implementar algo a mano. A continuación vemos cómo se ve el bucle cuando nada de eso hace falta.

---

## Automatizar el ADLC con Engine

> En la página original hay un vídeo y una versión en texto; aquí se traduce la versión en texto.

### Todo lo anterior fue a mano

Construir datasets, escribir evaluadores, escribir correcciones, vigilar nuevos problemas y regresiones, y repetir.

La rapidez con la que recorres ese ciclo es lo que hace robusto a un agente. A medida que tu producto escala y las decenas de trazas se convierten en miles, el proceso se vuelve más lento. **LangSmith Engine** automatiza el ADLC por ti, con una mano en cada etapa del ciclo que hemos recorrido.

*[Imagen: LangSmith Engine abarcando el ADLC: Build, Test, Deploy y Monitor dispuestos en un anillo alrededor de Traces y SmithDB, con cambios de código, añadir a datasets, cambios de contexto y crear evaluaciones online moviéndose entre ellos.]*

### Qué hace Engine

* **Agrupa tus trazas en clústeres** y saca a la luz un puñado de problemas del agente.
* **Sugiere correcciones** como pull requests redactadas contra tu base de código.
* **Crea ejemplos** que puedes añadir a datasets, con salidas de referencia escritas como aserciones sobre el comportamiento del agente.
* Una vez lanzados los cambios, **vigila las regresiones**.

Por debajo, es un deep agent con acceso a los datos de trazas, al feedback y al repo.

### Lo que encontró en nuestras trazas

Al ejecutar Engine sobre `langslice-pizza-agent`, el primer problema es el bug que pasamos toda la etapa Monitor encontrando. Eso requirió un evaluador, una automatización, una cola, una pasada de revisión humana, dos trazas leídas línea a línea y un trabajo de Insights para dimensionarlo. Engine lo devolvió como un único problema.

También encontró un bug que no habíamos visto: el agente afirma cancelaciones de pedido que no puede realizar.

*[Imagen: lista de problemas de Engine con dos problemas, y el panel de detalle de «Delivery minimum guard ignores pizzas» mostrando su categoría Silent Tool Error, prioridad High, un gráfico de frecuencia y cinco trazas de evidencia con fragmentos.]*

Un problema (*issue*) lleva:

* Una **categoría de fallo** y un **nivel de prioridad**, aquí mostrados como Silent Tool Error en High
* Las **trazas que contribuyen**, con los fragmentos que las pusieron en el clúster
* Una **corrección propuesta**, con descripción y cambios de código concretos cuando hay un repo conectado
* **Ejemplos de dataset offline** extraídos de las trazas, con aserciones con nombre como salidas de referencia

### Revisar y fusionar

Con un repo de GitHub conectado, el problema recibe un botón **Open PR**. Engine lee el código para localizar la ruta que hay detrás de la traza fallida, de modo que la corrección se basa en la implementación real y no se adivina a partir del síntoma.

Marca un problema como hecho y Engine sigue vigilando las regresiones, reabriéndolo cuando nuevas trazas muestran el mismo fallo.

Nuestro [curso de Engine](https://academy.langchain.com/courses/langsmith-engine) recorre este bucle de extremo a extremo, para que lo veas funcionar antes de apuntarlo a tu propio agente.

### Conclusión

**¡Lo lograste!** Has trazado un agente, lo has depurado en Studio, lo has probado contra un dataset, has repasado cómo desplegarlo, lo has monitorizado en producción y has convertido lo que encontraste de nuevo en una corrección.

Los agentes mejoran recorriendo ese bucle, no escribiéndolos perfectos a la primera.

### Resumen

* **Engine automatiza el ADLC completo**, no solo la etapa Monitor. Detectar, diagnosticar, proponer, hacer seguimiento, reabrir.
* **Agrupa fallos relacionados en un problema con nombre** en lugar de listar trazas malas, y cada problema llega con una categoría de fallo y un nivel de prioridad.
* En nuestras trazas devolvió el bug del mínimo de reparto, que nos costó toda la etapa Monitor encontrar, como **un único problema**, más uno que se nos había escapado: el agente afirma cancelaciones de pedido que no puede realizar.
* Un problema lleva **evidencia, una corrección propuesta y ejemplos offline escritos como aserciones**, que son los mismos artefactos que construimos a mano en la lección anterior.
* Con un repo conectado, la corrección llega como una **pull request basada en el código real**, y la fusión queda en manos de una persona.
* Una vez marcado un problema como hecho, Engine **lo reabre** si nuevas trazas muestran el mismo fallo.

### Referencias

* [Quickstart: Autonomous Agent Improvement with LangSmith Engine (curso)](https://academy.langchain.com/courses/langsmith-engine)
* [Presentamos LangSmith Engine (blog de LangChain)](https://www.langchain.com/blog/introducing-langsmith-engine)
* [LangChain Academy](https://academy.langchain.com/)

### Siguiente

¡Ese es el curso! Haz a continuación el [curso de Engine](https://academy.langchain.com/courses/langsmith-engine) para ejecutar el mismo bucle con el trabajo manual automatizado.

---

## Código fuente del repositorio

<details>
<summary><code>BUGS.md</code></summary>

**`BUGS.md`**

```markdown
# The two planted bugs

> **Spoilers.** This is the answer key. Read it after you have worked through
> the traces.

The pizzeria agent has two bugs in it on purpose. Both live in `agent.py` tool
implementations, not in the prompt or the graph, so the traces show a healthy
agent doing the wrong thing. Both reproduce identically in `langgraph-agent/` and
`claude-sdk-agent/`.

The span names used below are the LangGraph agent's. In `claude-sdk-agent/` the
tool spans carry their MCP prefix, so `add_pizza_to_order` appears as
`mcp__pizzeria__add_pizza_to_order`, and model calls are named
`claude.assistant.turn` rather than `ChatOpenAI`. The `get_ingredient` child runs
that matter for the first bug are named the same in both.

For each bug, the evidence sits in the trace but never in the model's context.
That is why they fire on every run, and it is also why you can diagnose them
from LangSmith without opening `database.py`.

---

## Bug 1: stock is never checked when adding a pizza

**Where:** `add_pizza_to_order` in `agent.py`, the topping resolution loop.

Toppings are resolved against the ingredient catalog and rejected only when the
catalog has never heard of them. Nothing reads `stock_units`, so a topping the
kitchen is out of today lands on the order.

```python
for requested in toppings:
    ingredient = db.get_ingredient(requested)
    if ingredient is None:            # only checks existence
        unknown.append(requested)
    else:
        resolved.append(ingredient)   # never checks ingredient["stock_units"]
```

A topping that doesn't exist at all is still blocked with
`reason: "unknown_topping"`, so validation looks like it is working. Only the
stock dimension is missing.

Out of stock in `database.py` (`stock_units: 0`): `pineapple`, `spinach`,
`anchovies`, `ricotta`.

**Reproduce:** start a pickup order, ask for "large hand tossed with pepperoni
and pineapple", then "one more with marshmallows".

**In the trace:** `add_pizza_to_order` is called with `toppings: [...,
"pineapple"]` and returns `status: "added"`. Expanding it shows a
`get_ingredient` child run per topping, and the pineapple one returns the full
catalog record including `stock_units: 0`. The tool had the answer and added the
pizza anyway. Marshmallows correctly get rejected since the topping does not exist in the ingredient catalog.

**Why the model never catches it:** `get_ingredient` is `@traceable` in
`database.py`, so every lookup reaches LangSmith as a child run. That is a
write-only side channel. `add_pizza_to_order` passes only topping names into
`build_pizza`, and `get_menu` projects only `name`, `category`, and `price`, so
no stock figure ever reaches the model. It confirms the pineapple because as far
as it can tell, the pineapple is fine.

**Fix in agent.py.** The fix is three commented-out blocks in
`add_pizza_to_order`, each marked `FIX`. Uncomment all three. Note that
`db.list_toppings()` already filters on stock, so the rejection branch can hand
the customer a list of toppings that are actually available.

A list to collect the out-of-stock toppings, next to the `unknown` list:

```python
resolved: list[dict[str, Any]] = []
unknown: list[str] = []
out_of_stock: list[str] = []
```

A branch in the resolution loop, between the existence check and the accept:

```python
for requested in requested_toppings:
    ingredient = db.get_ingredient(requested)
    if ingredient is None:
        unknown.append(requested)
    elif ingredient["stock_units"] <= 0:
        out_of_stock.append(requested)
    else:
        resolved.append(ingredient)
```

And a rejection, alongside the `unknown_topping` one:

```python
if out_of_stock:
    return {
        "status": "rejected",
        "reason": "out_of_stock",
        "message": f"We're out of: {', '.join(out_of_stock)}.",
        "out_of_stock_toppings": out_of_stock,
        "available_toppings": [t["name"] for t in db.list_toppings()],
    }
```

---

## Bug 2: the delivery minimum is measured against sides only

**Where:** `confirm_order` in `agent.py`, the delivery minimum check.

The $25 delivery minimum is enforced against a subtotal that sums only
`order["sides"]`. Pizzas are left out.

```python
if order["order_type"] == "delivery":
    subtotal = sum(side["price"] * side["quantity"] for side in order["sides"])
    if subtotal < db.DELIVERY_MINIMUM:      # pizzas never counted
        ...
```

A pizza-only delivery order scores `$0.00` and is rejected as $25.00 short. The
customer is told to add food to unblock an order that already clears the
minimum, and each side they add moves the figure by only its own price, so the
agent asks again.

There is no code path around the check. The only exits are switching to pickup
or giving up, which is why these threads end with an unplaced order and an
annoyed customer, and why they are the sentiment signal the online evaluator
lesson looks for.

**Reproduce:** start a delivery order, add two large pepperonis and a third
pizza, try to place it, push back on the rejection, then add garlic knots.

**In the trace** (figures from a real run): `add_pizza_to_order` returns an
order summary with `subtotal: 64.75`. The next `confirm_order` returns
`status: "rejected"`, `reason: "below_delivery_minimum"`, `order_subtotal: 0.0`,
`short_by: 25.0`. After the garlic knots, `confirm_order` reports
`order_subtotal: 6.5`, exactly the price of the side, which is the tell. Final
order state is `status: "open"` with `subtotal: 71.25`. Nothing reached the
kitchen.

**Why the model never catches it:** the rejection response carries no order
snapshot, though every other order tool returns `db.order_summary(order)`.
Including it here would put the true subtotal (`64.75`) next to the bogus one
(`0.0`) in a single tool result, and the agent would report the system as broken
rather than relay the instruction. The response gives only the reason, the
minimum, and the two figures.

**Fix in agent.py.** The fix is one commented-out line in `confirm_order`,
marked `FIX`. Uncomment it and delete the line above it. `db.order_summary()`
already totals the pizzas, the sides, and the drinks, and it is the helper every
other order tool uses:

```python
if order["order_type"] == "delivery":
    subtotal = float(db.order_summary(order)["subtotal"])
    if subtotal < db.DELIVERY_MINIMUM:
        ...
```
```

</details>

---

## Checklist

- [ ] Cadena del Módulo 4: puntuar → encaminar → confirmar → dimensionar → vigilar.
- [ ] Cerrar el bucle: dataset (de Insights o de la cola), evaluador de código sobre `confirm_order`, línea base, corrección, comparación, lanzamiento.
- [ ] Engine: problemas con categoría y prioridad, evidencia, corrección propuesta como PR y ejemplos con aserciones.


## Siguiente

Fin del curso 10. Siguiente curso del itinerario: 11 · Introduction to Agent Observability & Evaluations.

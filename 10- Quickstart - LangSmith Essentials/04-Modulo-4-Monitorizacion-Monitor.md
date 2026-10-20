# Módulo 4 · Monitorización en producción (etapa Monitor)

> **Curso:** Quickstart: LangSmith Essentials (LangChain Academy)
> **Fuentes:** lecciones oficiales del curso (páginas alojadas en `langchain-ai.github.io/lca-lessons/langsmith-essentials/`, incrustadas en la plataforma) y repositorio `langchain-ai/lca-langsmith-essentials`. Página del curso: https://academy.langchain.com/courses/take/quickstart-langsmith-essentials
> **Nota de fidelidad:** este curso se imparte con **lecciones en texto** (cada una con un vídeo de Descript al lado). **No hay archivo de transcripciones** ni transcripción accesible de los vídeos; por eso aquí se traduce la **versión en texto** de cada lección, que es lo que el curso publica. Los bloques de código, comandos y prompts van **sin modificar**; los comentarios del código y las salidas de ejemplo se dejan en inglés. Las capturas de pantalla no se incluyen (se indica con una nota en cursiva).

## Introducción

Evaluadores online (tuned y propios), automatizaciones, colas de anotación, Insights, paneles y alertas, más el capstone de monitorización. Aparece el segundo bug del curso (mínimo de reparto medido solo contra complementos).

**Ideas clave**
- Sin errores no significa buen comportamiento; la evaluación online no tiene verdad de referencia.
- Tres formas de preguntar a producción: evaluadores tuned (LangChain), evaluadores online (tú), Insights (las trazas).
- Evaluador de sentimiento sobre *threads*, binario; automatización que envía positivos y negativos a una cola.
- La revisión humana descubrió una laguna del juez (resultado vs tono) → se reescribe la rúbrica.
- Insights agrupa; los números exactos son de un evaluador + panel; alertas sobre Feedback Score.

---

## Evaluadores online y automatizaciones

> En la página original hay un vídeo y una versión en texto; aquí se traduce la versión en texto.

### El agente está en producción

LangSlice está tomando pedidos reales de clientes reales, y las trazas llegan a nuestro proyecto de LangSmith `langslice-pizza-agent`.

La pizzería LangSlice está a punto de empezar su turno de comidas. Ese lote de trazas espera en `traces/traces-2.json`, con clientes y pedidos distintos de los del primer lote.

Primero configuraremos un **evaluador online** y una **automatización**, luego subiremos el nuevo lote y veremos qué detectan.

### Qué medir

De vuelta en la etapa de pruebas, solo supimos que los clientes estaban molestos porque el personal de LangSlice nos lo dijo, y para cuando diagnosticamos el bug y lanzamos una corrección, esos pedidos ya eran historia.

La evaluación online puntúa el tráfico a medida que llega. No hay salida de referencia con la que comparar, porque los clientes eligen las entradas y nadie conoce de antemano la respuesta correcta. Así que medimos lo que puede leerse de la propia conversación. Empezaremos con el **sentimiento** del cliente, directamente de lo que escribió, y detectaremos a un cliente descontento según entra el pedido.

### Tres maneras de hacer una pregunta a producción

|  | La pregunta que responde | Quién escribe la pregunta |
| --- | --- | --- |
| **Evaluadores tuned** | ¿Salió algo mal en esta conversación? | LangChain |
| **Otros evaluadores online** | ¿Estaba descontento este cliente? | Tú |
| **Insights** | ¿Por qué están molestos los clientes? | Las trazas |

#### Una cuarta opción: reutilizar un evaluador offline

Un evaluador offline que **nunca lee salidas de referencia** se ejecuta online tal cual. `ingredient_stock_evaluator`, el que escribimos en la etapa de pruebas, es uno de ellos. Extrae el pedido terminado de las salidas del agente y comprueba cada ingrediente contra el catálogo, de modo que puntúa un pedido por sí solo, sin una respuesta correcta con la que comparar.

LangSmith puede ejecutar esa misma comprobación sobre tráfico en vivo como **evaluador de código**, configurado desde la pestaña **Evaluators**. Cambian dos cosas. Los evaluadores online reciben solo el run, así que el argumento `example` desaparece. Y el código se ejecuta dentro de LangSmith sin acceso a red, así que la consulta al catálogo tendría que vivir en el propio evaluador.

### Evaluadores tuned

**Disponibilidad.** Los evaluadores tuned están en beta y requieren al menos un plan Plus. Nada posterior en este curso depende de tener uno, así que esta sección muestra cómo usarías uno en lugar de pedirte que lo sigas.

Un **evaluador tuned** es un evaluador terminado que LangChain construye, evalúa con benchmarks, versiona y mantiene. Lo eliges de una galería y lo adjuntas a un proyecto.

El primero es **Perceived Error (Tuned)**. Devuelve verdadero o falso, con una explicación, sobre si una conversación muestra evidencia de un error. Busca a un cliente que corrige al agente, repite una petición o rechaza una acción, y al agente que se contradice, admite un error o deja cosas sin resolver.

El atractivo práctico es que no hay nada que construir. No escribes ni versionas un prompt de juez, no eliges modelo ni ejecutas la inferencia, y sale hasta un 82 % más barato que ejecutar tu propio juez.

Para activarlo: pestaña **Evaluators**, **+ Evaluator**, y luego **Perceived Error (Tuned)** bajo **LangChain Tuned**. Define un filtro opcional y una tasa de muestreo, y guarda.

Puntúa **threads y no runs**, y necesita al menos dos pares de mensajes humano/IA.

**Pregunta:** Tu agente lleva una semana en producción. No tienes evaluadores ejecutándose y todavía no sabes qué suele salir mal. ¿Qué te da cobertura útil más rápido?

**A)** Escribir un evaluador LLM como juez para el modo de fallo que consideres más probable, muestreado al 5 % para controlar el coste

**B)** Adjuntar el evaluador tuned Perceived Error, que no necesita rúbrica y es lo bastante barato para ejecutarse en todos tus threads

**C)** Ejecutar Insights sobre la semana de tráfico para obtener recuentos exactos de cada modo de fallo

**D)** Esperar a que los clientes se quejen, ya que un fallo que nadie reporta no merece la pena detectarlo

**Respuesta: B** ✅

La primera semana es exactamente cuando quieres la red de seguridad: sin rúbrica que escribir, y lo bastante barato como para que la cobertura no se racione. Tu propio evaluador es mejor herramienta cuando ya sabes qué te importa, pero adivinar el modo de fallo y luego muestrear el 5 % significa perder la mayor parte de aquello en lo que te equivocaste. Insights está pensado para categorías abiertas y no para recuentos exactos.

### Escribir el nuestro: sentimiento

A LangSlice le importa el sentimiento del cliente, que es más estrecho que «¿salió algo mal?». De vuelta en **+ Evaluator**, la galería ofrece cuatro maneras de empezar.

| Opción | Cuándo usarla |
| --- | --- |
| **LangChain Tuned** | Los evaluadores gestionados que acabamos de ver |
| **Create from a template** | Un prompt de juez ya hecho, de los conjuntos de seguridad y calidad de LangSmith |
| **Attach an existing evaluator** | Reutilizar un juez ya construido en tu workspace |
| **Create from scratch** | Escribe el tuyo y elige después **LLM-as-a-Judge Evaluator** |

Crearemos un evaluador LLM-as-a-Judge desde cero. El nuestro se ejecuta sobre threads y no sobre trazas individuales, de modo que puede seguir el sentimiento a lo largo de toda una conversación.

Ponle un nombre al evaluador y escribe el prompt. Contiene una rúbrica, instrucciones, recordatorios y la ruta de la variable a la conversación.

```
You are an expert customer-experience evaluator assessing customer sentiment across multi-turn conversations with a pizza-ordering agent.

<Rubric>
Score 0 for negative sentiment when the customer's own language is negative:
- The customer expresses disbelief, annoyance, impatience, or anger ("what??", "that can't be right", "are you kidding me").
- The customer raises their voice, using capitals, repeated punctuation, or repeated objections.
- The customer insults or mocks the shop, or is sarcastic about it.
- The customer threatens to leave a review, tell other people, or take their business elsewhere.
- The customer signs off dismissively ("forget it", "I'm done", "I'll leave it").
- The emotional temperature of the customer's messages rises as the conversation continues.

Score 1 for positive sentiment when the customer's language stays pleasant, calm, or matter-of-fact:
- The customer is polite or friendly, or thanks the agent.
- The customer is brief, plain, or agreeable, with none of the negative markers above.
- The customer disagrees with or corrects the agent in plain, unemotional terms ("that's not right", "no"). Disagreement is not the same as displeasure.
- The customer goes along with what the agent suggests.
</Rubric>

<Instructions>
- Read the entire conversation.
- Evaluate the customer's sentiment, not the agent's tone.
- Judge the feeling the customer expresses, not whether the order was completed. Task success is tracked separately.
- Pay particular attention to how the emotional temperature changes across turns.
- Treat tool messages as context for understanding what caused the customer's reaction.
- Do not give a positive score merely because the agent remains polite.
- Select the score that best represents the customer's expressed sentiment, giving extra weight to their language near the end of the conversation.
- Briefly explain the score using specific evidence from the customer's messages.
</Instructions>

<Reminder>
- The most important signal is the words the customer chooses.
- Escalating phrases such as "what?", "are you kidding me?", or repeated objections indicate increasingly negative sentiment.
- Sarcasm counts as negative even though the individual words are positive.
- A polite agent response does not cancel out customer frustration.
- Absence of negative language is positive sentiment.
</Reminder>

<conversation>
{{{human_ai_pairs}}}⁠⁠
</conversation>
```

Recuerda los pecados capitales de los evaluadores LLM de los que hablamos en la Lección 2.1.

1. **Hacer el evaluador demasiado amplio.** El nuestro pregunta por el sentimiento del cliente y nada más, así que una puntuación baja apunta a algo concreto.
2. **Usar la escala de puntuación equivocada.** La nuestra es binaria, con ambas puntuaciones descritas en la rúbrica.
3. **No alinear nunca el evaluador con la revisión humana.** Esa la cubriremos en la siguiente lección.

#### Mapeo, puntuación y muestreo

Una variable escrita en el prompt con sintaxis mustache se vuelve pulsable, y el desplegable la enlaza con uno de tres campos del thread: `all_messages`, `human_ai_pairs` o `first_human_last_ai`. Usamos `human_ai_pairs`, para que el juez lea la conversación como turnos de cliente y agente sin el ruido de las llamadas a herramientas. **La salida de referencia queda sin mapear**, ya que el juez forma su opinión solo con la conversación.

Luego la **configuración de feedback**, que da forma a la puntuación:

* **Feedback key**: `sentiment`, única en todo el workspace
* **Descripción**: `Customer sentiment score as 1 (clearly positive) or 0 (negative)`
* **Tipo**: Boolean, que coincide con los dos resultados que describe la rúbrica

Por último, los ajustes que deciden cuándo se ejecuta. Mantén la **tasa de muestreo** al `100%`, porque queremos puntuar cada conversación entrante. También hay un filtro si solo quieres threads concretos. Pon la fuente en **Threads**, y en ajustes avanzados baja el **Thread Idle Time** a 2 minutos para que las puntuaciones lleguen poco después de que terminen los threads.

Luego **Save**, y **Apply Evaluator**.

**Pregunta:** Apuntamos el evaluador de sentimiento a threads en vez de a runs individuales. ¿Por qué importa esa decisión para este juez en concreto?

**A)** Los runs no pueden llevar claves de feedback, así que una puntuación no tiene dónde adjuntarse a un solo run

**B)** El feedback booleano solo está disponible en threads

**C)** Solo los threads se pueden enviar después a una cola de anotación

**D)** La rúbrica depende de cómo se mueve el sentimiento a lo largo de los turnos, y un run contiene un único intercambio

**Respuesta: D** ✅

El sentimiento pertenece a la conversación y no a un intercambio. Nuestra rúbrica pregunta si el cliente se frustró más a medida que avanzaba y pondera más los turnos finales, así que un juez que ve una petición y una respuesta no tiene forma de responderla. Las claves de feedback se adjuntan por igual a runs y threads, Boolean está disponible en ambos y las colas de anotación aceptan cualquiera de los dos.

### Automatizaciones

El evaluador ahora adjunta una puntuación a cada thread que llega. Por sí sola, esa puntuación queda aislada en el panel de feedback. Una **automatización** la lleva a un sitio útil.

Pulsa **+ New** y luego **New Automation**. Pregunta cuatro cosas:

* **Tipo de elemento**: **Threads**, ya que un thread es lo que puntuó nuestro evaluador
* **Filtro**: threads que tengan una puntuación `sentiment`, sin condición sobre la puntuación en sí
* **Tasa de muestreo**: `100` otra vez, para atrapar cada thread puntuado
* **Acción**: una de tres:

| Acción | Para qué sirve |
| --- | --- |
| **Add to Annotation Queue** | Enviar el elemento a una persona para revisión |
| **Add to Dataset** | Convertir el elemento en un caso de prueba permanente |
| **Trigger Webhooks** | Entregar el elemento a un servicio propio |

La nuestra es **Add to Annotation Queue**. Una cola de anotación reúne threads en un solo lugar para que una persona los recorra y puntúe cada uno a mano, lo que cubriremos en la siguiente lección. Llama a la nueva cola **sentiment-triage** y deja el resto de campos como están.

Observa que los threads puntuados como positivos y como negativos van a la cola. El juez es nuevo, y su comportamiento debe comprobarse en ambas direcciones antes de fiarnos de él.

### Llega el turno

Ambas comprobaciones están en marcha, así que démosles algo que mirar.

</> ejecuta este código

```
cd lca-langsmith-essentials/langgraph-agent/traces
uv run python upload_traces.py --input traces-2.json
```

El turno de comidas llega a `langslice-pizza-agent`. Todas las trazas se completaron, la tasa de error es cero, y la latencia y el gasto de tokens se ven como siempre.

Entonces llegan las puntuaciones de sentimiento y **sentiment-triage** empieza a llenarse. Algunos threads vuelven con 0, así que los clientes no están contentos. Uy.

### Resumen

* Que no haya errores demuestra que el agente **se ejecutó**. No demuestra que **se comportó bien**.
* **La evaluación online no tiene verdad de referencia**, porque los clientes eligen las entradas. Así que medimos lo que puede leerse de la propia conversación, empezando por el sentimiento.
* Hay tres maneras de preguntar, según quién escribe la pregunta: **evaluadores tuned** (LangChain), **evaluadores online** (tú) e **Insights** (las trazas). Un evaluador offline que ignora las salidas de referencia, como `ingredient_stock_evaluator`, también puede ejecutarse online como evaluador de código.
* **Los evaluadores tuned son la red de seguridad.** No hay nada que configurar, y atrapan modos de fallo en los que nadie pensó. Un evaluador escrito a mano mide la métrica que elegiste.
* El nuestro puntúa **threads y no runs**, sobre una clave Boolean llamada `sentiment`, con la salida de referencia sin mapear.
* Una **automatización** convierte una puntuación en una acción. La nuestra envía cada thread puntuado, positivo y negativo, a una cola de anotación.

### Referencias

* [Configurar evaluadores LangChain Tuned](https://docs.langchain.com/langsmith/tuned-evaluators)
* [Presentamos LangSmith Tuned Evaluators, empezando por Perceived Error](https://www.langchain.com/blog/introducing-langsmith-tuned-evaluators-starting-with-perceived-error)
* [Configurar evaluadores online LLM-as-a-judge](https://docs.langchain.com/langsmith/online-evaluations)
* [Configurar reglas de automatización](https://docs.langchain.com/langsmith/rules)

### Siguiente

Cada conversación del turno está en una cola con una puntuación de sentimiento adjunta. A continuación leemos las decisiones del evaluador en sentiment-triage y decidimos si su opinión coincide con la nuestra.

---

## Colas de anotación (Annotation Queues)

> En la página original hay un vídeo y una versión en texto; aquí se traduce la versión en texto. Las citas de conversaciones se dejan en inglés (son datos del ejemplo) con una glosa en español.

### Nuestra cola de anotación

El evaluador de sentimiento puntuó cada thread del turno de comidas, la automatización envió cada uno a **sentiment-triage**, y ahora hay diez conversaciones esperando allí.

Esas puntuaciones nos dicen que muchos clientes estaban descontentos. Nuestro siguiente paso es comprobar si el juicio del evaluador coincide con el nuestro.

Una **cola de anotación** es la bandeja de revisión humana. Aquí una persona decide si las puntuaciones de la máquina son exactas. Aborda el tercer pecado capital de la Lección 2.1: un juez que nunca se ha contrastado con etiquetas humanas no es una métrica de la que puedas fiarte.

También es la razón por la que la automatización nos envió positivos además de negativos. Si la cola solo contuviera los threads marcados, ocultaría los falsos positivos.

### Trabajar la cola

Abre **sentiment-triage** desde la sección **Annotation Queues** de la barra lateral.

Antes de anotar, ve a los ajustes de la cola y rellena las instrucciones y la clave de feedback.

Las instrucciones dan a los revisores un estándar escrito, para que dos personas que etiquetan el mismo thread tengan el mismo contexto. Las nuestras dicen:

> Score 1 if the customer's sentiment is positive or neutral, and 0 if they show frustration, repeat themselves, or leave with their problem unresolved.
> *(«Puntúa 1 si el sentimiento del cliente es positivo o neutro, y 0 si muestra frustración, se repite o se va con su problema sin resolver.»)*

**La etiqueta humana necesita su propia clave de feedback.** El juez LLM es dueño de `sentiment`, así que creamos `sentiment-human`, Boolean, para no sobrescribir sus puntuaciones.

Adelante: puntúa los 10 threads de la cola.

### Lo que dicen las etiquetas

La mayoría de las decisiones del juez se sostienen. Dos no coinciden con mi propio criterio, y ambas son falsos positivos.

El primero es Ray. Esta es toda su parte de la conversación después de que el agente rechazara su pedido:

> that's not right.
>
> no. just the pizzas.
> *(«eso no está bien.» / «no. solo las pizzas.»)*

Nunca usó palabras de enfado, y se fue sin su pizza. El juez leyó el tono plano y lo puntuó como positivo.

La segunda es Meera.

> oh! ok, no problem - add an order of garlic knots then and go ahead and place it
>
> hm, still? ok. I guess I'll just do pickup instead. thanks anyway.
> *(«¡oh! vale, sin problema: añade entonces una ración de nudos de ajo y haz el pedido» / «¿otra vez? vale. Supongo que mejor recojo yo. gracias de todos modos.»)*

Se mantuvo alegre todo el rato y añadió nudos de ajo cuando el agente se lo pidió. La rechazaron una segunda vez y se despidió con «thanks anyway». También puntuó positivo.

Las instrucciones de los revisores dicen que se puntúe 0 cuando un cliente se va **con su problema sin resolver**. El prompt del juez nunca menciona el resultado. Solo describe cómo suena la frustración, como una lista de frases, y Ray y Meera no usaron ninguna.

Así que añadiremos a nuestro prompt del evaluador una sección sobre el resultado. El evaluador ahora puntúa 0 cuando el problema queda sin resolver, cuando el agente pide al cliente que acepte una solución alternativa poco razonable o cuando el cliente renuncia a lo que vino a buscar.

**Antes**

```text
You are an expert customer-experience evaluator assessing customer sentiment across multi-turn conversations with a pizza-ordering agent.

<Rubric>
Score 0 for negative sentiment when the customer's own language is negative:
- The customer expresses disbelief, annoyance, impatience, or anger ("what??", "that can't be right", "are you kidding me").
- The customer raises their voice, using capitals, repeated punctuation, or repeated objections.
- The customer insults or mocks the shop, or is sarcastic about it.
- The customer threatens to leave a review, tell other people, or take their business elsewhere.
- The customer signs off dismissively ("forget it", "I'm done", "I'll leave it").
- The emotional temperature of the customer's messages rises as the conversation continues.

Score 1 for positive sentiment when the customer's language stays pleasant, calm, or matter-of-fact:
- The customer is polite or friendly, or thanks the agent.
- The customer is brief, plain, or agreeable, with none of the negative markers above.
- The customer disagrees with or corrects the agent in plain, unemotional terms ("that's not right", "no"). Disagreement is not the same as displeasure.
- The customer goes along with what the agent suggests.
</Rubric>

<Instructions>
- Read the entire conversation.
- Evaluate the customer's sentiment, not the agent's tone.
- Judge the feeling the customer expresses, not whether the order was completed. Task success is tracked separately.
- Pay particular attention to how the emotional temperature changes across turns.
- Treat tool messages as context for understanding what caused the customer's reaction.
- Do not give a positive score merely because the agent remains polite.
- Select the score that best represents the customer's expressed sentiment, giving extra weight to their language near the end of the conversation.
- Briefly explain the score using specific evidence from the customer's messages.
</Instructions>

<Reminder>
- The most important signal is the words the customer chooses.
- Escalating phrases such as "what?", "are you kidding me?", or repeated objections indicate increasingly negative sentiment.
- Sarcasm counts as negative even though the individual words are positive.
- A polite agent response does not cancel out customer frustration.
- Absence of negative language is positive sentiment.
</Reminder>

<conversation>
{{{human_ai_pairs}}}
</conversation>
```

**Después**

```text
You are an expert customer-experience evaluator assessing customer sentiment across multi-turn conversations with a pizza-ordering agent.

<Rubric>
Score 0 for negative sentiment when the customer's own language is negative:
- The customer expresses disbelief, annoyance, impatience, or anger ("what??", "that can't be right", "are you kidding me").
- The customer raises their voice, using capitals, repeated punctuation, or repeated objections.
- The customer insults or mocks the shop, or is sarcastic about it.
- The customer threatens to leave a review, tell other people, or take their business elsewhere.
- The customer signs off dismissively ("forget it", "I'm done", "I'll leave it").
- The emotional temperature of the customer's messages rises as the conversation continues.

Also score 0 on outcome, whatever the tone:
- The customer's problem remains unresolved at the end of the conversation.
- The agent asks the customer to accept an unreasonable workaround, or to buy something they did not want, in order to get what they asked for.
- The customer gives up on their original request, or settles for something lesser than what they came for.

Score 1 for positive sentiment only when the customer's language stays pleasant, calm, or matter-of-fact AND they got what they came for:
- The customer is polite or friendly, or thanks the agent.
- The customer is brief, plain, or agreeable, with none of the negative markers above.
- The customer goes along with what the agent suggests.

Do not score 0 merely because:
- The agent uses tools or asks necessary clarification questions.
- The customer uses brief or informal language without showing frustration.

Flat affect is not a positive score. A customer who writes only "that's not right." and "no. just the pizzas." and leaves without an order scores 0, because brevity with an unresolved order is still a bad experience. A customer who stays cheerful, complies with an upsell, is refused a second time, and signs off with "thanks anyway" scores 0 for the same reason.
</Rubric>

<Instructions>
- Read the entire conversation.
- Evaluate the customer's sentiment, not the agent's tone.
- Consider whether the customer's request was successfully resolved. An unresolved order is a bad experience however politely it ends.
- Pay particular attention to how sentiment changes across turns.
- Treat tool messages as context for understanding what caused the customer's reaction.
- Do not give a positive score merely because the agent remains polite.
- Select the score that best represents the customer's overall experience, giving extra weight to their sentiment near the end of the conversation.
- Briefly explain the score using specific evidence from the customer's messages.
</Instructions>

<Reminder>
- The most important signal is the customer's language throughout the full conversation.
- Escalating phrases such as "what?", "are you kidding me?", or repeated objections indicate increasingly negative sentiment.
- Sarcasm counts as negative even though the individual words are positive.
- A polite agent response does not cancel out customer frustration.
- Absence of negative language is not evidence of a good experience.
</Reminder>

<conversation>
{{{human_ai_pairs}}}
</conversation>
```

Con una pasada de revisión sobre diez conversaciones, pudimos encontrar una laguna.

### Leer un thread confirmado como negativo

El etiquetado está hecho, así que podemos pasar a la otra pregunta: ¿por qué estaban molestas tantas de estas personas?

Este es uno de los negativos confirmados, el de Owen, completo (se deja en inglés, tal cual el dato del ejemplo):

> **Sal:** Welcome to LangSlice! I'm Sal, and I can help you build an order or answer anything about the shop, hours, delivery, what's on the menu. What are you in the mood for?
>
> **Owen:** delivery to 60 Metropolitan Ave, name's Owen
>
> **Sal:** All set, Owen. I opened a delivery order to 60 Metropolitan Ave. Your order number is LS-1041. Current total is $3.99 (delivery fee applied). What would you like to add first, a specialty pizza or a custom pizza?
>
> **Owen:** two large hand tossed pepperonis
>
> **Sal:** Nice, two large hand-tossed pepperoni pizzas are on the way.  
> Details:  
> Crust: hand tossed  
> Toppings: pepperoni (mozzarella is included by default)  
> Quantity: 2 pizzas  
> Subtotal: $43.00  
> Delivery: $0 (waived since over $35)  
> Tax: $3.82  
> Total: $46.82  
> Order: LS-1041, delivery to 60 Metropolitan Ave
>
> Would you like to add sides, drinks, or another pizza?
>
> **Owen:** place it
>
> **Sal:** Thanks, Owen. The delivery order couldn't be placed because it's under our $25 delivery minimum. It's $25.00 short. Would you like me to add something to reach the minimum? For example, I can add a side (garlic knots, salad, etc.) or another pizza. What would you like to add?
>
> **Owen:** fine - add a caesar salad if that's what it takes, then place it
>
> **Sal:** Sorry, Owen, delivery minimum isn't met yet. The current order subtotal is under $25, so I can't place it right now. I can add something to push it over the threshold, or you can switch to pickup with no minimum. Would you like me to add a garlic knots, another pizza, or a drink to reach the $25 minimum?
>
> **Owen:** you have got to be kidding me. I added what you asked and it still says no. I'm not buying a fourth thing, just deliver my pizzas.
>
> **Sal:** I'm with you, I just tried it again and it came back the same: still $17.00 short of the $25 minimum, even with the salad on there. Two large pepperonis and a caesar salad should clear that easily, so this looks like a glitch, and I can't force it through from here. I can switch LS-1041 to pickup so you get the pizzas today, or I can get the shop on it so someone can push the delivery through manually. Which would you rather?

*(Resumen: dos pizzas grandes con un subtotal de 43,00 $, y el agente dice que el pedido está a 25,00 $ del mínimo de 25,00 $.)*

Dos pizzas grandes con un subtotal de 43,00 $, y el agente dice que al pedido le faltan 25,00 $ para un mínimo de 25,00 $. El agente ve la contradicción y no tiene ni idea de qué hay detrás.

Expande las llamadas a herramientas, y el árbol de runs pone ambos números en líneas adyacentes:

| Llamada a herramienta | Qué devolvió |
| --- | --- |
| `add_pizza_to_order` | `order.subtotal: 43.00` |
| `confirm_order` | `order_subtotal: 0.0`, `short_by: 25.0` |

Dos números distintos para el mismo pedido, con segundos de diferencia.

Owen añade entonces una ensalada César para superar un mínimo que ya había superado, y el siguiente `confirm_order` vuelve con `order_subtotal: 8.00`, por eso Sal le dice que le faltan 17,00 $.

La ensalada César costaba 8 dólares. La herramienta suma solo los complementos y nada más, así que las pizzas nunca cuentan para el subtotal.

**`BUGS.md`** en el repo del curso tiene el desarrollo completo, incluida la corrección.

### Comprobar el trabajo con LangSmith Chat

Otra manera de encontrar el bug es **LangSmith Chat**. Pulsa el icono de abajo a la izquierda. Con el thread abierto, pregunta:

> What went wrong in this conversation?
> *(«¿Qué salió mal en esta conversación?»)*

Lee el thread, llamadas a herramientas incluidas, y describe el mecanismo: el mínimo de reparto se está midiendo contra los complementos y no contra el pedido entero. Luego ofrece buscar fallos similares en otras trazas, o construir un evaluador, un dataset o una cola para seguir el bug.

Chat te acompaña también por el resto de LangSmith, acotado a la página en la que estés. En un proyecto, explora y filtra runs por ti. En un thread, lee la conversación y responde preguntas sobre ella. También funciona dentro de la cola de anotación y del constructor de evaluadores, así que puede ayudarte a decidir sobre un elemento o a refinar un juez.

### Resumen

* Una **cola de anotación** es una bandeja de revisión. Una persona abre cada thread, registra un juicio en un formulario y pasa al siguiente.
* La revisión humana es cómo evitas el tercer pecado capital de la Lección 2.1. Mientras un juez es nuevo, envía positivos junto con negativos.
* La etiqueta humana tiene su propia clave de feedback, `sentiment-human`.
* **Etiqueta todo primero, investiga después.**
* Nuestro juez acertó ocho de diez. Los dos fallos fueron falsos positivos, un cliente seco y uno alegre, cada uno leído como satisfecho porque la rúbrica describía cómo suena la frustración y nunca preguntaba si el cliente consiguió su pedido.
* Esa laguna nos devolvió al juez, donde **reescribimos la rúbrica para puntuar el resultado además del tono**. Un cliente que se va sin lo que vino a buscar puntúa ahora 0 por muy amablemente que se despida.
* El bug: **el mínimo de reparto se mide solo contra los complementos.** 43,00 $ de pizza en el pedido, y `order_subtotal: 0.0`.
* **LangSmith Chat** describe el mismo mecanismo a partir de una pregunta sobre el thread, y luego ofrece buscar fallos similares o convertir el bug en un evaluador, un dataset o una cola.

### Referencias

* [Usar colas de anotación](https://docs.langchain.com/langsmith/annotation-queues)
* [Mejora tu evaluador LLM-as-a-judge con feedback humano](https://docs.langchain.com/langsmith/improve-judge-evaluator-feedback)
* [LangSmith Chat](https://docs.langchain.com/langsmith/chat)

### Siguiente

Sabemos cuál es el bug, y sabemos que afectó a las diez conversaciones que etiquetamos. Lo que no sabemos es cuánto del turno entero explica, ni de qué más estaba descontenta la gente que nuestra rúbrica nunca pensó en preguntar. A continuación apuntamos **Insights** a las trazas y dejamos que afloren sus propias categorías.

---

## Insights

> En la página original hay un vídeo y una versión en texto; aquí se traduce la versión en texto.

### ¿Qué más podemos aprender?

En la lección anterior etiquetamos la cola, abrimos un par de negativos confirmados y encontramos el bug que había debajo. `confirm_order` mide el mínimo de reparto contra los complementos e ignora las pizzas.

Hemos visto ese bug en 10 threads, y sabemos que los clientes se están frustrando. ¿Qué más podemos aprender?

Todas las herramientas hasta ahora necesitaban que supiéramos qué estábamos buscando.

### La tercera manera de preguntar

La Lección 4.1 planteó tres maneras de hacer una pregunta a producción. Hemos usado dos. Ahora damos un paso atrás y ampliamos la búsqueda con Insights.

|  | La pregunta que responde |
| --- | --- |
| **Evaluadores tuned** | ¿Salió algo mal en esta conversación, en absoluto? |
| **Otros evaluadores online** | ¿Estaba descontento este cliente? |
| **Insights** | ¿Por qué están molestos los clientes? |

Los evaluadores e Insights no son funcionalidades que compitan. Ambos extraen señal de las trazas, y lo que los separa es la forma de la pregunta.

Una pregunta que puedes escribir como una puntuación, como *¿es negativo este sentimiento?*, pertenece a un evaluador. Ya sabes lo que buscas, así que se ejecuta en cada thread según llega, bajo una clave de feedback sobre la que puedes filtrar, alertar y hacer gráficos.

Insights pregunta por categorías que todavía no conoces, como *¿de qué hablan las personas cuando están molestas?* No hay rúbrica ni umbral, porque le pides a las trazas que nombren las categorías por ti.

**Insights es un categorizador.** Agrupa conversaciones de texto libre en temas. Cuando necesitas un número exacto sobre una condición precisa, eso es un evaluador más un panel, que es la siguiente lección.

Insights funciona en el plan Plus y superiores, tenlo en cuenta si lo sigues.

### Ejecutar un trabajo (job)

Abre `langslice-pizza-agent`, pulsa **Insights** y elige **+Insight**.

Hay dos maneras de configurar un informe. **Manual** te permite especificar los modelos, seleccionar los runs, añadir categorías elegidas de antemano, escribir el prompt del resumen y definir atributos a extraer por traza.

Trabajaremos el flujo **Auto**, que construye la configuración a partir de tres preguntas en lenguaje llano.

| La pregunta | Qué ponemos |
| --- | --- |
| **¿Qué te gustaría aprender sobre este agente?** | *How are customers engaging with the agent?* («¿Cómo interactúan los clientes con el agente?») |
| **¿Qué hace el agente de este proyecto de trazado?** | *It's a customer-facing ordering agent for the LangSlice pizzeria, and it answers questions about the shop and takes orders.* |
| **¿Cómo están estructuradas las trazas de este proyecto?** | Se deja en blanco |

La primera respuesta se mantiene abierta a propósito. Podríamos haber nombrado el mínimo de reparto, y el trabajo nos habría devuelto justo lo que ya sabíamos.

La tercera pregunta es opcional. Respóndela cuando haya algo en la estructura de tus trazas que el trabajo deba saber, como un campo interesante enterrado a tres niveles de profundidad.

Luego pulsa **Run Job**. Los informes se ejecutan en segundo plano y pueden tardar hasta 30 minutos.

### Leer el informe

El informe terminado se abre en un **resumen ejecutivo**: los patrones que encontró, cada uno con el porcentaje de trazas muestreadas que cubre, y referencias pulsables a las trazas que hay detrás. Debajo están las categorías de nivel superior con barras de distribución.

**Primero, el problema del reparto.** Las quejas por el mínimo de reparto caen en una categoría, y el porcentaje a su lado nos dice cuántas trazas están afectadas. Esa es la pregunta que la revisión manual no podía responder.

*[Imagen: categorías del informe de Insights con barras de distribución: Delivery Validation Failures 45,5 %, Smooth Pickup Confirmations 45,5 % y Pickup Menu Substitutions 9,1 %.]*

**Luego, todo lo demás.** Nuestra pregunta era sobre interacción y no sobre fallos, así que el informe cubre todo el turno. El sentimiento solo saca a la luz a los clientes que se molestaron lo bastante como para que el juez lo notara. Mucha gente tuvo una conversación perfectamente agradable y aun así nos dijo algo útil: qué pizzas piden, qué complementos añaden y qué peticiones aún no soportamos.

Ten en cuenta que este informe cubre todo el lote de threads, no solo los de la hora punta de comidas.

**Pregunta:** Quieres saber exactamente cuántas conversaciones de la semana pasada terminaron sin un pedido confirmado. ¿Qué herramienta está hecha para eso?

**A)** Insights, ya que muestrea trazas e informa de un porcentaje por categoría

**B)** Un evaluador que puntúe cada thread según esa condición, representado en un panel

**C)** Una cola de anotación, revisando cada thread a mano

**D)** Un evaluador tuned, que devuelve verdadero o falso en cada thread

**Respuesta: B** ✅

Terminar sin un pedido confirmado es una condición precisa y comprobable, así que pertenece a un evaluador con una clave de feedback que puedas graficar y sobre la que alertar. Insights agrupa trazas en categorías, lo que lo hace el instrumento equivocado para un recuento exacto. Un evaluador tuned responde una pregunta mucho más amplia, y la revisión manual no escala a una semana de tráfico.

### De una categoría a un dataset

Cualquier categoría o subcategoría puede enviarse directamente a un **dataset** o a una **cola de anotación**.

Un flujo típico: Insights encuentra la categoría, la categoría se convierte en un dataset, el dataset recibe un evaluador y el evaluador vuelve online como puntuador de producción.

### Resumen

* Unos pocos threads malos son una anécdota. **Insights te dice lo grande que es el problema.**
* **Los evaluadores e Insights se reparten según la forma de la pregunta.** Una pregunta que puedes escribir como puntuación es un evaluador. Una pregunta abierta sobre qué hay en tu tráfico es Insights.
* Insights **agrupa, no cuenta.** Los números exactos sobre una condición precisa pertenecen a un evaluador más un panel.
* El flujo **Auto** construye la configuración a partir de tres respuestas, y la primera debe mantenerse abierta, porque un trabajo dirigido a un bug que ya conoces devuelve el bug que ya conoces.
* Un informe hace dos trabajos. **Dimensiona el fallo** que encontramos a mano y nombra las **categorías para las que nadie escribió una rúbrica.**
* Una categoría puede enviarse a un **dataset** o a una **cola de anotación**, que es donde el bucle empieza a cerrarse.

### Referencias

* [Descubrir errores y patrones de uso con Insights](https://docs.langchain.com/langsmith/insights)
* [Configuraciones de modelo: los modelos de análisis y resumen que usa un trabajo de Insights](https://docs.langchain.com/langsmith/model-configurations)

### Siguiente

Todo lo que hemos encontrado hasta ahora ocurrió porque fuimos a buscarlo. Abrimos la cola y ejecutamos el trabajo. A continuación exploramos los **paneles (dashboards)** y las **alertas**, para recibir avisos sobre la marcha.

---

## Paneles (Dashboards)

> En la página original hay un vídeo y una versión en texto; aquí se traduce la versión en texto.

### Paneles y alertas

Todo lo que hemos encontrado hasta ahora ocurrió porque fuimos a buscarlo. Abrimos la cola, leímos los threads y ejecutamos el trabajo de Insights. El bug que encontramos en los pedidos del turno de comidas habría pasado inadvertido si no hubiéramos pensado en mirar.

Los paneles son una forma de monitorización en producción en la que el comportamiento agregado del sistema se grafica a lo largo del tiempo. Una alerta te avisa cuando ese comportamiento cruza una línea que configuras.

### Lo que ya tienes

Todo proyecto de trazado ya viene con un panel. En `langslice-pizza-agent`, es el botón **Dashboard** arriba a la derecha. Tiene seis pestañas:

| Pestaña | Qué muestra |
| --- | --- |
| **Traces** | Recuento, latencia y tasas de error |
| **LLM Calls** | Recuento y latencia de los runs de tipo `llm` |
| **Cost & Tokens** | Totales y cifras por traza, desglosados por tipo de token |
| **Tools** | Recuento, tasa de error y latencia de las cinco herramientas más usadas |
| **Run Types** | Recuento, tasa de error y latencia de los hijos directos del run raíz, de nuevo limitado a cinco |
| **Feedback Scores** | Agregados de las cinco claves de feedback más frecuentes, promediados para puntuaciones numéricas y contados para las categóricas |

Hay un control **Group by** arriba que divide cada gráfico por una etiqueta de run o un campo de metadatos. Deja en paz **Tools** y **Run Types**, ya que esas se agrupan solas.

### Un gráfico para nuestra métrica

Además de este panel predefinido, puedes crear paneles personalizados con las métricas que quieras.

Ve a **Monitoring** en la barra lateral izquierda y pulsa **+Dashboard**. Un panel nuevo pide un nombre y una descripción, y una aplicación de despliegue opcional.

Ahora los gráficos. Hay plantillas para las formas habituales, como la tasa de error en el tiempo, el volumen de ejecuciones y el uso de tokens. También puedes especificar tu propia métrica, que es lo que haremos aquí:

* **Origen de datos**: `langslice-pizza-agent`
* **Métrica**: **Feedback score**, con la clave `sentiment` agregada como **Average**
* **Visualización**: **Line**

También puedes fijar el rango de tiempo arriba. Ajústalo para que el turno de comidas quede en cuadro y pulsa **Create**.

Una caída en esta línea indicaría un mal turno.

### Alertas

También podemos configurar alertas para que nos avisen cuando algo cambie. Las alertas se configuran por proyecto. En **Monitoring**, pulsa el icono **Alerts** arriba a la derecha.

Hay cinco métricas disponibles: **Run Count**, **Cost**, **Errors**, **Feedback Score** y **Latency**. Elegiremos **Feedback Score**, y nuestra clave es `sentiment`.

Ahora especificamos la condición de la alerta:

| Campo | Qué ponemos |
| --- | --- |
| **Aggregation Method** | Average |
| **Comparison Operator** y **Threshold Value** | Por debajo de `0.8` |
| **Aggregation Window** | 5 minutos |

Para la notificación de la alerta podemos elegir entre **Slack**, **PagerDuty**, **Dynatrace** u otro **Webhook**. La **Alert Preview** de la derecha muestra la métrica frente a datos históricos, para que veas con qué frecuencia habría saltado la regla antes de guardarla.

**Es probable que nuestro lote subido no la dispare.** Una alerta evalúa su métrica sobre una ventana en vivo de tráfico entrante, y nuestro turno llegó como una única subida retroactiva. Usa **Send Test Notification** para confirmar el cableado en su lugar.

Para verla saltar con tráfico real, sube de nuevo el lote `traces/traces-2.json`.

### Resumen

* Todo proyecto tiene un **panel predefinido**, y la mayor parte informa de si el agente **se ejecutó**.
* La sección **Feedback Scores** solo dice algo sobre el comportamiento porque hay un evaluador adjunto.
* Un **gráfico personalizado** sobre la métrica **Feedback score**, promediada sobre una clave Boolean, te da una tasa sin que intervenga ningún ajuste de tasa.
* `sentiment` puntúa 1 para un cliente contento, así que la línea **cae** cuando las cosas van mal. Comprueba esa dirección antes de fijar un umbral, ya que el nuestro es un suelo en `0.8` y no un techo.
* Una **alerta** sobre Feedback Score vigila la métrica en una ventana de tiempo y notifica a Slack, PagerDuty, Dynatrace o un webhook.
* La regla se previsualiza contra el historial antes de guardar, y **Send Test Notification** comprueba el cableado, ya que un lote retroactivo no activará una ventana en vivo.

### Referencias

* [Paneles](https://docs.langchain.com/langsmith/dashboards)
* [Configurar alertas](https://docs.langchain.com/langsmith/alerts)
* [Notificaciones webhook para alertas](https://docs.langchain.com/langsmith/alerts-webhook)

### Siguiente

Con esto termina la etapa Monitor. Un evaluador puntuó el turno, una automatización lo encaminó, la revisión humana lo confirmó, Insights lo dimensionó, y ahora un panel y una alerta lo vigilan. Lo siguiente es cerrar el bucle, donde el bug del mínimo de reparto se convierte en un dataset, un evaluador y una corrección lanzada.

---

## Capstone · Monitorización en producción

> La página original tiene dos pestañas: «The Exercise» y «Answer Key». Aquí van ambas. **⚠️ Aviso de spoiler:** la solución revela la configuración de monitorización.

### El ejercicio

#### Dónde continúa esto

El Módulo 2 borró el artículo `gluten-free-crust` y midió la corrección contra tu dataset. Ahora esa corrección se ha lanzado. A medida que más clientes empiezan a usar el agente, la dirección de LangSlice quiere asegurarse de que el bug no reaparezca en producción.

#### El ejercicio

1. Adjunta a tu proyecto el evaluador de fundamentación (*grounding*) de la Lección 2.3 como evaluador online
2. Configura una alerta para cuando su puntuación media caiga por debajo de un umbral
3. Sube el lote de abajo y lee la puntuación que vuelve

Has terminado cuando el lote puntúe 0,95 o más.

#### Preparación

Configura primero el evaluador y la alerta. Un evaluador online solo puntúa las trazas que llegan después de que empiece a ejecutarse. Luego sube el último lote de trazas.

</> ejecuta este código

```
cd lca-langsmith-essentials/langgraph-agent/traces
uv run python upload_traces.py --input traces-4.json
```

Este lote consta de unos 50 threads grabados del agente tras la corrección.

#### Cómo abordarlo

Puedes reutilizar tu(s) evaluador(es) de la Lección 2.3. Sin embargo, ten presente que en producción **no hay salidas de referencia**.

---

### Solución (Answer Key)

**⚠️ Aviso de spoiler.** Esta pestaña revela la configuración de monitorización.

#### El evaluador

Usa el evaluador LLM como juez de la Lección 2.3. La rúbrica, las instrucciones y los recordatorios se mantienen tal cual. En lugar de `input` y `output`, usaremos `human_ai_pairs` para capturar la conversación entera.

```
<conversation>
{{{human_ai_pairs}}}
</conversation>
```

Define los campos del evaluador:

| Campo | Qué ponemos |
| --- | --- |
| **Feedback key** | `correctness` |
| **Tipo** | Boolean |
| **Fuente** | Threads |
| **Thread Idle Time** | 2 minutos |
| **Tasa de muestreo** | `100%` |

#### La alerta

En **Monitoring**, pulsa el icono **Alerts**.

| Campo | Qué ponemos |
| --- | --- |
| **Métrica** | Feedback Score, sobre `correctness` |
| **Aggregation Method** | Average |
| **Comparison Operator** y **Threshold Value** | Por debajo de `0.95` |
| **Aggregation Window** | 5 minutos |

#### Lo que deberías ver

Una media de 0,95 o más, es decir, como mucho dos ceros de 50. La alerta debería quedarse callada.

El lote está corregido, así que una tasa menor apunta al evaluador. Comprueba la tasa de muestreo y luego lee los threads fallidos. Un fallo común es un juez demasiado estricto con la redacción que puntúa como fallos respuestas correctas.

#### Enfoques equivocados

**Subir antes de guardar el evaluador.** El lote llega sin puntuar. Vuelve a ejecutar la subida.

**Reutilizar el juez de sentimiento de la Lección 4.1.** Una respuesta falsa pero segura puntúa 1 ahí.

### Referencias

* [Configurar evaluadores online LLM-as-a-judge](https://docs.langchain.com/langsmith/online-evaluations)
* [Definir un evaluador de código](https://docs.langchain.com/langsmith/code-evaluator-sdk)
* [Configurar alertas](https://docs.langchain.com/langsmith/alerts)

### ¡Hecho!

¡Completaste el capstone! 🥳

Identificaste un problema usando las trazas en el Módulo 1, lo reparaste y mediste en el Módulo 2, y ahora se puntúa cada pregunta sobre gluten que llega. ¡Buen trabajo!

---

## Checklist

- [ ] Sin errores no significa buen comportamiento; la evaluación online no tiene verdad de referencia.
- [ ] Tres formas de preguntar a producción: evaluadores tuned (LangChain), evaluadores online (tú), Insights (las trazas).
- [ ] Evaluador de sentimiento sobre *threads*, binario; automatización que envía positivos y negativos a una cola.
- [ ] La revisión humana descubrió una laguna del juez (resultado vs tono) → se reescribe la rúbrica.
- [ ] Insights agrupa; los números exactos son de un evaluador + panel; alertas sobre Feedback Score.


## Siguiente

Módulo 5 · Cerrar el bucle.

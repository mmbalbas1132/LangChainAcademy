# Módulo 4 · Recogida de feedback humano

> **Curso:** Introduction to Agent Observability & Evaluations (antes "Introduction to LangSmith") · LangChain Academy
> **Fuentes:** vídeos de las lecciones (transcripciones oficiales `Course-Transcripts.txt`), texto "Getting Set Up" y repositorio `langchain-ai/intro-to-langsmith`. Página: https://academy.langchain.com/courses/intro-to-langsmith
> **Nota de fidelidad:** el código es el de los notebooks del repositorio, **sin modificar** (solo celdas de código). Los notebooks son plantillas para completar en clase: contienen comentarios `# TODO` y celdas que el vídeo rellena (p. ej. pegar el fragmento de la interfaz), y se muestran tal cual están en el repo. Los resúmenes salen de las transcripciones y del código; las transcripciones están traducidas. Los vídeos «Course Overview», «LangSmith Background», «Getting Set Up (Video Guide)» y las «Module N Introduction» no tienen transcripción propia en el archivo oficial, salvo la guía de configuración (Módulo 0), que sí; las lecciones **sin notebook** en el repo (Analyzing Results, Polly, Annotation Queues, Automations, Monitoring, Dashboards) son solo interfaz de LangSmith y aquí solo hay resumen + transcripción.

## Índice

| Lección | Notebook |
|---|---|
| L1 · User Feedback | `publishing_feedback.ipynb` |
| L2 · Annotation Queues | — (solo interfaz) |

## L1 · User Feedback

**Ideas clave**
- Feedback categórico (`value`) o continuo (`score`) asociado a una etiqueta (clave) compartida en el espacio de trabajo.
- Se puede crear en la interfaz o con `client.create_feedback`; con `run_id` pregenerado vía `langsmith_extra`; y con tokens prefirmados si no puedes exponer claves.

### Código del notebook (`notebooks/module_4/publishing_feedback.ipynb`)

```python
# You can set them inline
import os
os.environ["LANGSMITH_API_KEY"] = ""
os.environ["LANGSMITH_TRACING"] = "true"
os.environ["LANGSMITH_PROJECT"] = "langsmith-academy"
```

```python
# Or you can use a .env file
from dotenv import load_dotenv
load_dotenv(dotenv_path="../../.env", override=True)
```

```python
run_id = ""
```

```python
from langsmith import Client

client = Client()

client.create_feedback(
  run_id,
  key="sample-continuous",
  score=7.0,
  comment="This is a sample piece of continuous feedback",
)
```

```python
from langsmith import Client

client = Client()

client.create_feedback(
  run_id,
  key="sample-categorical",
  value="no",
  comment="This is a sample piece of categorical feedback",
)
```

```python
import uuid

pre_defined_run_id = uuid.uuid4()
pre_defined_run_id
```

```python
from langsmith import traceable

@traceable
def foo():
    return "This is a sample Run!"
```

```python
foo(langsmith_extra={"run_id": pre_defined_run_id})
```

```python
from langsmith import Client

client = Client()

client.create_feedback(pre_defined_run_id, "user_feedback", score=1)
```

```python
pre_signed_url_id = uuid.uuid4()
pre_signed_url_id
```

```python
pre_signed_url = client.create_presigned_feedback_token(pre_signed_url_id, "user_presigned_feedback")

print(pre_signed_url)
```

```python
foo(langsmith_extra={"run_id": pre_signed_url_id})
```

```python
import requests

url_with_score = f"{pre_signed_url.url}?score=1"

response = requests.get(url_with_score)

if response.status_code >= 200 and response.status_code < 300:
    print("Feedback submitted successfully!")
else:
    print("Feedback submission failed!")
```

<details>
<summary>📝 Transcripción del vídeo (traducida al español) — pulsa para desplegar</summary>

> Traducción de la transcripción oficial del curso (`Course-Transcripts.txt`). Se han quitado las marcas de tiempo, corregido errores evidentes de reconocimiento automático y omitido los pasajes tachados con `~` (restos de edición del propio archivo).

**Nick:** En este vídeo hablaremos del *feedback* en LangSmith. El feedback es un tema muy grande en LangSmith. Primero introduciremos qué es el feedback y qué forma toma, y luego veremos más de cerca el **feedback de usuario**, que es el que recibimos de los usuarios finales de nuestras aplicaciones.

El feedback es muy importante porque te permite entender cómo experimentan tus usuarios tu aplicación y si creen que realmente rinde según el estándar. Como mencionamos antes en este curso, el feedback es un concepto que vive a nivel de run. LangSmith hace muy fácil recoger feedback para estos runs y verlo en el contexto del run. También puedes filtrar por distintas puntuaciones de feedback para ver un subconjunto concreto de tus runs.

LangSmith soporta dos tipos principales de feedback: **categórico** y **continuo**. El feedback categórico suele ser cualquier cosa que sea una de muchas categorías, por ejemplo al clasificar un rasgo en uno de varios grupos. El feedback continuo suele corresponder a algún tipo de puntuación numérica: hay un rango, un mínimo y un máximo, y la puntuación real cae en ese rango.

Veamos un ejemplo concreto de feedback categórico. El feedback se representa como un diccionario. Tienes una clave (`key`), que es el nombre del campo de feedback, en nuestro caso `is_correct`. Para el feedback categórico tenemos un valor (`value`) que corresponde normalmente a la cadena que representa esa categoría, aunque podría ser de otro tipo. En nuestro caso el valor es «yes», pero podría ser «no», o las cadenas «succeeded» o «failed». Para el feedback continuo tendremos la misma clave, el nombre del campo de feedback, y una puntuación numérica (`score`).

Todo el feedback en LangSmith está asociado a una **etiqueta de feedback** (*feedback tag*); es la clave de la que hablábamos. Las etiquetas de feedback se comparten en un espacio de trabajo, lo que significa que varios usuarios de distintos proyectos de tu espacio de trabajo pueden reutilizarlas. Mostraremos cómo crear y gestionar estas etiquetas en la interfaz.

Con estos conceptos en mente, veamos primero dónde encontrar el feedback de un run. En la vista de mi proyecto, entremos en la última traza y expandamos el árbol de runs. Vemos que hay un panel de feedback. Ten en cuenta que, al ser un árbol de runs, cualquier feedback a este nivel superior estará en el run raíz, es decir, a nivel de traza. También puedes crear feedback en los runs individuales dentro de ese árbol. Hagámoslo. Entro en mi run `generate_response`. Veo que ya tengo algunas recomendaciones de etiquetas: estos botones permiten añadir rápidamente etiquetas usadas recientemente. Si empiezas de cero, quizá solo veas el botón *Add feedback*. Pulsémoslo. Estas son todas las etiquetas a las que tenemos acceso en nuestro espacio de trabajo. Seleccionemos la etiqueta `is_concise` y démosle una puntuación de concisión de, digamos, tres. Refrescamos y vemos que la etiqueta y la puntuación aparecen. Añadamos otra etiqueta, esta vez similitud (*similarity*), con puntuación uno, y refrescamos.

También podemos crear etiquetas nuevas, y cualquier etiqueta que creemos aquí será accesible a todo el espacio de trabajo. Al crear una etiqueta nueva puedo elegir el tipo —libre (*freeform*), continuo o categórico— y especificar algunos campos para ese tipo. Pero por ahora usemos lo que tenemos.

Además de dar feedback mediante estas etiquetas, también podemos añadir comentarios o notas independientes. Pulsa los tres puntos para mostrar más acciones y haz clic en el icono del lápiz, y escribe la nota. Veamos más de cerca el panel de feedback. Todo este feedback es para nuestro run `generate_response`. Vemos que la fuente (*source*) de cada campo es *User*, lo que significa que hemos generado este feedback a través de la interfaz. También vemos las distintas claves y puntuaciones. Y al añadir la nota, se añadió un comentario. Si vuelvo a la traza de nivel superior, no veríamos ningún feedback porque no hay feedback en el run raíz.

Veamos ahora dónde gestionar toda nuestra lista de etiquetas de feedback: vamos a *Settings* y a la pestaña *Feedback tags*. Aquí veo todas las etiquetas de mi espacio de trabajo y también puedo crear nuevas, aunque, como vimos, también se puede hacer en línea cuando las necesitemos.

Hasta ahora hemos hablado de añadir feedback directamente a trazas y runs desde la interfaz, y de dónde ver las puntuaciones en el panel de feedback. Ahora veamos cómo añadir feedback **programáticamente**. Necesitamos un ID de run, así que copiemos el ID de run de nuestra última traza, en concreto del run `retrieve_documents`. Vamos a nuestro notebook llamado *publishing feedback* e importamos las variables de entorno. Cuando das feedback programáticamente con el SDK necesitas conocer el ID del run, así que lo pegamos. Podemos crear feedback con el cliente de LangSmith, concretamente con la función `create_feedback`, que toma un ID de run, una clave y una puntuación o valor. También pasamos un comentario opcional sobre este feedback. Ejecutamos la celda y creamos feedback continuo sobre este run.

Veamos en LangSmith: el feedback ha aparecido y, crucialmente, la fuente es *API*. Esto significa que el feedback se creó programáticamente a través del SDK. Nuestra clave es `sample-continuous`, la puntuación es siete y vemos también el comentario. Volvamos y creemos feedback categórico. Esta vez la clave se llama `sample-categorical` y el valor es una cadena que dice «No». Vemos ese segundo feedback: la fuente también es API, pero esta vez tenemos un valor y ninguna puntuación, porque es feedback categórico.

Como decía, necesitamos el ID del run para dar feedback. El flujo que acabamos de recorrer, copiar el ID del run de la interfaz y luego actualizar el feedback, fue muy manual y no escala. ¿Cómo añadir feedback totalmente programáticamente? Podemos **pregenerar un ID de run**. Un caso de uso: tienes una aplicación front-end encargada de llamar a tu servicio back-end, que invoca tu aplicación LLM y crea tu traza. Digamos que hay un botón en el front-end que permite al usuario dar feedback justo después de ejecutar la aplicación. Para dar ese feedback necesitas tener el ID del run. Así que importamos la biblioteca `uuid` y generamos un ID de run predefinido. Esta es una función de ejemplo decorada con `@traceable`. Al ejecutarla pasamos un parámetro extra llamado `langsmith_extra`, un diccionario donde, para la clave `run_id`, pasamos nuestro ID predefinido. Esto crea un run nuevo, igual que cualquier otra función decorada con `traceable`. Veámoslo en LangSmith: al entrar en nuestro último run, vemos que el ID del run es exactamente el que acabamos de generar. Todavía no tiene feedback, así que añadamos algo. Ahora, en nuestro código, tenemos acceso a este UUID y podemos crear feedback directamente con él. Llamémoslo `user_feedback` y pasemos una puntuación de uno. Volviendo al panel de feedback, veo que ha aparecido el feedback de API. Ten en cuenta que puedes crear feedback directamente desde tu front-end, por ejemplo con el SDK de JavaScript de LangSmith, o tu front-end podría hacer otra petición a tu back-end, donde ya tienes este ID de run. De esta forma, enteramente en nuestro código, hemos creado el ID del run, ejecutado la aplicación con nuestro ID y finalmente dado el feedback.

Un último caso: cuando no puedes exponer tus claves de API u otros secretos al cliente, en este caso nuestra aplicación front-end. Para sortearlo en LangSmith podemos tomar ese UUID predefinido y crear un **token de feedback prefirmado** (*pre-signed feedback token*) a partir de ese ID con el nombre del feedback que queremos crear. Veamos cómo funciona. Como antes, generamos un ID de run. Aquí usamos el cliente de LangSmith para crear un token de feedback prefirmado con este ID de run y también con el nombre del feedback que queremos crear. Como antes, ejecutamos nuestra función de ejemplo con `langsmith_extra` pasándole ese ID de run. Una vez creado el run, podemos usar esa URL de feedback prefirmada y simplemente enviar una petición con la puntuación de feedback que queremos. Veamos en LangSmith: al entrar en nuestra última traza, vemos esa puntuación de feedback de usuario prefirmado de uno.

Para recapitular: en este vídeo introdujimos el feedback en LangSmith y específicamente cómo obtenerlo de usuarios. Podemos crear feedback manualmente en la interfaz y también programáticamente con el SDK de LangSmith. Para ello necesitamos el ID del run para el que queremos crear el feedback; podemos pregenerar el ID o incluso generar una URL prefirmada para crear feedback totalmente programáticamente. En la siguiente sección hablaremos de otra forma de crear feedback con las colas de anotación.

*(Nota: se han omitido pasajes tachados con `~` del transcrito original, que parecen restos de edición.)*

</details>

## L2 · Annotation Queues

**Ideas clave**
- Colas para que humanos (p. ej. expertos) revisen runs con una rúbrica, con dataset por defecto, revisores por run y reservas.
- Desde la cola se puede añadir el ejemplo al dataset dorado.

<details>
<summary>📝 Transcripción del vídeo (traducida al español) — pulsa para desplegar</summary>

> Traducción de la transcripción oficial del curso (`Course-Transcripts.txt`). Se han quitado las marcas de tiempo, corregido errores evidentes de reconocimiento automático y omitido los pasajes tachados con `~` (restos de edición del propio archivo).

**Nick:** En este vídeo introduciremos el concepto de **colas de anotación** (*annotation queues*) en LangSmith. Ya hemos hablado un poco del feedback en LangSmith y de por qué es muy importante recoger feedback sobre tu aplicación. Hemos mostrado cómo hacerlo manualmente sobre trazas en la interfaz y también cómo crear feedback programáticamente. Pero ¿cómo introducimos algo de proceso para recoger feedback de humanos? La respuesta son las colas de anotación. Las colas de anotación son una forma amigable de recorrer y anotar datos rápidamente. A los usuarios se les presentan las entradas y salidas de ciertos runs de interés y se les pide que creen feedback sobre esos runs. También puedes editar un ejemplo de la cola de anotación y añadirlo directamente a un dataset para usarlo en pruebas offline posteriores. Las colas de anotación también son estupendas para expertos en la materia que quizá no desarrollan activamente la aplicación pero pueden dar buen feedback sobre cómo rinde.

Vayamos directamente a la sección de colas de anotación. No tenemos ninguna todavía, así que creemos una nueva. La llamaremos `Simple RAG Application AQ` y le damos una descripción. Aquí tenemos la oportunidad de crear un dataset por defecto: aquel al que, por defecto, será más fácil para nuestros usuarios añadir ejemplos. Seleccionemos nuestro `RAG Application Golden Dataset`, el dataset dorado de verdad fundamental que hemos usado en nuestros ejemplos de extremo a extremo.

Ahora tengo la oportunidad de crear una **rúbrica de anotación**, básicamente una rúbrica que deben seguir todos mis anotadores humanos al recorrer la cola. Podemos dejar algunas instrucciones de alto nivel, como «por favor, puntúa solo los campos con los que te sientas cómodo». Ahora añadimos el feedback deseado a la rúbrica. Aquí tenemos la lista completa de etiquetas de feedback de nuestro espacio de trabajo, y también podemos crear nuevas como antes. Añadamos un campo continuo, `is_concise`, y también un nuevo campo categórico, `is_correct`. También podemos dar instrucciones granulares sobre cómo queremos que se puntúen específicamente nuestros ejemplos en ambos campos.

También podemos especificar cuántos revisores necesitamos por run para marcarlo como terminado. Para nosotros basta con uno, pero también podríamos exigir que todos los miembros del espacio de trabajo revisen el run. Las **reservas** (*reservations*) son otro concepto importante: reservar un run lo bloquea para tu revisión durante un tiempo determinado. Es básicamente una forma de asegurar que no haya varias personas intentando añadir feedback al mismo run a la vez. Dejaremos la reserva desactivada por ahora. Con esta rúbrica, creemos la cola de anotación.

Entramos en la cola. No tenemos ejemplos todavía, así que añadamos algunos desde nuestro proyecto de trazado. Hacemos clic en una de las trazas y la añadimos a la cola de anotación. Además de añadir una traza a una cola desde el nivel de proyecto, también puedes añadir runs individuales a una cola desde la propia vista de traza. Entremos en esta traza. Para nosotros probablemente queremos hacerlo aún a nivel superior, pero también puedes añadir runs individuales. Probablemente querríamos configurar distintas colas de anotación para distintos niveles del árbol de runs, ya que cada run tendrá probablemente su propia rúbrica sobre qué lo hace exitoso: la rúbrica para los documentos recuperados probablemente se ve muy distinta de la de generar respuesta. Añadamos este run de nivel superior a la cola.

Esas son dos formas de añadir manualmente a la cola de anotación. En el próximo módulo mostraremos también cómo configurar automatizaciones para enviar automáticamente tus trazas a esta cola. Por ahora veamos nuestra cola. Veo que tengo dos elementos. Veo la entrada y la salida de mi aplicación bien formateadas y, de nuevo, es de extremo a extremo, así que solo veo la pregunta de entrada y la respuesta de salida. Si quisiera, también podría ver la entrada y salida en bruto. Desde esta vista también puedo saltar de inmediato al run, lo cual es útil para mirar los pasos individuales o ver otra información, como otro feedback del run o sus metadatos.

Por último, tengo que rellenar mi rúbrica. Habiendo mirado esta pregunta y la salida proporcionada, creo que somos correctos en este caso. También creo que la respuesta fue razonablemente concisa, así que le doy un ocho. También puedo añadir notas, pero es opcional. Ahora que he terminado, pulso *Next* y añado mi feedback. Eso quita este ejemplo de mi cola y ahora estoy viendo el otro ejemplo que añadí. Calificámoslo rápido: parece bastante conciso, así que un nueve, y también parece correcto. De hecho, creo que este ejemplo es lo bastante bueno para entrar en el dataset dorado, así que pulso *Add to dataset* y elijo el `RAG application Golden Dataset`. Es una gran manera de construir tus datasets de prueba con el tiempo, ya que puedes hacer que expertos en la materia revisen trazas y decidan si pertenecen a tu dataset dorado. Acabamos de añadir este ejemplo a nuestro dataset. Marco este también como terminado. Volvamos a nuestro proyecto de trazado y miremos esta traza que acabamos de revisar: vemos que ahora tiene nuestro feedback añadido, lo cual es bastante genial.

Para recapitular: en el vídeo anterior mostramos cómo anotar un run directamente y también cómo anotarlo programáticamente. En este vídeo mostramos cómo anotar runs con colas de anotación de una forma ágil que facilita que mucha gente de tu organización contribuya a anotar tus datos.

</details>

---

## Tabla resumen

| Lección | Idea central |
|---|---|
| L1 · User Feedback | Feedback categórico (`value`) o continuo (`score`) asociado a una etiqueta (clave) compartida en el espacio de trabajo. |
| L2 · Annotation Queues | Colas para que humanos (p. ej. expertos) revisen runs con una rúbrica, con dataset por defecto, revisores por run y reservas. |

## Checklist

- [ ] L1 · User Feedback
- [ ] L2 · Annotation Queues

## Siguiente

Módulo 5 · Monitorización en producción.

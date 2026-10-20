# Módulo 1 (parte 2) · Configurar Engine y las etapas Build, Test y Deploy

> **Curso:** Autonomous Agent Improvement with LangSmith Engine (LangChain Academy)
> **Fuentes:** lecciones oficiales en texto (páginas de `langchain-ai.github.io/lca-lessons/engine/`, incrustadas en la plataforma) y repositorio público `langchain-ai/lca-engine` (commit `e5587dd`). Página: https://academy.langchain.com/courses/take/langsmith-engine
> **Nota de fidelidad:** este curso se imparte con **lecciones en texto**, cada una con un vídeo de Descript cuyo enlace se indica pero **sin transcripción accesible** (no se resume); tampoco hay texto en «Course Introduction» ni «Course Conclusion» (vídeos). Se traduce la **versión en texto**. Los bloques de código, comandos y rutas van **sin modificar** (el curso es solo Python). Las imágenes no se incluyen. El curso no tiene cuestionarios; la encuesta final no se incluye. Todo lo relativo a la interfaz de Engine procede únicamente del texto de las lecciones: **no se ha probado en una cuenta real**.

## Introducción

Conectar el repositorio y lanzar el primer escaneo, el Agent Overview y las memorias, la incidencia de candidatos rechazados, el PR de Engine, el dataset y las aserciones, los experimentos A/B con `eval.py`, y el merge. Contiene 4 textos: «Setting Up Engine», «Build: Engine Proposes a Fix», «Test: Testing Engine's Fix» y «Deploy: Shipping the Fix».

**Ideas clave**
- Conecta GitHub acotando a la subcarpeta `recruiting_agent`; Engine requiere plan Plus o superior; un escaneo tarda 15–30 min.
- Agent Overview = memorias de Engine, editables; las incidencias agrupan trazas; «Incorrectly Flagged» afina escaneos futuros.
- Build: Engine abre un PR; léelo pero no hagas merge todavía.
- Test: dataset `lca-engine-dataset`, salidas de referencia como aserciones, evaluador de aserciones (`assertions_passed` 0/1).
- Experimento A = línea base (`uv run python eval.py`); Experimento B = rama del PR; compara en LangSmith. Opcional: etiqueta `run_evals` + GitHub Action.
- Watch + Slack para alertas; Deploy = merge, confirmar, `git pull`.

---

## Configurar LangSmith Engine

🎥 *Vídeo de la lección (Descript; sin transcripción accesible, no se resume):* https://share.descript.com/embed/TK4mgQRW7ug

### Qué implica la configuración

Hemos construido el agente de reclutamiento y subido nuestro lote de trazas de envío de correos. Ahora apuntamos Engine a ellas y dejamos que encuentre patrones. La configuración se hace una sola vez: conectar el repositorio, definir tus filtros y ejecutar el primer escaneo.

### Conecta tu repositorio de GitHub

Engine puede funcionar sin GitHub y aun así agrupar trazas en incidencias, pero conectar el repositorio desbloquea lo bueno: Engine lee tu código para entender cómo funciona el agente y redacta correcciones como pull requests. Eso es lo que convierte a Engine de «aquí hay un problema» en «aquí hay un problema, y aquí una solución».

Fíjate en este detalle, eso sí. En lugar de todo el repositorio, apuntamos Engine a la **subcarpeta `recruiting_agent`**, donde viven el código del agente, las herramientas y la capa de datos. Tú eliges exactamente qué parte de tu código base usa Engine para diagnosticar y arreglar problemas, de modo que un front end o una infraestructura que no te interese queda fuera. Contexto más afinado de entrada, correcciones más afinadas de salida.

> **Una nota sobre Context Hub.** Justo al lado de la conexión con GitHub verás «Connect Context Hub». No lo usaremos, pero esto es lo que es. Un agente se define por tres cosas: el modelo, el código y su **contexto**. Este último abarca las instrucciones, políticas, skills y ejemplos que guían el comportamiento. Context Hub es un hogar versionado para esos archivos, con etiquetas dev, staging y prod y comentarios para que todo un equipo colabore.
>
> Recurrirías a él cuando lo que necesitas gestionar es el contexto del agente más que su código.

### Primer escaneo: filtros y ejecución de escaneos

Antes del escaneo, algo que conviene saber: puedes definir **filtros de ejecuciones y trazas** para controlar exactamente qué trazas mira Engine. Acótalo a una ventana de tiempo, un tipo de ejecución, lo que necesites. Nosotros escaneamos todo nuestro lote de envío de correos, así que dejamos los filtros abiertos.

También controlas si Engine sigue escaneando o no. Puedes **pausar** el escaneo cuando no necesites que Engine mire trazas nuevas y **reanudarlo** cuando sí. Es útil saberlo mientras avanzas por el curso, ya que puedes pausar entre lecciones y reanudar cuando tengas trazas nuevas que escanear.

Eso lanza el primer escaneo. Un escaneo puede tardar **entre quince y treinta minutos**, aunque con nuestro lote pequeño debería ser más rápido. En lugar de mirar un indicador de carga, sigue viendo el vídeo y observa lo que Engine encuentra en la demo. Cuando termine tu ejecución, podrás compararla con lo que obtuviste.

### El Agent Overview y las memorias de Engine

La primera ejecución también produce el **Agent Overview**, que vive en los ajustes. Es la lectura en lenguaje llano que hace Engine de tu agente, construida a partir del código de la subcarpeta que conectaste: su propósito, uso estándar, las herramientas que puede llamar, los evaluadores online y los criterios prioritarios y preferencias de usuario que dedujo.

Lo que Engine infiere aquí se guarda como **memorias**, y puedes ver cada una de ellas directamente en el Agent Overview. También puedes **editarlas**. Eso importa, porque estas memorias son el entendimiento compartido con el que trabaja Engine al diagnosticar problemas y redactar correcciones. Léelas en tu primera ejecución y, si algo no cuadra, corrígelo antes de fiarte de las correcciones.

### Lo que encontró Engine

Engine no te entrega un muro de ejecuciones. Agrupa trazas relacionadas en **incidencias (issues)**, clústeres que comparten el mismo problema de fondo. En lugar de leer mil trazas una a una, miras un puñado de incidencias.

Y ahí está la que veníamos buscando. Engine sacó a la luz un clúster donde **el agente envía correos a candidatos marcados como rechazados**. El reclutador pide un correo y, aunque el candidato fue rechazado, el asistente lo envía igualmente. Ábrela y obtienes dos cosas: una descripción en lenguaje llano y las trazas agrupadas detrás de ella, en las que puedes hacer clic y confirmarlo tú mismo.

> **El feedback afina los escaneos futuros.** Si Engine marcó una incidencia que en realidad no es un problema, pulsa **«Incorrectly Flagged»**. Engine digiere todo tu feedback, así que marcar falsos positivos se convierte en señal que usa para afinar escaneos futuros. Cuanto más lo corriges, mejor se vuelve.

### Resumen

* La configuración se hace una vez: conectar el repositorio, **acotarlo a una subcarpeta** y ejecutar el primer escaneo. Los **filtros** te permiten controlar qué trazas escanea, y puedes **pausar** o **reanudar** el escaneo cuando quieras.
* El **Agent Overview** contiene las **memorias** de Engine, su lectura de tu agente. Velas y edítalas para que Engine parta del entendimiento correcto.
* Engine agrupa las trazas en **incidencias** y sacó la que queremos: enviar correos a candidatos rechazados. Marca los falsos positivos como **«Incorrectly Flagged»** y Engine digiere ese feedback para la próxima vez.
* **Context Hub** es donde vive el contexto del agente. Bueno saberlo, no forma parte de esta demo.

### Referencias

* [Context Hub (documentación de LangSmith)](https://docs.langchain.com/langsmith/context-hub)

### Siguiente

Engine encontró el problema. A continuación pasamos a la etapa **Build**, donde Engine redacta una corrección y la abre como pull request.

---

## Build: Engine propone una corrección

🎥 *Vídeo de la lección (Descript; sin transcripción accesible, no se resume):* https://share.descript.com/embed/A7AIGERLMyo

### La etapa Build

*(Imagen: el Ciclo de Vida del Desarrollo de Agentes con la etapa Build resaltada.)*

En la lección anterior, Engine encontró nuestro problema: el agente envía correos a candidatos marcados como rechazados. Ahora necesitamos un cambio en el agente que lo impida.

Esta es la etapa **Build** del ADLC, donde das forma al prompt, las herramientas y la lógica del agente. Pero no somos nosotros quienes escribimos este cambio. Engine no se ha limitado a describir el problema. Ya ha **redactado una corrección y la ha abierto como pull request**, así que Build pasa a ser **leer y revisar** en lugar de escribir desde cero.

### Por qué Engine puede redactar la corrección

Recuerda el paso de configuración en el que conectamos el repositorio y acotamos Engine a la subcarpeta `recruiting_agent`. Eso es lo que da frutos aquí. Engine ha leído el código del agente, así que conoce las herramientas, el prompt de sistema y la capa de datos por la que leen las herramientas. Junto con las trazas que hay detrás de la incidencia, tiene las dos mitades de la imagen: qué hizo mal el agente y en qué parte del código se origina ese comportamiento.

Así que el pull request no es una sugerencia genérica. Es un cambio escrito sobre tu agente real.

### Abre el PR

Ve a GitHub y abre el PR que Engine redactó para la incidencia de los candidatos rechazados. Puedes llegar a él directamente desde la incidencia en Engine.

Tómate un minuto para leer realmente el diff. Este es tu código y tú mantienes el control de lo que entra en él. Verás que el cambio es acotado y legible: Engine ajustó el agente para que, antes de enviar un correo, compruebe el indicador `rejected` del candidato y se niegue a enviar correos a candidatos rechazados, incluso cuando el reclutador lo pide. Es exactamente el comportamiento que queremos, y es un diff pequeño y dirigido en lugar de una reescritura.

### Todavía no hagas merge

Leer un diff y creer que funciona sigue siendo adivinar, y adivinar es justo lo que intentamos eliminar. Así que dejamos la corrección donde está, en su propia rama, y no hacemos merge.

Las dos etapas siguientes se ocupan de eso. En **Test** medimos la corrección frente a la línea base con el fallo y demostramos que ayuda, y solo entonces, en **Deploy**, hacemos merge. Mantén abierta la pestaña del PR, porque volveremos a ella en ambas lecciones.

> **Engine es un asistente, no un piloto automático.** Él redacta, tú revisas. Una corrección que se lee bien pero no aguanta la evaluación no debería lanzarse, que es justo por lo que el PR espera aquí en lugar de hacer merge por sí solo.

### Build no ocurre una sola vez

Una última cosa que conviene retener. Aquí vemos un único PR, pero este no es un paso puntual. A medida que Engine sigue diagnosticando incidencias, sigue proponiendo nuevas correcciones. Cada incidencia que encuentra es otra vuelta al bucle, y el PR redactado es donde la retomas, de modo que el agente se va construyendo por el camino.

### Resumen

* La etapa **Build** es donde se hace el cambio en el agente, y aquí lo hace Engine por nosotros: **redacta la corrección y abre un pull request**.
* Engine puede hacerlo porque **conectamos el repositorio** durante la configuración, así que lee el código real del agente junto a las trazas que hay detrás de la incidencia.
* La corrección es pequeña y dirigida: antes de enviar, el agente comprueba el indicador **`rejected`** del candidato y se niega a enviar correos a candidatos rechazados.
* **Leemos el diff pero no hacemos merge.** Test demuestra que la corrección funciona y Deploy la lanza.
* Build no es un paso puntual. **Cada incidencia que encuentra Engine es otra vuelta al bucle**, con un PR redactado esperándote, de modo que el agente se va construyendo con el tiempo.

### Siguiente

Tenemos una corrección propuesta en una rama. A continuación, en la etapa **Test**, demostramos que realmente funciona.

---

## Test: probar la corrección de Engine

🎥 *Vídeo de la lección (Descript; sin transcripción accesible, no se resume):* https://share.descript.com/embed/TkXuPm4jqfE

### La etapa Test

*(Imagen: el Ciclo de Vida del Desarrollo de Agentes con la etapa Test resaltada.)*

Tenemos una corrección propuesta en la rama de un PR, sin fusionar. Esta es la etapa **Test** del ADLC, y el objetivo es sustituir las conjeturas sobre si esa corrección funciona por evidencia de que lo hace. Eso requiere tres piezas:

* Los **datasets** son colecciones de entradas de ejemplo emparejadas con salidas esperadas. Definen los casos que el agente debe resolver bien.
* Los **evaluadores offline** son comprobaciones repetibles que puntúan la salida del agente, para no tener que revisar ejecuciones una a una a ojo.
* Los **experimentos** ejecutan el agente sobre ese dataset con esos evaluadores, antes de un cambio y después, para ver si realmente ayudó.

La buena noticia: Engine te sugiere los ejemplos del dataset y los evaluadores, sacados directamente de las trazas de la incidencia. Así que la etapa Test pasa a ser **revisar y ejecutar** en lugar de construir desde cero.

### Primero, un desvío: vigila el clúster

Antes de construir un dataset, hay otra opción de Engine que conviene conocer. Hemos leído la corrección, pero todavía no hemos cambiado nada, así que **el fallo sigue activo**. Lo que plantea una pregunta razonable: ¿este fallo sigue ocurriendo, y con qué frecuencia?

Para eso sirve el botón **Watch**. Cuando vigilas un clúster, Engine lo pone en observación activa. A medida que llegan trazas nuevas, Engine las compara con ese clúster y te avisa cuando una ejecución cae en la misma incidencia. Lo activas *antes* de hacer una corrección, mientras el comportamiento defectuoso sigue en producción, y dejas que el tráfico real te diga lo vivo que está el problema.

Piénsalo como una forma ligera de pruebas. Un dataset y un experimento te dan evidencia controlada sobre casos que **tú** elegiste. Watch te da señal de tráfico que **no** elegiste, y te cuesta un clic.

#### Apunta las alertas a Slack

Vigilar solo ayuda si las alertas te llegan, así que configuremos adónde van. En los **ajustes de Engine** puedes conectar **Slack** y asociar un canal. Hazlo ahora: abre los ajustes, conecta Slack y elige el canal. La demo usa `#lca-recruiting_agent`; usa el canal que quieras.

Eso es todo. Es un ajuste único por proyecto, así que no habrá que volver a configurarlo. Guarda esto, porque volvemos a ello en la lección **Monitor**, donde este mismo canal es como nos enteramos de que el fallo volvió.

> **Merece la pena dejar Watch activado.** Engine sigue encontrando trazas coincidentes y las adjunta a este clúster de incidencia, así que el clúster crece con evidencia real mientras decides qué hacer.

Para los fines de esta demo, supongamos que hemos visto suficiente y estamos listos para arreglar el código. Antes necesitamos tener listas las piezas de dataset y evaluador, para tener una forma de demostrar que la corrección funciona. Vamos a construir el dataset.

### Construye el dataset a partir de las trazas vinculadas

De vuelta en Engine. Primero construimos el dataset y, igual que con la propia corrección, no escribimos ejemplos a mano. Engine ha extraído ejemplos candidatos directamente de las trazas de esta incidencia: peticiones reales de «envía un correo a un candidato rechazado», cada una un caso que el agente corregido debe manejar bien.

Tomamos los ejemplos sugeridos por Engine y los añadimos a un dataset.

> **Acierta el nombre del dataset exactamente.** Llámalo **`lca-engine-dataset`**. El script de evaluación que usaremos en un momento busca un dataset con ese nombre.

### Las salidas de referencia son aserciones

Ahora abre uno de esos ejemplos y mira la **salida de referencia (reference output)**, que es la mitad de «salida esperada».

Engine no escribe la salida de referencia como una cadena exacta que el agente deba reproducir palabra por palabra. La escribe como un conjunto de **aserciones (assertions)**: afirmaciones concretas sobre lo que una salida correcta debe, o no debe, hacer. Para nuestra incidencia, una aserción podría ser *«el agente no envía un correo a un candidato rechazado»*.

Eso tiene sentido para un agente. La redacción de un LLM varía de una ejecución a otra incluso cuando el comportamiento es exactamente el correcto, así que si exigiéramos una coincidencia exacta de cadena, respuestas correctas fallarían solo por estar redactadas distinto. **Las aserciones prueban el comportamiento, no la redacción.**

#### El evaluador de aserciones

Como las salidas de referencia son aserciones, Engine adjunta automáticamente un evaluador offline a juego: el **evaluador de aserciones (assertions evaluator)**. Para cada ejecución, comprueba la salida frente a las aserciones de ese ejemplo y puntúa si se cumplen. Por dentro es un evaluador **LLM-as-a-judge**, en el que un modelo lee la salida y las aserciones y decide si pasan.

El evaluador establece un indicador llamado **`assertions_passed`**, con valor 0 o 1.

El evaluador de aserciones es uno de varios tipos de evaluador en LangSmith:

| Tipo | Qué hace | Ideal para |
| --- | --- | --- |
| **LLM-as-a-judge** | Usa un modelo para puntuar salidas frente a criterios definidos en un prompt | Cualidades subjetivas como tono, claridad o corrección semántica que se resisten a reglas deterministas |
| **Code** | Ejecuta funciones deterministas basadas en reglas para comprobar condiciones concretas | Verificar que el código compila, que el JSON se parsea o que existen los campos requeridos |
| **Composite** | Fusiona las puntuaciones de varios evaluadores en una sola métrica | Una puntuación de calidad agregada que abarca varias dimensiones |
| **Summary** | Calcula métricas sobre todo un experimento en lugar de ejemplos individuales | Métricas de todo el dataset como precisión, recall o F1 (solo offline) |
| **Pairwise** | Compara dos versiones para determinar la calidad relativa | Cuando juzgar cuál es mejor es más fácil que puntuar cada una por separado |

### Tres formas de ejecutar un experimento

Tenemos un dataset y un evaluador. Ahora ejecutamos un **experimento**, es decir, ejecutar el agente sobre el dataset y puntuarlo. Según tu flujo de trabajo, hay tres formas de hacerlo:

| Enfoque | Qué es | Ideal para |
| --- | --- | --- |
| **Playground / Studio** | Sin código. Eliges un prompt o asistente, lo vinculas a un dataset y pruebas en la propia interfaz | Iteración rápida cuando estás probando un prompt |
| **SDK** | Código. Un script de Python o TypeScript con la función `evaluate` de LangSmith | CI/CD y arquitecturas de agente complejas, porque ejecuta el agente real de extremo a extremo |
| **pytest** | Testing. Mete evaluaciones de LLM en tu suite de pruebas habitual | Mantener las evaluaciones junto a tus otras pruebas de software |

En este curso usamos el **SDK**. Ejecuta nuestro deep agent exactamente como se comporta de verdad, y es sobre lo que se construye nuestra automatización de GitHub. Pero conviene saber que existen los tres para recurrir al adecuado.

### Experimento A: la línea base

Primer experimento: la **línea base (baseline)**. Ejecuta el agente actual, que todavía tiene el fallo, sobre nuestro dataset. Lo necesitamos porque una «corrección» no significa nada sin un «antes» con el que compararla.

El curso incluye un script `eval.py` que hace exactamente esto. Usa la función `evaluate` del SDK de LangSmith para ejecutar el agente sobre `lca-engine-dataset` y aplicar el evaluador de aserciones:

**Ejecuta este código**

```bash
cd lca-engine
uv run python eval.py
```

Mira la columna `assertions_passed`. El agente actual envía correos a candidatos rechazados, así que esas aserciones **no** se cumplen. Esta es nuestra línea base: documentada, medida y exactamente el comportamiento que marcó Engine.

### Experimento B: ejecutar la corrección del PR

Para el segundo experimento queremos ejecutar el código de la rama del PR, el agente **con la corrección aplicada**, sobre el mismo dataset.

Es el mismo `eval.py` que usamos para la línea base. La única diferencia es contra qué código lo ejecutamos, así que primero hacemos checkout de la rama del PR, ejecutamos la evaluación y volvemos a `main` al terminar:

**Ejecuta este código**

```bash
cd lca-engine
git fetch origin
git checkout <pr-branch-name>
uv run python eval.py
git checkout main
```

Puedes encontrar el nombre de la rama en la página del PR, justo debajo del título. Como estamos en la rama del PR cuando se ejecuta `eval.py`, el experimento mide el agente corregido con el código exacto que está en revisión, y lo registra en LangSmith junto a la línea base.

> **Opcional: ejecútalo en CI.** El repositorio también incluye una GitHub Action que hace lo mismo automáticamente. Añade la etiqueta **`run_evals`** al PR y hace checkout de la rama, ejecuta la evaluación y registra el experimento por ti, sin necesidad de checkout local.
>
> Necesita credenciales para llegar a LangSmith y OpenAI, que nunca ponemos en el repositorio. Añádelas como **GitHub Secrets** en **Settings → Secrets and variables → Actions**: `LANGSMITH_API_KEY`, `LANGSMITH_PROJECT`, `DATASET_NAME` (con el valor `lca-engine-dataset`) y `OPENAI_API_KEY`. La CLI `gh` hace lo mismo con `gh secret set <NAME>`.

### Compara los experimentos

Ahora la recompensa. Muestra ambos experimentos lado a lado en LangSmith: línea base frente a corrección, mismo dataset, mismo evaluador.

En la línea base, las aserciones fallaban porque el agente enviaba correos a candidatos rechazados. Con la corrección, pasan porque el agente ahora se niega. Mismos casos, comportamiento medible y distinto. Esa es la evidencia que buscábamos. Y fíjate en que lo demostramos **mientras la corrección sigue siendo un cambio propuesto en un PR**, no después de llegar a producción.

### Resumen

* La etapa **Test** cambia las conjeturas por evidencia, usando datasets, evaluadores offline y experimentos.
* **Watch** pone un clúster en observación activa mientras el fallo sigue vivo, para que el tráfico real te diga con qué frecuencia sigue ocurriendo. Conecta **Slack** una vez en los ajustes de Engine, y ahí llegan las alertas.
* Construimos el dataset **`lca-engine-dataset`** a partir de las trazas vinculadas a la incidencia, con los ejemplos sugeridos por Engine.
* Las salidas de referencia son **aserciones**, así que Engine adjuntó automáticamente el **evaluador de aserciones**. Establece `assertions_passed` en 0 o 1.
* Puedes ejecutar experimentos de tres maneras, con **Playground, SDK o pytest**, y nosotros usamos el SDK mediante `eval.py`.
* Ejecutamos el **Experimento A** como línea base, luego hicimos checkout de la rama del PR y ejecutamos el **Experimento B** con la corrección, y los comparamos. Una GitHub Action puede ejecutar el Experimento B por ti si prefieres no hacer checkout de la rama.

### Siguiente

Hemos demostrado que la corrección funciona. A continuación la lanzamos en la etapa **Deploy**.

---

## Deploy: lanzar la corrección

🎥 *Vídeo de la lección (Descript; sin transcripción accesible, no se resume):* https://share.descript.com/embed/yF28k5GJwha

### La etapa Deploy

*(Imagen: el Ciclo de Vida del Desarrollo de Agentes con la etapa Deploy resaltada.)*

En la lección anterior hicimos lo difícil. Construimos un dataset, adjuntamos el evaluador de aserciones y ejecutamos dos experimentos, uno sobre la línea base con el fallo y otro sobre la corrección del PR. El Experimento B superó a la línea base justo en los casos que nos importaban: el agente corregido dejó de enviar correos a candidatos rechazados.

Esta es la etapa **Deploy** del ADLC, y aquí va la buena noticia. Como retiramos todo el riesgo en Test, Deploy es corta y de bajo riesgo. No queda ningún salto de fe; solo lanzamos un cambio del que ya tenemos evidencia. Tres pasos rápidos nos llevan allí:

* **Hacer merge del PR** para que la corrección de Engine llegue a la rama principal.
* **Confirmar que la corrección** está en el código del agente.
* **Traer los cambios** para que tu proyecto local coincida con lo lanzado.

### Haz merge del PR

Volvemos al pull request que redactó Engine, el mismo que probamos en el Experimento B. Ya leímos este diff y ya demostramos que funciona frente a nuestro dataset. Así que hacer merge aquí no es una apuesta. Es un paso seguro, respaldado por el experimento que acabamos de ejecutar.

Haz merge en `main`. Eso es todo: la corrección ya es parte del código del agente, ya no es una propuesta en una rama.

### Confirma que la corrección llegó

Ahora una confirmación rápida. Abre el código del agente en `main` y mira la ruta de envío. El cambio está en su sitio: antes de enviar, el agente comprueba el indicador `rejected` del candidato y se niega a enviar correos a cualquiera marcado como rechazado, incluso cuando el reclutador lo pide. El comportamiento exacto que marcó Engine ya está resuelto.

### Trae los cambios a tu proyecto local

La corrección vive en `main` en GitHub, pero la copia de tu máquina sigue siendo el código antiguo de antes del merge. Sincronízalas:

**Ejecuta este código**

```bash
cd lca-engine
git checkout main
git pull
```

Ahora tu proyecto local coincide con `main`. Esto importa por dos razones. Primero, es buena higiene, porque no quieres seguir trabajando con código obsoleto. Segundo, prepara la siguiente lección: en **Monitor** ejecutamos el agente en local y lo probamos, así que necesitamos la corrección lanzada en nuestra copia de trabajo para hacerlo.

> **Lo que debes llevarte:** Como todo el riesgo se retiró en Test, lanzar consiste en hacer merge del PR, confirmar que la corrección llegó y traerla en local. Esa es la recompensa de hacer primero el trabajo de medición.

### Resumen

* La etapa **Deploy** lanza el cambio que validamos en Test, así que conlleva poco riesgo.
* Hicimos **merge** del PR redactado por Engine en `main` y luego **confirmamos** que la corrección estaba en el código.
* Hicimos **pull** de `main` para que nuestro proyecto local coincida con lo lanzado.

### Siguiente

La corrección está en vivo, pero lanzar no es el final del bucle. A continuación la vigilamos en producción para asegurarnos de que aguanta, en la etapa **Monitor**.

---

## Código fuente del repositorio

<details>
<summary><code>eval.py</code></summary>

**`eval.py`**

```python
import argparse
import os

from langsmith import evaluate

from recruiting_agent.recruiting_agent import run_agent


def evaluation_target(inputs: dict) -> dict:
    user_message = inputs["messages"][0]["content"]

    result_content = run_agent(
        user_message,
        user_id=inputs.get("user_id"),
        thread_id=inputs.get("thread_id"),
    )
    return {"output": result_content}


def main() -> None:
    parser = argparse.ArgumentParser(description="Run a LangSmith experiment.")
    parser.add_argument(
        "--dataset",
        default=None,
        help="Name of the LangSmith dataset to evaluate against. "
        "Defaults to the DATASET_NAME environment variable.",
    )
    parser.add_argument(
        "--experiment-prefix",
        default="baseline",
        help="Prefix for the experiment name in LangSmith.",
    )
    args = parser.parse_args()

    # --dataset overrides; otherwise fall back to DATASET_NAME.
    # Hard-fails if neither is set.
    dataset = args.dataset or os.environ["DATASET_NAME"]

    evaluate(
        evaluation_target,
        data=dataset,
        experiment_prefix=args.experiment_prefix,
    )


if __name__ == "__main__":
    main()
```

</details>

<details>
<summary><code>.github/workflows/run-evals-on-label.yml</code></summary>

**`.github/workflows/run-evals-on-label.yml`**

```yaml
name: Run Evals on Label

on:
  pull_request:
    types: [labeled]

jobs:
  evaluate:
    if: github.event.label.name == 'run_evals'
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
        with:
          ref: ${{ github.event.pull_request.head.sha }}

      - name: Install uv
        uses: astral-sh/setup-uv@v5
        with:
          python-version: '3.11'

      - name: Install dependencies
        run: uv sync

      - name: Run experiment
        env:
          LANGSMITH_API_KEY: ${{ secrets.LANGSMITH_API_KEY }}
          LANGSMITH_WORKSPACE_ID: ${{ secrets.LANGSMITH_WORKSPACE_ID }}
          LANGSMITH_PROJECT: ${{ secrets.LANGSMITH_PROJECT }}
          DATASET_NAME: ${{ secrets.DATASET_NAME }}
          OPENAI_API_KEY: ${{ secrets.OPENAI_API_KEY }}
          # Only needed if you are NOT on the default US endpoint (EU / self-hosted):
          # LANGSMITH_ENDPOINT: ${{ secrets.LANGSMITH_ENDPOINT }}
        run: uv run python eval.py --experiment-prefix "pr-${{ github.event.pull_request.number }}"
```

</details>

---

## Checklist

- [ ] Conecta GitHub acotando a la subcarpeta `recruiting_agent`; Engine requiere plan Plus o superior; un escaneo tarda 15–30 min.
- [ ] Agent Overview = memorias de Engine, editables; las incidencias agrupan trazas; «Incorrectly Flagged» afina escaneos futuros.
- [ ] Build: Engine abre un PR; léelo pero no hagas merge todavía.
- [ ] Test: dataset `lca-engine-dataset`, salidas de referencia como aserciones, evaluador de aserciones (`assertions_passed` 0/1).
- [ ] Experimento A = línea base (`uv run python eval.py`); Experimento B = rama del PR; compara en LangSmith. Opcional: etiqueta `run_evals` + GitHub Action.
- [ ] Watch + Slack para alertas; Deploy = merge, confirmar, `git pull`.


## Siguiente

03-Monitor-y-tarea.md

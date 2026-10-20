# Módulo 3 · Monitorizar la calidad (sentimiento, errores, latencia y pruebas A/B)

> **Curso:** Monitoring Production Agents (LangChain Academy)
> **Fuentes:** lecciones oficiales en texto (páginas de `langchain-ai.github.io/lca-lessons/production-monitoring/`, incrustadas en la plataforma) y repositorio público `langchain-ai/lca-production-monitoring` (commit `141c19e`, carpeta `python/`). Página: https://academy.langchain.com/courses/take/production-monitoring
> **Nota de fidelidad:** este curso se imparte con **lecciones en texto**. Los vídeos de Descript (laboratorios y capstone) se enlazan pero **sin transcripción accesible**, por lo que no se resumen; tampoco hay texto en los vídeos «Welcome», «Language Translation», introducciones de módulo en vídeo y «Conclusion». Se traduce la **versión en texto**. Los bloques de código, comandos y prompts van **sin modificar** (solo Python; no hay lecciones en TypeScript); los prompts de ejemplo y las salidas se dejan en inglés. Las imágenes no se incluyen. Las preguntas de test que aparecen dentro de los laboratorios sí se traducen, con su respuesta; **los cuestionarios de la plataforma (p. ej. el «Capstone Quiz») y las encuestas no se han leído ni se incluyen**.

## Introducción

Cómo capturar el sentimiento del usuario (feedback explícito y evaluador online basado en hilos), configurar alertas de errores (Linear) y de latencia (Datadog) y comparar versiones con pruebas A/B mediante metadatos. Contiene 5 textos: introducción, «Tracking User Sentiment», «Monitoring Errors and Latency», «A/B Testing Prompt Versions» y laboratorio.

**Ideas clave**
- Feedback explícito con `create_feedback`; mejor binario (1/0) que escalas.
- Reglas del juez LLM: alcance estrecho, salida binaria/categórica, alinearlo con revisores humanos.
- Evaluador basado en hilos: se ejecuta cuando el hilo queda inactivo; ideal para satisfacción.
- Alerta de errores (Errored Runs, umbral 1, ventana 5 min) → webhook a Linear; alerta de latencia (media, 5 min) → webhook a Datadog.
- Guarda las claves como Workspace Secrets.
- Pruebas A/B: etiquetar cada ejecución con una clave de metadatos de versión y usar Group by en el panel.

> El repositorio incluye además `module-3/generate_module3_traces.py` y los JSON de datos; no se reproducen aquí por su tamaño.

---

## Introducción al Módulo 3: Monitorizar la calidad

¿Cómo sabes si tus usuarios están contentos con tu agente?

La respuesta obvia son los botones de feedback. Pero el feedback solo recoge a las personas más motivadas para hacer clic. No siempre es representativo de toda tu base de usuarios.

Así que, además de recoger feedback explícito, puedes inferir el sentimiento directamente de las conversaciones usando un LLM como juez. Eso te da una imagen mucho más representativa de cómo se sienten realmente los usuarios.

### Qué aprenderás

En este módulo construirás sistemas de monitorización de calidad que van más allá de las tasas de error y la latencia. Cubrirás:

1. **Sentimiento del usuario** - Cómo recoger feedback explícito mediante botones de pulgar arriba/abajo y cómo configurar un evaluador online LLM-as-judge que infiere el sentimiento de las conversaciones automáticamente
2. **Errores y latencia** - Cómo configurar alertas para picos de errores y regresiones de latencia que se enrutan a herramientas de tu stack de observabilidad, como Linear y Datadog
3. **Pruebas A/B** - Cómo etiquetar trazas con metadatos de versión y usar paneles para comparar versiones del agente lado a lado con tráfico real de producción

### Laboratorio

En el laboratorio configurarás un evaluador de sentimiento y subirás trazas de dos versiones de un agente. Usarás el panel de monitorización para comparar tasas de error, latencia y puntuaciones de sentimiento entre versiones y determinar cuál rinde mejor.

---

## Seguimiento del sentimiento del usuario

Tu agente puede responder rápido, evitar errores y aun así dejar frustrados a los usuarios. Quizá malinterpretó la pregunta, dio una respuesta técnicamente correcta pero inútil, o dio vueltas durante tres turnos antes de ir al grano. Las alertas de latencia y de errores no detectarán nada de eso.

El **sentimiento del usuario** es la señal que llena este hueco. En esta lección configurarás dos formas de capturarlo:

1. **Feedback explícito**: los usuarios hacen clic en pulgar arriba/abajo en tu aplicación, y se registra en LangSmith mediante el SDK
2. **Sentimiento inferido**: una evaluación online basada en hilos (thread) que juzga si el usuario parecía satisfecho a partir de la propia conversación

### Registrar feedback mediante el SDK

La señal de sentimiento más directa viene del propio usuario. Añade un botón de pulgar arriba/abajo a la interfaz de tu aplicación y registra el resultado en LangSmith con `create_feedback`.

Este es un ejemplo completo: un manejador de feedback que recibe la reacción del usuario y el ID de la traza, y lo registra:

```python
from langsmith import Client

client = Client()

def handle_feedback(trace_id: str, reaction: str | None):
    """Call this from your UI when a user clicks thumbs up or down."""
    if not reaction:
        return

    client.create_feedback(
        key="user_sentiment",
        score=1 if reaction == "liked" else 0,
        trace_id=trace_id,
    )
```

Algunas cosas a tener en cuenta:

* **`trace_id`** vincula el feedback con la traza de conversación concreta. Tendrás que exponer el ID de traza desde el runtime de tu agente; consulta la [documentación de LangSmith](https://docs.langchain.com/langsmith/access-current-span) para ver cómo acceder a él en tu framework.
* **Las puntuaciones binarias** son todo lo que necesitas: `1` para positivo, `0` para negativo. Resiste la tentación de añadir una escala de 1 a 5. El feedback binario tiene tasas de respuesta mucho más altas porque no exige ningún esfuerzo mental al usuario.
* **Ingesta en segundo plano**: en Python, pasa `trace_id=` en lugar de `run_id=` para ejecutar la llamada a la API en segundo plano y que tu aplicación no quede bloqueada creando el feedback. En TypeScript, todas las llamadas del SDK son asíncronas por defecto, así que esto ocurre automáticamente.

> También puedes adjuntar feedback a ejecuciones hijas, no solo a la traza raíz. Es útil si tu agente tiene pasos diferenciados (recuperación, generación, uso de herramientas) y quieres atribuir el sentimiento a una fase concreta. Pero para la mayoría de las aplicaciones, el feedback a nivel raíz es suficiente.

### Evaluaciones online LLM-as-judge

El feedback explícito es valioso pero escaso; la mayoría de los usuarios nunca hace clic en el botón. Para lograr una cobertura más amplia, puedes usar un **evaluador online** que puntúa automáticamente tus trazas de producción usando un LLM como juez.

Si hiciste el curso Building Reliable Agents, recordarás las tres reglas para evaluadores LLM-as-judge eficaces:

**1. Mantén un alcance estrecho**: haz una pregunta específica por juez, como "¿está satisfecho el usuario?" en lugar de "¿es buena esta respuesta?".

**2. Solo binario o categórico**: tu juez debe devolver `true`/`false` o una categoría, no una puntuación de 1 a 5. Los resultados binarios o categóricos te dan señales claras sobre las que actuar.

**3. Alinéate con los revisores humanos**: compara con regularidad los veredictos de tu juez con etiquetas humanas para asegurarte de que realmente detecta lo que te importa.

Las evaluaciones online se configuran por proyecto de trazado. Cuando entra una traza nueva que coincide con tus criterios de filtro, LangSmith ejecuta automáticamente el evaluador y adjunta una **puntuación de feedback** a la traza.

> Cuando un evaluador online se ejecuta sobre una traza, esa traza se actualiza automáticamente a [retención de datos extendida](https://docs.langchain.com/langsmith/administration-overview#data-retention-auto-upgrades). Esta actualización afectará al precio de las trazas, pero garantiza que las trazas que cumplen tus criterios de evaluación se conserven para investigarlas.

### Evaluaciones basadas en hilos

Un evaluador online estándar se ejecuta sobre cada traza individualmente. Pero muchos agentes de producción manejan conversaciones de varios turnos, y las preguntas de calidad más interesantes están a nivel de conversación, no de mensaje. Un **evaluador basado en hilos (thread-based)** espera a que un hilo de conversación quede inactivo y entonces evalúa todos los mensajes juntos.

|  | Evaluador de un solo turno | Evaluador basado en hilos |
| --- | --- | --- |
| **Entrada** | Una sola traza | Hilo de conversación completo |
| **Se activa** | Cuando llega una traza nueva | Cuando un hilo queda inactivo (sin mensajes nuevos) |
| **Bueno para** | Comprobaciones de seguridad, validación de formato | Clasificación de temas, satisfacción del usuario |

Para el seguimiento del sentimiento, la evaluación basada en hilos es la elección correcta. Quieres juzgar la conversación global, no los mensajes individuales.

### Crear el evaluador de sentimiento

Este evaluador lee la conversación completa y devuelve una puntuación binaria: `1` para positivo/neutro, `0` para negativo. Se ejecuta automáticamente sobre cada hilo (o una muestra), de modo que obtienes datos de sentimiento incluso cuando los usuarios no dejan feedback. Hacer la evaluación binaria la mantiene alineada con el feedback explícito de pulgar arriba/abajo, así que ambas señales usan la misma escala.

#### Crear el evaluador

1. Ve a tu **Tracing Project** > **+ New** > **New Evaluator** > **Evaluate a multi-turn thread**
2. Ponle el nombre `user-sentiment`
3. **Idle time**: usa el mismo tiempo de inactividad que configuraste para otros evaluadores multi-turno (es un ajuste a nivel de proyecto)
4. **Sampling rate**: un 30-50 % es un buen punto de partida. Quieres datos suficientes para ver tendencias sin gastar presupuesto en cada hilo.
5. **Modelo**: Gemini 2.5 Flash o GPT-4.1 nano. Necesitas una ventana de contexto grande para conversaciones completas, pero esta tarea no es lo bastante matizada como para requerir un modelo de frontera.

#### Configurar el prompt

**Formato de mensajes**: selecciona **Human and AI pairs**. Te interesa el diálogo, no las llamadas a herramientas ni los prompts de sistema.

```text
You are an expert conversation evaluator. You will be shown a full conversation between a human user and an AI assistant.

Your task is to judge overall user sentiment throughout the duration of this conversation:

Positive responses may include:
- Gratitude (thank you, appreciate, helpful)
- Resolution indicators (it’s fixed, works now, that’s clear)
- No lingering questions or frustration

Negative responses may include:
- Explicit dissatisfaction or confusion
- Continued problem statement (“still doesn’t work,” “not fixed”)
- Implied negativity without explicit words like “bad,” “not working,” or “frustrating.” For example: “Sure, whatever.”, “I’ll figure it out myself.”

Neutral responses should be classified as positive. Neutral responses may include phrases like: “Okay”, “Cool”, “Got it”

Since this is a conversational interaction, pay specific attention to the tone of the final human message and weigh it higher than the others
```

#### Configurar el feedback

* **Name**: `user_sentiment`
* **Description**: Whether the user's sentiment in the conversation is positive or negative
* **Response format**: Boolean

#### Guardar

Haz clic en **Save** para activar el evaluador.

### Actuar sobre las señales de sentimiento

Una vez que las puntuaciones de sentimiento empiecen a llegar, puedes usarlas para impulsar flujos de trabajo continuos. Puedes crear **automatizaciones** que envíen las conversaciones de sentimiento negativo a colas de anotación para revisión humana, y programar informes recurrentes de **Insights** filtrados por sentimiento negativo para seguir las tendencias de calidad semana a semana.

Si quieres saber más sobre las colas de anotación y su papel en el ciclo de vida de la ingeniería de agentes, consulta el curso **Building Reliable Agents**.

---

## Monitorizar errores y latencia

Los picos de errores y de latencia son señales críticas en producción. En esta lección configurarás alertas para ambos y las enviarás a las herramientas que tu equipo ya usa: **Linear** para el seguimiento de incidencias y **Datadog** para la monitorización de rendimiento.

### Alerta de errores con webhook de Linear

La señal de producción más urgente es que tu agente falle por completo. Quizá una herramienta devuelve excepciones, una API de modelo rechaza peticiones o tu agente se topa con un caso límite no gestionado. Cuando estos errores se disparan, quieres un ticket en tu gestor de incidencias de inmediato.

#### Crear la alerta

1. En tu **Tracing Project**, haz clic en el **icono de Alerts** en la esquina superior derecha y luego en **+ New Alert**
2. Elige **Errored Runs** como métrica
3. Configura las condiciones:
   - **Threshold**: `1`, alerta en cuanto ocurra cualquier error. Súbelo si tu línea base incluye errores transitorios ocasionales.
   - **Aggregation window**: 5 minutos
4. Opcionalmente, filtra por nombres de ejecución o etiquetas concretos si solo quieres alertar sobre ciertas herramientas o cadenas

#### Configurar el webhook de Linear

Configura el webhook para crear una incidencia en Linear mediante su API.

**URL**

```text
https://api.linear.app/graphql
```

**Headers**

```json
{
  "Content-Type": "application/json",
  "Authorization": "your-linear-api-key"
}
```

**Plantilla del cuerpo de la petición (Request Body Template)**

```json
{
  "query": "mutation { issueCreate(input: { teamId: \"your-team-id\", title: \"LangSmith: Error rate spike detected\", description: \"Errors exceeded threshold. Alert rule: {{alert_rule_name}}. Triggered value: {{triggered_metric_value}}. Check LangSmith for details.\", priority: 1 }) { success issue { id url } } }"
}
```

Para encontrar tu `teamId`, ejecuta esta consulta en el explorador de la API de Linear o con curl:

```bash
curl -s https://api.linear.app/graphql \
  -H "Content-Type: application/json" \
  -H "Authorization: your-linear-api-key" \
  -d '{"query": "{ teams { nodes { id name } } }"}' | python3 -m json.tool
```

Haz clic en **Send Test Alert** para confirmar que aparece una incidencia de prueba en Linear.

#### Investigar errores

Cuando salta una alerta de errores, necesitas pasar de "algo se rompió" a "esta es la causa" rápido. Hay varias formas de investigar:

* **En la interfaz:** Filtra las ejecuciones por estado de error y la ventana de tiempo de la alerta. Abre una traza fallida y el árbol de trazas muestra exactamente qué paso falló, con las entradas y salidas completas de cada paso.
* **Con un agente de programación:** Herramientas como la CLI de LangSmith permiten a un agente de programación consultar tus trazas programáticamente, agrupar errores por tipo y sacar a la luz patrones que se te escaparían al ir traza por traza.

Los flujos de depuración se explican con más detalle en el curso **Building Reliable Agents**.

#### Paneles de errores

Más allá de la investigación de trazas individuales, LangSmith ofrece paneles preconstruidos que dan una vista rápida de las tendencias de error de tu proyecto.

* **Ejecuciones correctas vs. con error a lo largo del tiempo:** Ve el volumen global de ejecuciones que pasan y que fallan, lado a lado.
* **Tasa de error de trazas a lo largo del tiempo:** Sigue qué porcentaje de trazas falla y detecta tendencias o regresiones.
* **Tasa de error por tipo de herramienta:** Desglosa los errores según qué herramientas fallan más, para localizar las áreas problemáticas sin revisar trazas individuales.
* **Tasa de error por tipo de ejecución:** Ve las tasas de error por tipo de ejecución (chain, LLM, tool, etc.) para entender dónde se concentran los fallos.

### Alerta de latencia con webhook de Datadog

Las alertas de errores detectan fallos totales, pero tu agente también puede degradarse de formas que no producen errores. Una alerta de latencia te avisa cuando tu agente se está volviendo más lento. Quizá una herramienta agota el tiempo de espera, un proveedor de modelos está degradado o tu prompt ha crecido demasiado. Sea cual sea la causa, tus usuarios lo notan antes de que lo veas en los paneles, a menos que tengas una alerta.

#### ¿Por qué Datadog + LangSmith?

Las herramientas APM como Datadog y las herramientas de observabilidad de LLM como LangSmith son complementarias: cada una ve cosas que la otra no, y juntas te dan una cobertura completa.

Datadog rastrea métricas a nivel de infraestructura (CPU, memoria, red, salud de APIs descendentes) y las correlaciona en todo tu stack. LangSmith rastrea lo que ocurre *dentro* de las llamadas al LLM: los prompts, las completaciones, el uso de herramientas y los pasos de razonamiento. Cuando tu agente va lento, Datadog te dice si el cuello de botella está en tu infraestructura o en un servicio descendente, mientras que LangSmith te dice si el problema es un prompt inflado, un bucle de reintentos o una degradación del proveedor del modelo.

Al enviar las alertas de latencia de LangSmith a Datadog, tienes el rendimiento del agente junto a tus paneles APM existentes. Un ingeniero de guardia que investiga un pico de latencia puede ver tanto el evento de Datadog ("la latencia del agente de LangSmith superó los 10 s") como el contexto de infraestructura circundante en un solo lugar, sin cambiar de herramienta.

#### Crear la alerta

1. Ve a tu **Tracing Project** y haz clic en el **icono de Alerts** en la esquina superior derecha
2. Haz clic en **+ New Alert**
3. Elige **Latency** como métrica
4. Configura las condiciones:
   - **Threshold**: Define un valor según el tiempo de respuesta esperado de tu aplicación.
   - **Aggregation method**: Average
   - **Aggregation window**: 5 minutos
5. Opcionalmente, añade un **filtro**; por ejemplo, filtra solo las ejecuciones raíz si no quieres que los spans hijos disparen alertas

#### Configurar el webhook de Datadog

En la sección de notificaciones, selecciona **Webhook** y configúralo para enviar eventos a la API de Events de Datadog.

**URL**

```text
https://api.datadoghq.com/api/v1/events
```

Si tu instancia de Datadog está en la UE, usa `https://api.datadoghq.eu/api/v1/events` en su lugar.

**Headers**

```json
{
  "Content-Type": "application/json",
  "DD-API-KEY": "your-datadog-api-key"
}
```

> Guarda tu clave de API de Datadog como un **Workspace Secret** en LangSmith y referénciala en la cabecera. Esto facilita reutilizarla entre alertas.

**Plantilla del cuerpo de la petición (Request Body Template)**

```json
{
  "title": "LangSmith Latency Alert",
  "text": "Average latency exceeded threshold in project. Triggered value: {{triggered_metric_value}}ms, threshold: {{triggered_threshold}}ms.",
  "priority": "normal",
  "tags": ["source:langsmith", "alert_type:latency"],
  "alert_type": "warning"
}
```

Haz clic en **Send Test Alert** para verificar que el evento aparece en tu Events Explorer de Datadog.

#### Paneles de latencia

LangSmith también ofrece paneles preconstruidos para seguir las tendencias de latencia de tu proyecto:

* **Latencia de trazas:** Latencia de extremo a extremo de trazas completas a lo largo del tiempo.
* **Latencia de llamadas al LLM:** Latencia específica de las llamadas al LLM, para detectar ralentizaciones del proveedor del modelo.
* **Latencia por llamada a herramienta:** Latencia desglosada por herramienta, para identificar cuáles son cuellos de botella.
* **Latencia por tipo de ejecución:** Latencia desglosada por tipo de ejecución (chain, LLM, tool, etc.).

### Siguiente

Las alertas de errores y latencia detectan fallos evidentes: tu agente está roto o lento. Pero ¿y los casos en que el agente responde rápido y sin errores, y aun así el usuario está descontento? En la lección anterior configuraste el **seguimiento del sentimiento del usuario** para detectar los problemas que las métricas de errores y latencia pasan por alto. En la siguiente lección combinarás ambas señales con **pruebas A/B** para medir si tus correcciones realmente mejoran la experiencia.

---

## Pruebas A/B de versiones de prompt

Has identificado problemas de calidad mediante el seguimiento del sentimiento e Insights. Ahora quieres corregirlos, pero ¿cómo sabes que tu corrección es realmente mejor? Desplegar un prompt nuevo y esperar lo mejor no es una estrategia de monitorización. Necesitas **probar el cambio frente a la versión actual** con tráfico real y medir la diferencia.

La idea es simple: despliega dos versiones lado a lado, etiqueta cada ejecución con la versión que usó y compara los resultados en el panel. La etiqueta de metadatos es lo que lo hace funcionar. Te permite segmentar cada panel y filtrar por versión.

### Añadir metadatos a las ejecuciones

La clave de las pruebas A/B es etiquetar cada ejecución con la versión que usó. Añade una clave de metadatos (p. ej., `prompt_version`) al invocar tu agente:

```python
import random
import langsmith as ls

version = random.choice(["control", "variant"])

with ls.trace(
    name="support-agent",
    metadata={"prompt_version": version},
) as rt:
    response = run_agent(version, user_question)
    rt.end(outputs={"response": response})
```

Ahora cada traza lleva una etiqueta `prompt_version`. Tus evaluadores online (como la evaluación `user-sentiment`) puntuarán ambas versiones automáticamente, sin configuración adicional.

### Comparar versiones en el panel

En la pestaña **Monitor**, usa **Group by** `metadata.prompt_version` para ver ambas versiones lado a lado. Esto funciona en todos los gráficos del panel: tasas de error, latencia y puntuaciones de feedback. Obtienes una vista en tiempo real de cómo se comparan las dos versiones sin tener que filtrar de un lado a otro.

### Juntándolo todo

Este módulo ha construido un sistema completo de monitorización de calidad:

1. **El seguimiento del sentimiento del usuario** (lección 1) captura problemas de calidad que las métricas pasan por alto, mediante feedback explícito y sentimiento inferido
2. **Las alertas de errores y latencia** (lección 2) detectan problemas a nivel de infraestructura y los enrutan a Linear y Datadog
3. **Las pruebas A/B** (esta lección) te permiten comparar versiones de tu aplicación con tráfico real para medir si un cambio es realmente una mejora

Juntas, te dan cobertura completa: detectar los fallos según ocurren, entender la experiencia del usuario más allá de los errores y la latencia, y tomar decisiones basadas en datos al desplegar cambios.

---

## Laboratorio: monitorizar errores, latencia y sentimiento

En este laboratorio subirás un lote de trazas y usarás los paneles de LangSmith para determinar qué versión de la aplicación rindió mejor.

### Paso 1: Crear el evaluador user-sentiment

Si aún no lo has hecho, crea el evaluador online basado en hilos `user-sentiment` de la lección anterior. Puntuará automáticamente cada conversación como positiva o negativa cuando los hilos queden inactivos. Asegúrate de que el **thread idle time** de tu proyecto esté en **1 minuto** para no tener que esperar demasiado a ver resultados.

### Paso 2: Subir las trazas

Ejecuta este script para poblar tu proyecto. Las trazas se etiquetan con metadatos `app_version` (`A` o `B`) y se agrupan en hilos de conversación de varios turnos:

```bash
cd lca-production-monitoring/python/module-3
uv run python upload_traces.py --project ACME-quality
```

Una vez subidas, espera a que el evaluador `user-sentiment` puntúe los hilos a medida que queden inactivos.

### Paso 3: Comparar las dos versiones

Usa la pestaña **Monitor** para comparar la Versión A y la Versión B. Revisa los paneles de errores, latencia y puntuaciones de feedback para entender cómo difieren las dos versiones.

### Paso 4: Toma tu decisión

A partir de lo que observaste en los paneles, ¿qué versión se prefirió?

**Pregunta:** ¿Qué versión de la aplicación rindió mejor?

**A)** Se prefirió la Versión A por ser más rápida (la Versión B tuvo muchas llamadas a herramientas con error que dispararon su latencia)

**B)** Se prefirió la Versión A por ser más rápida (el tiempo de respuesta del LLM de la Versión B fue más lento, lo que disparó su latencia)

**C)** Aunque la Versión B fue más lenta, ambas versiones fueron recibidas más o menos igual

**Respuesta: A** ✅

La Versión B tuvo una alta tasa de llamadas a herramientas con error, lo que causó bucles de reintento y disparó su latencia global. La Versión A evitó esos errores y respondió más rápido como resultado. Los usuarios prefirieron la experiencia más rápida y fiable.

#### Recorrido del laboratorio

🎥 *Vídeo de la lección (Descript; sin transcripción accesible, no se resume):* https://share.descript.com/embed/pf7xcxhr1Zh

---

## Código fuente del repositorio

<details>
<summary><code>module-3/upload_traces.py</code></summary>

**`module-3/upload_traces.py`**

```python
"""Load traces JSON, shift timestamps to now, regenerate IDs, and upload.

Compared to the module-2 version, this script also remaps thread_id values
in extra.metadata so that threads remain consistent after ID regeneration.
"""

import json
from collections import defaultdict
from datetime import datetime, timezone

from dotenv import load_dotenv
load_dotenv()

from langsmith import Client, uuid7


def parse_dt(s: str | None) -> datetime | None:
    if s is None:
        return None
    dt = datetime.fromisoformat(s)
    if dt.tzinfo is not None:
        dt = dt.replace(tzinfo=None)
    return dt


def main():
    import argparse

    parser = argparse.ArgumentParser()
    parser.add_argument("--project", default="ACME-quality", help="Target project name")
    parser.add_argument("--input", default="module3_traces.json", help="Input file path")
    args = parser.parse_args()

    with open(args.input) as f:
        runs = json.load(f)

    print(f"Loaded {len(runs)} runs from {args.input}")

    # Calculate time shift so traces appear recent
    latest = max(parse_dt(r["start_time"]) for r in runs if r["start_time"])
    time_delta = datetime.now(timezone.utc).replace(tzinfo=None) - latest
    print(f"Shifting timestamps by: {time_delta}")

    # Build ID map (uuid7 for time-ordering)
    # For root runs, trace_id must equal id, so map both to the same uuid7.
    id_map = {}
    for run in runs:
        if run.get("parent_run_id") is None:
            root_new_id = str(uuid7())
            id_map[run["id"]] = root_new_id
            id_map[run["trace_id"]] = root_new_id
    for run in runs:
        for field in ("id", "parent_run_id"):
            old_id = run.get(field)
            if old_id and old_id not in id_map:
                id_map[old_id] = str(uuid7())

    # Build thread_id map (preserve grouping with new UUIDs)
    thread_map: dict[str, str] = {}
    for run in runs:
        md = (run.get("extra") or {}).get("metadata", {})
        old_thread = md.get("thread_id")
        if old_thread and old_thread not in thread_map:
            thread_map[old_thread] = str(uuid7())

    # Group runs by trace and transform
    traces = defaultdict(list)
    for run in runs:
        trace_id = id_map[run["trace_id"]]

        # Preserve original extra.metadata, remapping thread_id
        extra = dict(run.get("extra") or {})
        if "metadata" in extra:
            extra["metadata"] = dict(extra["metadata"])
            if "thread_id" in extra["metadata"]:
                extra["metadata"]["thread_id"] = thread_map[extra["metadata"]["thread_id"]]

        traces[trace_id].append({
            "id": id_map[run["id"]],
            "trace_id": trace_id,
            "dotted_order": None,  # populated below
            "parent_run_id": id_map.get(run["parent_run_id"]),
            "name": run["name"],
            "run_type": run["run_type"],
            "inputs": run["inputs"],
            "outputs": run.get("outputs"),
            "error": run.get("error"),
            "extra": extra,
            "tags": run.get("tags"),
            "start_time": parse_dt(run["start_time"]) + time_delta,
            "end_time": parse_dt(run["end_time"]) + time_delta if run.get("end_time") else None,
        })

    client = Client()
    print(f"Uploading {len(traces)} traces to project '{args.project}'...")

    for i, (trace_id, trace_runs) in enumerate(traces.items()):
        # Sort: root first, then children by start_time
        trace_runs.sort(key=lambda r: (r["parent_run_id"] is not None, r["start_time"]))

        # Build dotted_order for proper nesting
        dotted_orders = {}
        child_counters = defaultdict(int)
        for run in trace_runs:
            ts = run["start_time"].strftime("%Y%m%dT%H%M%S%f") + "Z"
            if run["parent_run_id"] is None:
                run["dotted_order"] = f"{ts}{run['id']}"
            else:
                parent_order = dotted_orders.get(run["parent_run_id"], "")
                run["dotted_order"] = f"{parent_order}.{ts}{run['id']}"
            dotted_orders[run["id"]] = run["dotted_order"]

        # Upload each run individually
        for run in trace_runs:
            client.create_run(
                id=run["id"],
                trace_id=run["trace_id"],
                dotted_order=run["dotted_order"],
                parent_run_id=run["parent_run_id"],
                name=run["name"],
                run_type=run["run_type"],
                inputs=run["inputs"],
                outputs=run.get("outputs"),
                error=run.get("error"),
                extra=run.get("extra"),
                tags=run.get("tags"),
                start_time=run["start_time"],
                end_time=run["end_time"],
                project_name=args.project,
            )

        if (i + 1) % 10 == 0:
            print(f"  Uploaded {i + 1}/{len(traces)} traces")

    # Wait for all background operations to complete
    print("Flushing...")
    client.flush()
    print("Done!")


if __name__ == "__main__":
    main()
```

</details>

---

## Checklist

- [ ] Feedback explícito con `create_feedback`; mejor binario (1/0) que escalas.
- [ ] Reglas del juez LLM: alcance estrecho, salida binaria/categórica, alinearlo con revisores humanos.
- [ ] Evaluador basado en hilos: se ejecuta cuando el hilo queda inactivo; ideal para satisfacción.
- [ ] Alerta de errores (Errored Runs, umbral 1, ventana 5 min) → webhook a Linear; alerta de latencia (media, 5 min) → webhook a Datadog.
- [ ] Guarda las claves como Workspace Secrets.
- [ ] Pruebas A/B: etiquetar cada ejecución con una clave de metadatos de versión y usar Group by en el panel.


## Siguiente

Módulo 4 · Monitorización de seguridad.

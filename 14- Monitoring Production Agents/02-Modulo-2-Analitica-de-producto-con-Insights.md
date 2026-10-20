# Módulo 2 · Analítica de producto con Insights

> **Curso:** Monitoring Production Agents (LangChain Academy)
> **Fuentes:** lecciones oficiales en texto (páginas de `langchain-ai.github.io/lca-lessons/production-monitoring/`, incrustadas en la plataforma) y repositorio público `langchain-ai/lca-production-monitoring` (commit `141c19e`, carpeta `python/`). Página: https://academy.langchain.com/courses/take/production-monitoring
> **Nota de fidelidad:** este curso se imparte con **lecciones en texto**. Los vídeos de Descript (laboratorios y capstone) se enlazan pero **sin transcripción accesible**, por lo que no se resumen; tampoco hay texto en los vídeos «Welcome», «Language Translation», introducciones de módulo en vídeo y «Conclusion». Se traduce la **versión en texto**. Los bloques de código, comandos y prompts van **sin modificar** (solo Python; no hay lecciones en TypeScript); los prompts de ejemplo y las salidas se dejan en inglés. Las imágenes no se incluyen. Las preguntas de test que aparecen dentro de los laboratorios sí se traducen, con su respuesta; **los cuestionarios de la plataforma (p. ej. el «Capstone Quiz») y las encuestas no se han leído ni se incluyen**.

## Introducción

Cómo Insights resume, agrupa e informa sobre lotes de trazas, categorías y subcategorías (descubiertas o propias), creación de informes (UI y SDK), programación recurrente y cierre del ciclo con colas de anotación y datasets. Contiene 3 textos: introducción, «Analyze Trends with Insights» y laboratorio.

**Ideas clave**
- Insights = resumir cada traza → agrupar los resúmenes → generar informe (hasta 1.000 trazas).
- Categorías (amplias) y subcategorías (granulares); puedes definir las tuyas para tener estructura consistente entre informes.
- Las preguntas guía («qué hace tu agente», «qué quieres aprender») enfocan el análisis.
- Un informe puede tardar hasta 30 minutos; programable (diario, semanal, cron) con rango de tiempo dinámico.
- Coste orientativo: 1–2 $ (OpenAI) o 3–4 $ (Anthropic) por 1.000 hilos.
- Cerrar el ciclo: subcategoría → cola de anotación → revisión humana → dataset → evaluación offline.
- Requiere plan Plus; la parte práctica es opcional.

> El repositorio incluye además `module-2/generate_module2_traces.py` (≈93 KB, generador de las trazas) y los JSON de datos; no se reproducen aquí por su tamaño.

---

## Introducción al Módulo 2: Analítica de producto con Insights

Cuando quieres saber qué hace tu agente, lees la traza. Pero cuando tienes cientos o miles de conversaciones al día, no puedes leerlas todas.

Necesitas entender lo que ocurre a un nivel más alto. ¿Sobre qué preguntan las personas? ¿Dónde tiene dificultades el agente? ¿Hay modos de fallo que ni se te ha ocurrido buscar?

Para eso sirve Insights. Es la herramienta de análisis de trazas de LangSmith. Apúntala a un lote de trazas y resume cada una, las agrupa por tema y genera un informe que destaca los patrones clave. En minutos en lugar de horas.

> **Nota:** Insights solo está disponible en organizaciones con plan Plus (39 $/mes).
> **No** necesitas hacer la parte práctica de este módulo para completar el curso. Puedes seguir las lecciones de texto o saltar directamente al Módulo 3.

### Qué aprenderás

En este módulo aprenderás a usar Insights para sacar a la luz tendencias en tus datos de producción. Cubrirás:

1. **Cómo funciona Insights** - El pipeline de tres pasos: resumir, agrupar (cluster) e informar
2. **Categorías y subcategorías** - Cómo dejar que Insights descubra patrones automáticamente, o definir tus propias categorías para un seguimiento consistente en el tiempo
3. **Crear y programar informes** - Cómo generar informes desde la interfaz o el SDK, y configurar informes recurrentes para seguir las tendencias semana a semana
4. **Cerrar el ciclo** - Cómo conectar los hallazgos con colas de anotación y datasets para evaluación offline

### Laboratorio

En el laboratorio crearás dos informes de Insights sobre el mismo conjunto de trazas de producción. Primero, un informe abierto que deja a Insights descubrir las categorías por sí mismo. Después, un informe guiado por categorías usando áreas de producto predefinidas. Compararás los dos enfoques para ver cómo cada uno saca a la luz señales distintas.

---

## Analizar tendencias con Insights

Leer trazas individuales te dice qué pasó en una sola conversación. Pero cuando tienes miles de conversaciones a la semana, necesitas una forma de alejar el zoom y entender los patrones de todas ellas. ¿Qué temas aparecen una y otra vez? ¿Dónde tienen dificultades los usuarios? ¿Qué ha cambiado desde el mes pasado?

Eso es lo que hace **Insights**. Toma un lote grande de trazas (hasta 1.000), lee y resume cada una, las agrupa en categorías y produce un informe que destaca las tendencias clave de tus datos. Es el análisis que harías a mano si tuvieras tiempo ilimitado, automatizado y a escala.

### Cómo funciona Insights

Insights procesa un lote de trazas en tres pasos:

1. **Resumir las trazas:** Cada traza se condensa en un resumen de una línea que captura lo ocurrido en esa ejecución. Para ello se usa un LLM que extrae la acción clave y el resultado de cada traza.
2. **Agrupar los resúmenes (cluster):** Otro LLM agrupa los resúmenes en clusters de comportamiento similar, sacando a la luz patrones comunes y modos de fallo en tus trazas.
3. **Generar el informe:** Se produce un informe a partir de los clusters, destacando hallazgos clave y conclusiones accionables que puedes usar para mejorar tu agente.

Este pipeline puede procesar cientos de trazas en minutos, dándote la misma calidad de análisis que obtendrías a mano, pero a escala.

*(Imagen: pipeline de Insights: resumir trazas, agrupar resúmenes, generar informe.)*

### Categorías y subcategorías

El informe organiza tus trazas en dos niveles de agrupación.

Las **categorías** son las agrupaciones más amplias. Si tu agente atiende preguntas de facturación, integraciones e incorporación (onboarding), Insights las descubrirá como categorías de primer nivel. Cada categoría muestra una barra de distribución y métricas agregadas (tasa de error, latencia, puntuaciones de feedback).

Las **subcategorías** son patrones más granulares dentro de cada categoría. Aquí está el verdadero valor. En lugar de saber solo que "integraciones es un tema frecuente", verás desgloses como "el 32 % trata de la caducidad de tokens OAuth, el 18 % de confusión con los límites de tasa y el 12 % pregunta cómo configurar webhooks".

#### Definir tus propias categorías

Por defecto, Insights descubre las categorías por sí mismo a partir de los patrones que existan en los datos. Pero también puedes **definir tus propias categorías** de antemano.

Es útil cuando ya conoces las áreas de producto o los grupos temáticos que importan a tu equipo. Por ejemplo, puedes definir categorías como `billing`, `onboarding`, `integrations`, `analytics` y `mobile_app`. Insights clasificará entonces cada traza en una de tus categorías (o la marcará como sin categoría) y descubrirá subcategorías dentro de cada una.

Las categorías personalizadas te dan una estructura consistente entre informes, lo que facilita comparar tendencias en el tiempo. Sin ellas, el agente podría etiquetar el mismo tema de forma distinta de un informe a otro.

### Crear un informe

Puedes crear informes desde la interfaz o programáticamente mediante el SDK. En ambos casos, las entradas clave son las mismas: un **filtro** opcional para acotar el análisis, **categorías personalizadas** opcionales y **preguntas guía** que le dicen a Insights qué buscar.

#### Preguntas guía

Las preguntas guía enfocan el análisis. Al crear un informe, responderás a:

* **¿Qué hace tu agente?** Por ejemplo: "Es un agente de soporte para desarrolladores que responde preguntas sobre nuestra suite de productos."
* **¿Qué quieres aprender?** Por ejemplo: "¿Qué preguntas concretas hacen los usuarios? ¿Dónde tienen dificultades? ¿Hay puntos de confusión comunes o errores recurrentes?"

Sé específico. Cuanto más enfocadas sean tus preguntas, más accionable será el informe.

#### Usar el SDK

Los informes pueden tardar hasta 30 minutos en completarse. Para la automatización, el SDK te permite generar informes programáticamente, lo que resulta útil para programar análisis periódicos:

```python
from langsmith import Client
import os

client = Client()

report = client.generate_insights(
    name="Product Trends - March 2026",
    instructions="What are users asking about? Where are they struggling? Are there common confusion points or recurring errors?",
    openai_api_key=os.environ["OPENAI_API_KEY"],
)
```

### Leer el informe

Un informe completado tiene tres capas:

**Resumen ejecutivo:** Los hallazgos principales en forma de párrafo, con porcentajes y referencias clicables a trazas de ejemplo. Aquí detectarás los titulares, como "el 32 % de las conversaciones implican errores de caducidad de tokens OAuth".

**Categorías de primer nivel:** Las agrupaciones más amplias, descubiertas automáticamente o coincidentes con las categorías personalizadas que definiste. Cada categoría muestra una barra de distribución y métricas agregadas.

**Subcategorías:** Patrones más granulares dentro de cada categoría de primer nivel. Haz clic en cualquier subcategoría para ver las trazas individuales que pertenecen a ella.

### Programar informes recurrentes

Los informes puntuales son útiles, pero el verdadero poder viene de ejecutarlos con una programación. Así puedes seguir cómo cambian los patrones con el tiempo.

En la configuración del informe, define una programación:

* **Diaria (Daily):** Se ejecuta cada día a las 8:00 UTC
* **Semanal en lunes (Weekly on Monday):** Se ejecuta cada lunes a las 8:00 UTC
* **Personalizada (Custom):** Introduce una expresión cron para otros intervalos

Cada informe usa un rango de tiempo dinámico (p. ej., "últimos 7 días"), de modo que obtienes una instantánea nueva cada vez que se ejecuta. Compara los informes semana a semana para detectar tendencias: ¿están disminuyendo los errores de OAuth tras actualizar la documentación? ¿Está surgiendo un nuevo punto de confusión?

> Guarda la configuración de tu informe para reutilizarla entre ejecuciones. Así te aseguras de mantener parámetros de análisis consistentes al comparar informes en el tiempo.

### Consideraciones de coste

Generar insights sobre 1.000 hilos suele costar entre 1 y 2 $ con modelos de OpenAI y entre 3 y 4 $ con modelos de Anthropic. Si ejecutas informes semanalmente, es un precio pequeño por analítica de producto automatizada con este nivel de detalle.

### Pasar trazas a colas de anotación

Cuando Insights saca a la luz una subcategoría concreta que merece investigarse (como "errores de caducidad de tokens OAuth"), puedes añadir esas trazas directamente a una **cola de anotación (annotation queue)** desde el informe. Así las conversaciones adecuadas llegan a las personas que pueden actuar sobre ellas.

Desde el informe, busca la subcategoría que quieres investigar y añade sus trazas a una cola de anotación nueva o existente. El equipo responsable de esa área puede entonces revisar las conversaciones, confirmar si el patrón es real y añadir feedback estructurado.

#### De la cola de anotación al dataset

Tras la revisión, los problemas confirmados se convierten en **ejemplos de dataset** para evaluaciones offline. El flujo es:

1. El equipo **revisa** las conversaciones en su cola de anotación, confirmando los problemas y añadiendo feedback estructurado
2. Las trazas se **añaden a un dataset** con salidas de referencia opcionales que reflejan el comportamiento correcto
3. Se construye una **evaluación offline** para detectar este fallo, de modo que cuando lo corrijas puedas verificar la corrección y evitar regresiones

> No saltes directamente de los insights a un dataset. La revisión humana primero confirma que el patrón es real y añade el feedback matizado (respuestas correctas, notas sobre casos límite) que hace que los ejemplos del dataset sean realmente útiles para las evaluaciones.

Esto cierra el ciclo: Insights te dice qué ocurre a escala, las colas de anotación ponen las conversaciones adecuadas delante de las personas adecuadas, y sus revisiones se retroalimentan para mejorar tu agente mediante evaluaciones offline.

---

## Laboratorio: analítica de producto con Insights

En este laboratorio explorarás dos formas de usar Insights para analítica de producto. Ambas parten del mismo lote de trazas, pero abordan el análisis desde direcciones opuestas.

> **Nota**: Insights no está disponible en el plan gratuito de LangSmith. Ten en cuenta además que la lección usará tu clave de API de LLM. En el momento de la grabación, con gpt-5 y gpt-5-nano, los costes de la lección fueron inferiores a tres dólares.
> **Nota**: ¡Asegúrate de tener tu API configurada antes de empezar la lección!

### Paso 1: Subir las trazas

Ejecuta el script de subida para poblar tu proyecto con trazas del agente de atención al cliente de ACME Industries:

```bash
cd lca-production-monitoring/python/module-2
uv run python upload_traces.py --project ACME-product-analytics
```

### Parte 1: Descubrimiento abierto

En esta parte crearás un informe sin categorías predefinidas y dejarás que Insights descubra lo que hay en los datos.

1. En tu **Tracing Project**, haz clic en **+ New** > **New Insights Report**
2. Ponle el nombre "General Customer Trends"
3. Responde a las preguntas guía:
   - **¿Qué hace tu agente?** "It's a customer support agent for ACME Industries."
   - **¿Qué quieres aprender?** "How are customers using the agent? What topics come up most?"
4. Haz clic en **Run job**

Cuando el informe termine, revisa las categorías y subcategorías que Insights descubrió. Fíjate en qué temas dominan y qué patrones emergen.

#### Recorrido del laboratorio

🎥 *Vídeo de la lección (Descript; sin transcripción accesible, no se resume):* https://share.descript.com/embed/klDfQM0CjvV

### Parte 2: Análisis guiado por categorías

Ahora ejecuta un segundo informe, esta vez definiendo de antemano las cinco líneas de producto de ACME como categorías.

1. Haz clic en **+ New** > **New Insights Report**
2. Ponle el nombre "Product Line Breakdown"
3. Responde a las preguntas guía:
   - **¿Qué hace tu agente?** "It's a customer support agent for ACME Industries."
   - **¿Qué quieres aprender?** "What specific questions are customers asking about each product line? Where are they struggling? Are there common confusion points?"
4. Haz clic en **Generate config** en lugar de Run job. Esto te lleva a la pestaña de **configuración manual**, donde tienes más control sobre el informe.
5. En **Categories**, define las cinco líneas de producto de ACME **más una categoría "None"** para recoger cualquier pregunta que no implique un producto concreto. Insights las usará como agrupaciones de primer nivel y descubrirá subcategorías dentro de cada una.
6. Revisa el **summary prompt** y los ajustes de **filter runs**. Verifica que este informe se ejecuta sobre 500 trazas de las últimas 24 horas.
7. Haz clic en **Run job**

Cuando el informe termine, compáralo con el primero. ¿Aprendiste algo nuevo de uno respecto al otro?

#### Comparar los informes

**Pregunta:** ¿De cuál de las líneas de producto de ACME hablan más los clientes?

**A)** Anvils (yunques)

**B)** Rocket Skates (patines cohete)

**C)** Giant Magnets (imanes gigantes)

**D)** Portable Holes (agujeros portátiles)

**E)** Earthquake Pills (píldoras de terremoto)

**Respuesta: A** ✅

Los yunques dominan el volumen de conversación. El informe guiado por categorías muestra que la mayoría de las preguntas de los clientes son sobre plazos de entrega de yunques, reclamaciones de garantía y guías de tallas.

**Pregunta:** ¿Qué tema aparece en la categoría 'None' que no encaja en ninguna línea de producto concreta?

**A)** Logística de envío

**B)** Preguntas sobre garantía

**C)** Gestión de cuentas

**D)** Solicitudes de devolución

**Respuesta: B** ✅

Si miras la categoría 'None' de tu informe, verás que está dominada por preguntas sobre garantía. No se asignan a una sola línea de producto, así que 'None' es donde acaban.

#### Recorrido del laboratorio

🎥 *Vídeo de la lección (Descript; sin transcripción accesible, no se resume):* https://share.descript.com/embed/rmm8sz1y5P0

---

## Código fuente del repositorio

<details>
<summary><code>module-2/upload_traces.py</code></summary>

**`module-2/upload_traces.py`**

```python
"""Load traces.json, shift timestamps to now, regenerate IDs, and upload."""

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
    parser.add_argument("--project", default="ACME-product-analytics", help="Target project name")
    parser.add_argument("--input", default="synthetic_traces.json", help="Input file path")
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

    # Group runs by trace and transform
    traces = defaultdict(list)
    for run in runs:
        trace_id = id_map[run["trace_id"]]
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
            "extra": run.get("extra") or {},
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

- [ ] Insights = resumir cada traza → agrupar los resúmenes → generar informe (hasta 1.000 trazas).
- [ ] Categorías (amplias) y subcategorías (granulares); puedes definir las tuyas para tener estructura consistente entre informes.
- [ ] Las preguntas guía («qué hace tu agente», «qué quieres aprender») enfocan el análisis.
- [ ] Un informe puede tardar hasta 30 minutos; programable (diario, semanal, cron) con rango de tiempo dinámico.
- [ ] Coste orientativo: 1–2 $ (OpenAI) o 3–4 $ (Anthropic) por 1.000 hilos.
- [ ] Cerrar el ciclo: subcategoría → cola de anotación → revisión humana → dataset → evaluación offline.
- [ ] Requiere plan Plus; la parte práctica es opcional.


## Siguiente

Módulo 3 · Monitorizar la calidad (sentimiento, errores y latencia, pruebas A/B).

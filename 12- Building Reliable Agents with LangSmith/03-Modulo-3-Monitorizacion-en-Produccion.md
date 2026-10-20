# Módulo 3 · Monitorización en producción (Deploy → Monitor)

> **Curso:** Building Reliable Agents with LangSmith (LangChain Academy)
> **Fuentes:** lecciones oficiales en texto (páginas de `langchain-ai.github.io/lca-lessons/reliable-agents/`, incrustadas en la plataforma) y repositorio `langchain-ai/lca-reliable-agents`. Página: https://academy.langchain.com/courses/take/building-reliable-agents
> **Nota de fidelidad:** este curso se imparte con **lecciones en texto**; algunas llevan un vídeo de Descript, cuyo enlace se indica pero **sin transcripción accesible** (no hay archivo de transcripciones), por lo que no se resumen. Tampoco hay transcripción de los vídeos «Course Introduction», «Getting Set Up (Video)», introducciones de módulo y «Conclusion». Aquí se traduce la **versión en texto**. Los bloques de código, comandos y prompts van **sin modificar** (solo la versión **Python**: se omite todo lo de TypeScript); los comentarios del código, nombres de dataset y salidas de ejemplo se dejan en inglés. Las capturas y diagramas no se incluyen (se indica con una nota en cursiva). Las encuestas de feedback de cada módulo no se incluyen.

## Introducción

El bucle externo del ADLC: Insights Agent para analizar trazas en bloque, evaluaciones online (sentimiento de usuario por hilo) y automatizaciones que enrutan trazas. Contiene 4 lecciones: «Production Monitoring», «Insights Agent», «Online Evals» y «Automations».

**Ideas clave**
- Con volumen real no se puede revisar cada traza: hacen falta formas sistemáticas de detectar lo importante.
- Insights Agent: resumir trazas (hasta 1.000), agrupar resúmenes en clústeres, generar un informe.
- Evaluaciones online puntúan cada traza (o un subconjunto) según entra; sentimiento de usuario con LLM como juez sobre conversaciones.
- Automatización = filtro + tasa de muestreo + acción (cola de anotación, dataset, webhook, retención).
- Patrones: pillar usuarios descontentos, construir dataset dorado, muestrear el 10 % del tráfico.

> El repositorio incluye también `module-3/lesson-2/generate_traces.py` (≈110 KB) y `synthetic_traces.json`, que no se reproducen aquí por su tamaño.

---

## Monitorización en producción

Has construido tu agente, escrito evaluaciones e iterado sobre los fallos. Pero hasta ahora has sido la única persona que lo usa.

Ahora toca ponerlo delante de gente real: *dogfooders* internos, beta testers, primeros usuarios. Ese paso es **Deploy** en el ADLC. Este curso no profundiza en las herramientas de despliegue (ejecución duradera, humano en el bucle, *sandboxes*, hubs de contexto), pero sí le importa mucho lo que produce el despliegue: tráfico real. Cientos y luego miles de trazas llegando a LangSmith.

Ahí empieza **Monitor**.

Monitor es el bucle externo del ADLC. Las cuatro fases siguen ejecutándose (Build, Test, Deploy, Monitor), pero la forma de *ejecutar* cada una tiene que evolucionar cuando hay usuarios reales. Con 20 casos de prueba podrías revisar tú mismo cada traza. Con 500 trazas no puedes. Necesitas formas sistemáticas de sacar a la luz lo que importa, detectar fallos automáticamente y seguir aprendiendo del uso real.

### En este módulo

Este módulo cubre las técnicas sobre las que se construye Monitor:

* **Insights Agent.** Analiza trazas en bloque para detectar patrones de uso y modos de fallo entre cientos de ejecuciones.
* **Evaluaciones online.** Puntúa automáticamente cada traza de producción según entra, dando señal continua sobre la calidad del agente.
* **Automatizaciones.** Actúa sobre esas puntuaciones filtrando y enrutando trazas: envía las de baja puntuación a revisión humana, añade las de alta calidad a datasets, y más.

Los artefactos de la fase Test que construiste en los Módulos 1 y 2 (trazas, datasets, evaluadores) se convierten en la infraestructura sobre la que funciona Monitor. Insights, evaluaciones online y automatizaciones son lo que permite que esa infraestructura escale al volumen de producción.

Ahora estás en el bucle externo del ADLC: **Deploy → Monitor → Build → Test** y vuelta a empezar. El comportamiento en producción pasa a ser la base de la siguiente ronda de trabajo de Build y Test. Ese bucle de feedback es lo que mantiene a los agentes mejorando con el tiempo.

### Preparación: poblar tu proyecto con trazas

Las lecciones de este módulo trabajan con un gran conjunto de trazas, del tipo que acumularías con beta testers o con tráfico de producción temprano. Hemos incluido un conjunto ya preparado de ~1.000 trazas que puedes subir a tu proyecto de LangSmith:

```bash
cd lca-reliable-agents/python/module-3/lesson-2
uv run python upload_traces.py
```

Esto sube las trazas a tu proyecto `default` de LangSmith. Si prefieres usar otro proyecto, pasa el indicador `--project`:

```bash
cd lca-reliable-agents/python/module-3/lesson-2
uv run python upload_traces.py --project my-project
```

---

## Escalar el análisis con el Insights Agent

Hasta ahora has estado analizando tus trazas manualmente. Ese análisis ha impulsado todo lo demás: depurar problemas en el Módulo 1, decidir qué convertir en datasets y evaluaciones en el Módulo 2 y orientar cada cambio de prompt o herramienta entre medias.

Es un trabajo muy valioso y no escala. Si tienes 500 trazas de beta testers y quieres entender cómo usa la gente tu agente, no vas a mirar cada una tú mismo.

Ahí entra el **Insights Agent**. Analiza automáticamente tus trazas para detectar patrones de uso, comportamientos comunes del agente y modos de fallo, sin que tengas que revisar manualmente miles de trazas. Piénsalo como la contrapartida en la fase Monitor de la revisión manual de trazas que hiciste en el Módulo 1: la misma actividad, ejecutada a escala de producción.

### Cómo funciona

El agente toma un gran lote de trazas (hasta 1.000) y las procesa en tres pasos:

1. **Resumir trazas.** Cada traza se condensa en un resumen de una línea que captura lo ocurrido en esa ejecución. Un LLM extrae la acción clave y el resultado de cada traza.
2. **Agrupar resúmenes (clustering).** Otro LLM agrupa los resúmenes en clústeres de comportamiento similar, sacando a la luz patrones comunes y modos de fallo en tus trazas.
3. **Generar el informe.** Se produce un informe a partir de los clústeres, destacando hallazgos clave y conclusiones accionables que puedes usar para mejorar tu agente.

Este pipeline puede procesar cientos de trazas en minutos, dándote la misma calidad de análisis que obtendrías manualmente, pero a escala de producción.

*(Imagen: pipeline del Insights Agent: resumir trazas, agrupar resúmenes, generar informe.)*

### Ejemplo 1: detectar patrones de uso

*(Vídeo de la lección: https://share.descript.com/view/5C3sGr9UpTx. No hay transcripción disponible.)*

### Ejemplo 2: descubrir modos de fallo comunes

*(Vídeo de la lección: https://share.descript.com/view/aUWsXksaP2U. No hay transcripción disponible.)*

### A continuación

El Insights Agent te da una forma de analizar trazas en bloque, pero sigue siendo algo que ejecutas bajo demanda. ¿Y si pudieras evaluar cada traza automáticamente según llega?

Ahí encajan las **evaluaciones online** en la fase Monitor del ADLC. En lugar de revisar trazas periódicamente o ejecutar análisis por lotes, las evaluaciones online puntúan cada traza en tiempo real mientras fluye por producción. Esto crea una señal de feedback continua que puedes usar para seguir la calidad, detectar regresiones y disparar acciones automáticas, todo sin intervención manual.

A continuación construiremos nuestra primera evaluación online y luego veremos cómo conectarla con una automatización para cerrar el bucle de vuelta a Build y Test.

---

## Evaluaciones online

Hasta ahora hemos ejecutado *evaluaciones offline*, lanzadas sobre un dataset cuando queremos probar métricas o regresiones. Esas viven en la fase Test del ADLC. Pero ¿qué pasa con las trazas que llegan a LangSmith cada segundo una vez desplegado tu agente?

Las *evaluaciones online* evalúan automáticamente cada traza (o un subconjunto) según se crean. Son el caballo de batalla de la fase Monitor.

En esta lección construiremos una evaluación online que mide el *sentimiento del usuario* a lo largo de una conversación entera, nuestra primera evaluación basada en hilos (*thread*) del curso.

**¿Por qué el sentimiento del usuario?**

Medir el sentimiento del usuario es analítica de producto básica, pero los enfoques tradicionales (puntuaciones NPS, cuestionarios, botones de me gusta/no me gusta) se sesgan mucho hacia los usuarios lo bastante motivados para dejar feedback (basta mirar las reseñas de aerolíneas en Trustpilot). Usar un LLM como juez sobre conversaciones reales nos da una imagen mucho más representativa de la satisfacción en toda nuestra base de usuarios.

### Crear evaluaciones online en LangSmith

Mira el tutorial siguiente para entender cómo crear evaluaciones online en LangSmith:

*(Vídeo de la lección: https://share.descript.com/view/VCleVZcBNDA. No hay transcripción disponible.)*

### Por qué importa

Las evaluaciones online adjuntan puntuaciones a cada traza automáticamente. Por sí solo es útil para dashboards, alertas y seguimiento de tendencias. Pero el verdadero valor llega a continuación: las **automatizaciones** te permiten filtrar y actuar sobre las trazas según esas puntuaciones.

Imagina miles de trazas llegando a diario. Las evaluaciones online puntúan cada una por sentimiento, corrección o lo que te importe. Luego las automatizaciones filtran por esas puntuaciones, enrutando las trazas de bajo sentimiento a una cola de revisión humana, añadiendo las de alta calidad a tu dataset dorado o marcando errores para investigarlos.

Así es la fase Monitor en la práctica: las evaluaciones online generan la señal, las automatizaciones actúan sobre ella. Juntas escalan a volúmenes de producción la revisión manual de trazas que hiciste en el Módulo 1, y devuelven al bucle Build y Test todo lo que merece aprenderse.

---

## Automatizaciones

Las evaluaciones online puntúan cada traza automáticamente. Pero las puntuaciones solas no ayudan si aún tienes que rebuscar entre miles de trazas para encontrar las que importan.

Las **automatizaciones** cierran este bucle. Permiten configurar reglas que filtran trazas por sus puntuaciones de evaluación (u otros criterios) y disparan acciones automáticamente, como enrutar trazas de baja puntuación a una cola de revisión humana o añadir las de alta calidad a un dataset. Así es como las evaluaciones online se vuelven accionables a escala.

Las automatizaciones son también lo que lleva el bucle externo del ADLC de vuelta al principio. En producción mejoras tu agente mejorando su rendimiento en los ejemplos donde lo hace mal. El primer paso es capturar esos ejemplos. Las evaluaciones online los identifican y las automatizaciones los capturan. Los ejemplos capturados pueden fluir directamente a un dataset, o a una cola de anotación donde humanos los revisan y promueven selectivamente los útiles. En cualquier caso, se convierten en materia prima para la siguiente ronda de Build (un cambio de prompt, un ajuste de herramienta, una nueva regla de orquestación) y de Test (volver a ejecutar evaluaciones contra un dataset que ahora incluye cómo es realmente la producción). Los ejemplos restantes te mantienen honesto: aseguran que el arreglo no rompió otra cosa.

*(Imagen: el ADLC: las automatizaciones devuelven Monitor a Build y Test.)*

### Cómo funcionan las automatizaciones

Cada automatización tiene tres partes:

| Componente | Qué hace |
| --- | --- |
| **Filtro** | Qué trazas coinciden (por feedback, estado de error, metadatos, etc.) |
| **Tasa de muestreo** | Qué porcentaje de las trazas coincidentes procesar (0–100 %) |
| **Acción** | Qué hacer con las trazas coincidentes |

Las acciones disponibles incluyen:

* **Añadir a una cola de anotación.** Envía trazas a revisión humana.
* **Añadir a un dataset.** Construye datasets de evaluación a partir de datos de producción.
* **Disparar un webhook.** Llama a servicios externos (para evaluaciones remotas).
* **Extender la retención de datos.** Conserva más tiempo las trazas importantes.

### Ejemplo: filtrar trazas de usuarios descontentos para revisión humana

*(Vídeo de la lección: https://share.descript.com/view/vvTMpb03INp. No hay transcripción disponible.)*

### Patrones comunes de automatización

Algunas automatizaciones que merece la pena configurar:

| Patrón | Filtro | Acción |
| --- | --- | --- |
| Pillar a usuarios descontentos | Filtro = sentimiento de usuario negativo | Cola de anotación |
| Construir un dataset dorado | Filtro = sentimiento de usuario positivo | Añadir a dataset |
| Muestrear el 10 % del tráfico | Sin filtro, 10 % de muestreo | Cola de anotación |

### Para terminar

Ese es el bucle completo: **Build → Test → Deploy → Monitor**, y de vuelta a Build. El objetivo nunca fue una prueba perfecta antes de desplegar. Es iterar por este bucle lo bastante rápido para que el comportamiento en producción impulse tu siguiente ronda.

*(Imagen: el Agent Development Lifecycle.)*

### Adónde ir después

Este curso trataba del lado **Test**: evaluaciones lo bastante buenas para desplegar con confianza. Cubrimos de **Monitor** lo justo para cerrar el bucle, pero hay más cosas al ejecutar un agente en producción, desde el seguimiento de costes hasta dashboards y alertas.

Para eso, combina este curso con el curso [**Production Monitoring**](https://langchain-ai.github.io/lca-lessons/production-monitoring/module-0/Getting_Started_python) de LangChain Academy.

---

## Código fuente del repositorio

<details>
<summary><code>module-3/lesson-2/upload_traces.py</code></summary>

**`module-3/lesson-2/upload_traces.py`**

```python
"""Load traces.json, shift timestamps to now, regenerate IDs, and upload via RunTree."""

import json
from collections import defaultdict
from datetime import datetime, timezone

from dotenv import load_dotenv
load_dotenv()

from langsmith import Client, uuid7
from langsmith.run_trees import RunTree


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
    parser.add_argument("--project", default="default", help="Target project name")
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
    id_map = {}
    for run in runs:
        for field in ("id", "trace_id", "parent_run_id"):
            old_id = run.get(field)
            if old_id and old_id not in id_map:
                id_map[old_id] = str(uuid7())

    # Group runs by trace and transform
    traces = defaultdict(list)
    for run in runs:
        traces[run["trace_id"]].append({
            "id": id_map[run["id"]],
            "parent_run_id": id_map.get(run["parent_run_id"]),
            "name": run["name"],
            "run_type": run["run_type"],
            "inputs": run["inputs"],
            "outputs": run.get("outputs"),
            "error": run.get("error"),
            "extra": run.get("extra"),
            "tags": run.get("tags"),
            "start_time": parse_dt(run["start_time"]) + time_delta,
            "end_time": parse_dt(run["end_time"]) + time_delta if run.get("end_time") else None,
        })

    client = Client()
    print(f"Uploading {len(traces)} traces to project '{args.project}'...")

    for i, trace_runs in enumerate(traces.values()):
        # Sort by start_time, root first (no parent)
        trace_runs.sort(key=lambda r: (r["parent_run_id"] is not None, r["start_time"]))

        tree_map = {}
        root_tree = None

        for run in trace_runs:
            if run["parent_run_id"] is None:
                # Root run
                root_tree = RunTree(
                    id=run["id"],
                    name=run["name"],
                    run_type=run["run_type"],
                    inputs=run["inputs"],
                    start_time=run["start_time"],
                    extra=run.get("extra"),
                    tags=run.get("tags"),
                    project_name=args.project,
                    client=client,
                )
                tree_map[run["id"]] = root_tree
            else:
                # Child run
                parent = tree_map.get(run["parent_run_id"])
                if parent:
                    child = parent.create_child(
                        name=run["name"],
                        run_type=run["run_type"],
                        run_id=run["id"],
                        inputs=run["inputs"],
                        start_time=run["start_time"],
                        extra=run.get("extra"),
                        tags=run.get("tags"),
                    )
                    tree_map[run["id"]] = child

        # End all runs (children first)
        for run in reversed(trace_runs):
            tree = tree_map.get(run["id"])
            if tree:
                tree.end(outputs=run.get("outputs"), error=run.get("error"), end_time=run["end_time"])

        if root_tree:
            root_tree.post(exclude_child_runs=False)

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

- [ ] Con volumen real no se puede revisar cada traza: hacen falta formas sistemáticas de detectar lo importante.
- [ ] Insights Agent: resumir trazas (hasta 1.000), agrupar resúmenes en clústeres, generar un informe.
- [ ] Evaluaciones online puntúan cada traza (o un subconjunto) según entra; sentimiento de usuario con LLM como juez sobre conversaciones.
- [ ] Automatización = filtro + tasa de muestreo + acción (cola de anotación, dataset, webhook, retención).
- [ ] Patrones: pillar usuarios descontentos, construir dataset dorado, muestrear el 10 % del tráfico.


## Siguiente

Fin del curso 12.

# Módulo 1 · Monitorización del coste

> **Curso:** Monitoring Production Agents (LangChain Academy)
> **Fuentes:** lecciones oficiales en texto (páginas de `langchain-ai.github.io/lca-lessons/production-monitoring/`, incrustadas en la plataforma) y repositorio público `langchain-ai/lca-production-monitoring` (commit `141c19e`, carpeta `python/`). Página: https://academy.langchain.com/courses/take/production-monitoring
> **Nota de fidelidad:** este curso se imparte con **lecciones en texto**. Los vídeos de Descript (laboratorios y capstone) se enlazan pero **sin transcripción accesible**, por lo que no se resumen; tampoco hay texto en los vídeos «Welcome», «Language Translation», introducciones de módulo en vídeo y «Conclusion». Se traduce la **versión en texto**. Los bloques de código, comandos y prompts van **sin modificar** (solo Python; no hay lecciones en TypeScript); los prompts de ejemplo y las salidas se dejan en inglés. Las imágenes no se incluyen. Las preguntas de test que aparecen dentro de los laboratorios sí se traducen, con su respuesta; **los cuestionarios de la plataforma (p. ej. el «Capstone Quiz») y las encuestas no se han leído ni se incluyen**.

## Introducción

Cómo LangSmith desglosa tokens y costes, cómo configura el seguimiento de costes (tabla de precios, captura automática, reporte manual y costes que no son de LLM) y dónde verlos en la interfaz; el laboratorio investiga un pico de coste y el gasto por cliente. Contiene 5 textos: introducción, «Token and Cost Breakdowns», «Setting Up Cost Tracking», «Viewing Costs in the UI» y laboratorio.

**Ideas clave**
- El uso se clasifica en entrada, salida y otros (herramientas, recuperación…); cada categoría tiene subtipos (lecturas de caché, razonamiento…).
- Coste de LLM = recuentos de tokens × precio de la tabla de precios de modelos (se casa por `ls_model_name` / `ls_provider` con un patrón regex).
- Los cambios de precios NO son retroactivos.
- Captura automática con LangChain, `@traceable` + OpenAI/Anthropic y los wrappers; manual con `usage_metadata` en los metadatos o en la salida.
- Costes que no son de LLM: `total_cost` dentro de `usage_metadata`.
- Se ve en el árbol de trazas, en las estadísticas del proyecto y en los paneles (con Group by sobre cualquier clave de metadatos).

> Los datos del laboratorio (`module-1/traces.json`, `module-1/200_traces_1hr_bursty_cost.json`) son archivos JSON grandes y no se reproducen aquí.

---

## Introducción al Módulo 1: Monitorización del coste

Los agentes pueden volverse caros muy rápido. Cada llamada a un modelo cuesta tokens, y esos tokens se acumulan, sobre todo cuando tu agente razona a través de problemas de varios pasos o atiende a miles de usuarios.

Lo difícil es que los costes no siempre son predecibles. Un pequeño cambio en un prompt puede aumentar el uso de tokens. Cambiar de modelo puede duplicar tu gasto de la noche a la mañana. Y un cliente de mucho volumen puede generar más coste del que esperas.

Si no lo estás rastreando, solo te enterarás cuando llegue la factura.

### Qué aprenderás

En este módulo configurarás el seguimiento de costes en LangSmith. Cubrirás:

1. **Desglose de tokens y costes** - Cómo LangSmith clasifica el uso en tokens de entrada, tokens de salida y otros costes
2. **Configurar el seguimiento de costes** - Cómo calcula LangSmith los costes por ti y cómo configurar el seguimiento para modelos personalizados
3. **Ver los costes en la interfaz** - Dónde encontrar los datos de coste en trazas, proyectos y paneles, y cómo desglosarlos por las dimensiones que importan, como cliente, modelo o entorno

### Laboratorio

En el laboratorio investigarás picos de coste reales y averiguarás qué los causó. Subirás trazas de producción, examinarás el panel de monitorización y compararás trazas entre ventanas de tiempo y segmentos de clientes para identificar la causa raíz.

---

## Desglose de tokens y costes

Construir agentes a escala introduce costes de uso no triviales y difíciles de rastrear. LangSmith registra automáticamente el uso de tokens y los costes de LLM de los principales proveedores, y también permite enviar datos de coste personalizados para cualquier componente adicional.

Esto te da una vista única y unificada de los costes de toda tu aplicación, lo que facilita monitorizar, entender y depurar tu gasto.

El uso de tokens y los costes se desglosan en tres categorías:

* **Entrada (Input)**: Tokens del prompt enviado al modelo. Los subtipos incluyen: lecturas de caché, tokens de texto, tokens de imagen, etc.
* **Salida (Output)**: Tokens generados en la respuesta del modelo. Los subtipos incluyen: tokens de razonamiento, tokens de texto, tokens de imagen, etc.
* **Otros (Other)**: Costes de llamadas a herramientas, pasos de recuperación o cualquier ejecución personalizada.

Puedes ver desgloses detallados pasando el cursor sobre las secciones de coste en la interfaz. Cuando están disponibles, cada sección se clasifica además por subtipo.

*(Imagen: desglose de costes en la interfaz.)*

Por ejemplo, en el desglose anterior puedes ver que los tokens de entrada suponen el 78 % del coste, con un desglose adicional que muestra cuántos de ellos fueron lecturas de caché. Los tokens de salida representan el 22 % restante, con los tokens de razonamiento desglosados por separado.

#### ¿Qué son las lecturas de caché?

Cuando haces llamadas repetidas a un LLM, partes de tu entrada suelen mantenerse iguales entre peticiones: el prompt del sistema, las definiciones de herramientas o los turnos anteriores de una conversación. El **prompt caching** permite a los proveedores almacenar estos prefijos repetidos para que no haya que reprocesarlos en cada llamada.

Cuando se reutiliza un prefijo en caché, esos tokens aparecen como **lecturas de caché** en tu desglose de tokens. Las lecturas de caché son bastante más baratas que los tokens de entrada normales, normalmente entre un 50 y un 90 % más baratas según el proveedor.

La mayoría de los grandes proveedores (OpenAI, Anthropic, Google) gestionan el prompt caching automáticamente. No necesitas configurar nada. Si tus peticiones comparten un prefijo común, el proveedor lo cacheará y verás el ahorro reflejado en tu desglose de costes de LangSmith.

---

## Configurar el seguimiento de costes

LangSmith rastrea los costes de dos categorías de ejecuciones:

1. Los **costes de LLM** se calculan a partir de los **recuentos de tokens** y los **precios por token** de la tabla de precios de modelos
2. Los **costes que no son de LLM** (llamadas a herramientas, peticiones de API, etc.) se rastrean pasando directamente un **valor de coste literal**

### Cómo funciona el cálculo del coste de LLM

Para las ejecuciones de LLM, LangSmith calcula los costes en tres pasos:

1. Se leen de la ejecución los **recuentos de tokens** (tokens de entrada, tokens de salida y cualquier subtipo como lecturas de caché o tokens de razonamiento)
2. Se identifican el **modelo y el proveedor** a partir de los metadatos de la ejecución (`ls_model_name` y `ls_provider`)
3. Se buscan los **precios por token** en la tabla de precios de modelos y se multiplican por los recuentos de tokens

Los datos de uso de tokens pueden llegar a LangSmith de forma automática (extraídos de la respuesta del modelo) o manual (definidos por tu código). En cualquier caso, LangSmith realiza el mismo cálculo de coste con la tabla de precios de modelos.

Para modelos con precios distintos según el tipo de token (p. ej., los tokens en caché cuestan menos que los tokens de entrada normales), LangSmith calcula los costes de forma voraz (greedy), del tipo de token más específico al menos específico. Por ejemplo, si tienes un precio de 2 $/1 M de tokens de entrada con un precio detallado de 1 $/1 M para los tokens de entrada `cache_read`:

```python
usage = {
    "input_tokens": 20,
    "input_token_details": {"cache_read": 5},
    "output_tokens": 10,
}

# LangSmith computes:
# cache_read cost first, then remaining input tokens at the default rate
input_cost = 5 * 1e-6 + (20 - 5) * 2e-6   # $0.000035
output_cost = 10 * 3e-6                     # $0.000030
total_cost = input_cost + output_cost        # $0.000065
```

#### Tabla de precios de modelos

La tabla de precios de modelos de LangSmith asocia nombres de modelo con sus precios por token. Puedes verla y gestionarla en los ajustes de tu workspace, en **Model Pricing**.

La tabla viene preconfigurada con los precios de la mayoría de los modelos de OpenAI, Anthropic y Gemini. También puedes:

* **Añadir precios para modelos personalizados** si usas un proveedor que las opciones por defecto no cubren
* **Sobrescribir los precios por defecto** si tienes tarifas negociadas o personalizadas
* **Especificar desgloses por tipo de token** para modelos con precios distintos según el tipo de token (p. ej., lecturas de caché, tokens de razonamiento)

Cada entrada de la tabla de precios incluye:

* **Model Name**: Nombre legible del modelo
* **Match Pattern**: Un patrón regex que se compara con los metadatos `ls_model_name` de tus ejecuciones
* **Provider**: Se compara con los metadatos `ls_provider` (opcional)
* **Input/Output Price**: Coste por 1 M de tokens
* **Model Activation Date**: Fecha desde la que se aplica el precio (opcional)

> Las actualizaciones de la tabla de precios de modelos **no** son retroactivas. Solo se aplican a las trazas registradas tras el cambio. LangSmith no admite actualmente rellenar con efecto retroactivo los cambios de precios.

#### Captura automática de tokens

En la mayoría de los casos, el seguimiento de tokens funciona sin configuración. LangSmith captura automáticamente el uso de tokens cuando:

* Llamas a LLM con **LangChain**
* Trazas llamadas a LLM de **OpenAI**, **Anthropic** o modelos **compatibles con OpenAI** con `@traceable`
* Usas los wrappers de LangSmith (`wrap_openai` / `wrap_anthropic`) para **OpenAI** o **Anthropic**

En estos casos no hace falta ninguna configuración adicional. LangSmith extrae los recuentos de tokens de la respuesta del modelo y los usa con la tabla de precios para calcular los costes.

#### Reporte manual de tokens

Para los modelos de los que LangSmith no puede extraer automáticamente el uso de tokens (p. ej., modelos no compatibles con OpenAI como Cohere o Mistral mediante sus APIs nativas), puedes reportar los recuentos de tokens manualmente. LangSmith usa entonces esos recuentos con la tabla de precios para calcular los costes, exactamente igual que con la captura automática.

Hay dos enfoques:

**A. Definir `usage_metadata` en los metadatos de la ejecución:**

```python
from langsmith import traceable, get_current_run_tree

@traceable(
    run_type="llm",
    metadata={"ls_provider": "my_provider", "ls_model_name": "my_model"}
)
def chat_model(messages: list):
    # Your model call here
    result = call_my_model(messages)

    # Attach token usage to the LangSmith run
    run = get_current_run_tree()
    run.set(usage_metadata={
        "input_tokens": 27,
        "output_tokens": 13,
        "total_tokens": 40,
        "input_token_details": {"cache_read": 10}
    })

    return result
```

**B. Devolver `usage_metadata` en la salida de tu función:**

```python
from langsmith import traceable

@traceable(
    run_type="llm",
    metadata={"ls_provider": "my_provider", "ls_model_name": "my_model"}
)
def chat_model(messages: list):
    return {
        "result": "Sure, what time would you like?",
        "usage_metadata": {
            "input_tokens": 27,
            "output_tokens": 13,
            "total_tokens": 40,
        },
    }
```

LangSmith extraerá automáticamente el `usage_metadata` de la salida.

### Rastrear costes que no son de LLM

A diferencia de las ejecuciones de LLM, donde LangSmith calcula el coste a partir de los recuentos de tokens y la tabla de precios, las ejecuciones que no son de LLM (llamadas a herramientas, pasos de recuperación, peticiones a APIs de terceros) requieren que pases directamente el **coste literal**. Usa el campo `total_cost` dentro de `usage_metadata`:

```python
from langsmith import traceable, get_current_run_tree

@traceable(run_type="tool", name="get_weather")
def get_weather(city: str):
    result = call_weather_api(city)

    # Attach cost for this tool call
    run = get_current_run_tree()
    run.set(usage_metadata={"total_cost": 0.0015})

    return result
```

Esto es útil cuando tu agente hace llamadas de pago (APIs de búsqueda, consultas a bases de datos, servicios de terceros) y quieres una visión completa del gasto por traza.

> **Para más detalles** sobre el seguimiento manual de costes y el esquema completo de `usage_metadata`, consulta la [documentación de seguimiento de costes de LangSmith](https://docs.langchain.com/langsmith/cost-tracking).

---

## Ver los costes en la interfaz

Una vez configurado el seguimiento de costes, puedes explorar el uso y el gasto en tres lugares de la interfaz de LangSmith.

### En el árbol de trazas

El árbol de trazas muestra la vista más detallada del uso de tokens y del coste de una única traza. Muestra:

* El uso total de toda la traza
* Valores agregados para cada ejecución padre
* Desgloses de tokens y costes para cada ejecución hija

Abre cualquier ejecución dentro de un proyecto de trazado para ver su árbol de trazas.

### En las estadísticas del proyecto

El panel de estadísticas del proyecto muestra el uso total de tokens y el coste de todas las trazas de un proyecto. Esto da una visión de alto nivel del gasto global de tu proyecto.

### En los paneles (dashboards)

Todo proyecto de trazado viene con un panel preconstruido que muestra los costes totales y un desglose del coste por tokens de entrada y de salida. Es la forma más rápida de detectar tendencias de coste sin ninguna configuración.

También puedes **agrupar por (Group by)** cualquier clave de metadatos en los paneles preconstruidos. Cualquier información que guardes en los metadatos de la traza (ID de cliente, versión de la aplicación para pruebas A/B, entorno, etc.) puede compararse y visualizarse así. Es la forma más sencilla de desglosar los costes por dimensiones que tú controlas.

---

## Laboratorio: monitorizar los costes

En este laboratorio subirás trazas a un proyecto de LangSmith y usarás el panel de monitorización para investigar dos escenarios: un pico repentino del coste por traza y un desglose del gasto por clientes.

### Paso 1: Subir las trazas

Ejecuta el script de subida para poblar tu proyecto. Las trazas abarcan aproximadamente una hora de tráfico e incluyen un campo de metadatos `customer` en cada traza.

```bash
cd lca-production-monitoring/python/module-1
uv run python upload_traces.py --project ACME-cost
```

### Parte 1: Investigar un pico de coste

Abre el proyecto **ACME-cost** en LangSmith y ve a la pestaña **Monitor**. Mira el gráfico del **coste mediano por traza**. Deberías ver un pico claro a mitad de la hora.

#### Paso 2: Identificar la causa

Investiga el pico. Mira las trazas de esa ventana de tiempo y compáralas con las anteriores y posteriores. ¿Qué cambió?

**Pregunta:** ¿Qué causó el pico en el coste por traza?

**A)** El agente recurrió a un modelo más caro

**B)** Un bucle de llamadas a herramientas hizo que las trazas usaran muchos más tokens

**C)** El modelo dejó de usar prompt caching, lo que aumentó los costes de los tokens de entrada

**D)** El aumento del volumen de tráfico elevó el coste por traza

**Respuesta: A** ✅

Durante la ventana del pico, el agente pasó de gpt-5-nano a gpt-5-mini, un modelo más caro. Puedes confirmarlo mirando el nombre del modelo en los metadatos de las ejecuciones de LLM de las trazas de ese intervalo. Las demás opciones (bucles de llamadas a herramientas, pérdida del prompt caching, volumen de tráfico) se verían de forma distinta en los datos.

#### Recorrido del laboratorio

🎥 *Vídeo de la lección (Descript; sin transcripción accesible, no se resume):* https://share.descript.com/embed/pijfM8fWsz5

### Parte 2: Desglose del coste por cliente

#### Paso 3: Comparar los costes por cliente

Usa la pestaña **Monitor** y **agrupa por (Group by)** la clave de metadatos `customer` para ver un desglose del gasto por cliente.

#### Paso 4: Identificar al mayor gastador

Mira tu gráfico e identifica cuál de los tres clientes enterprise (alpha, bravo, gamma) tiene el coste total más alto.

**Pregunta:** ¿Qué cliente enterprise tiene el coste total más alto?

**A)** alpha

**B)** bravo

**C)** gamma

**Respuesta: B** ✅

Bravo tiene el coste total más alto. Investiga sus trazas para averiguar por qué.

#### Paso 5: Investigar por qué

Investiga por qué los costes del mayor gastador son más altos que los de otros clientes.

**Pregunta:** ¿Qué impulsa el alto coste del mayor gastador?

**A)** Mayor volumen: envían bastantes más peticiones que otros clientes

**B)** Consultas más caras: sus trazas individuales cuestan más de media

**C)** No concluyente: es un poco de ambas cosas

**Respuesta: A** ✅

Las trazas individuales del mayor gastador cuestan aproximadamente lo mismo que las de otros clientes enterprise, pero envía bastantes más peticiones. El mayor volumen de trazas es lo que eleva su gasto total por encima del resto.

#### Recorrido del laboratorio

🎥 *Vídeo de la lección (Descript; sin transcripción accesible, no se resume):* https://share.descript.com/embed/gr5Yqf1lgHg

---

## Código fuente del repositorio

<details>
<summary><code>module-1/upload_traces.py</code></summary>

**`module-1/upload_traces.py`**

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
    parser.add_argument("--project", default="ACME-cost", help="Target project name")
    parser.add_argument("--input", default="traces.json", help="Input file path")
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

<details>
<summary><code>module-1/upload_traces_nested_bulk.py</code></summary>

**`module-1/upload_traces_nested_bulk.py`**

```python
"""Upload traces JSON to LangSmith with proper nested run support.

Uses batch_ingest_runs for fast bulk upload. Shifts timestamps to within
the last hour, regenerates IDs, and tags all runs with a timestamped tag.

Usage:
    uv run python upload_traces_nested_bulk.py --input 200_traces_1hr_bursty.json -p lca-temp-tracing
    uv run python upload_traces_nested_bulk.py --input traces.json -p my-project --tag my-custom-tag
"""

import argparse
import json
import time
from collections import defaultdict
from datetime import datetime, timezone, timedelta

from dotenv import load_dotenv
load_dotenv()

from langsmith import Client, uuid7


def parse_dt(s):
    if s is None:
        return None
    dt = datetime.fromisoformat(s)
    if dt.tzinfo is not None:
        dt = dt.replace(tzinfo=None)
    return dt


def to_dotted_ts(dt):
    return dt.strftime('%Y%m%dT%H%M%S') + f'{dt.microsecond:06d}' + 'Z'


def main():
    parser = argparse.ArgumentParser(description="Upload traces to LangSmith (bulk)")
    parser.add_argument("--input", required=True, help="Input JSON file path")
    parser.add_argument("-p", "--project", default="default", help="LangSmith project name")
    parser.add_argument("--tag", default=None, help="Custom tag (default: auto-generated with timestamp)")
    args = parser.parse_args()

    run_tag = args.tag or f'lca-upload-{datetime.now().strftime("%Y_%m_%d_%H%M%S")}'

    with open(args.input) as f:
        runs = json.load(f)

    print(f"Loaded {len(runs)} runs from {args.input}")
    print(f"Project: {args.project}")
    print(f"Tag: {run_tag}")

    # Shift timestamps so the latest run ends ~5 minutes ago
    latest = max(parse_dt(r["end_time"]) for r in runs if r.get("end_time"))
    shift = datetime.now(timezone.utc).replace(tzinfo=None) - latest - timedelta(minutes=5)
    print(f"Shifting timestamps by {shift}")

    # Build ID map with fresh uuid7s
    id_map = {}
    for run in runs:
        for field in ("id", "trace_id", "parent_run_id"):
            old_id = run.get(field)
            if old_id and old_id not in id_map:
                id_map[old_id] = str(uuid7())

    # Group by trace and apply transforms
    traces = defaultdict(list)
    for run in runs:
        new_start = parse_dt(run["start_time"]) + shift
        new_end = parse_dt(run["end_time"]) + shift if run.get("end_time") else None
        extra = run.get("extra") or {}
        metadata = extra.get("metadata") or {}
        if "LANGSMITH_PROJECT" in metadata:
            metadata["LANGSMITH_PROJECT"] = args.project
        traces[run["trace_id"]].append({
            "id": id_map[run["id"]],
            "trace_id": id_map[run["trace_id"]],
            "parent_run_id": id_map.get(run["parent_run_id"]),
            "name": run["name"],
            "run_type": run["run_type"],
            "inputs": run["inputs"],
            "outputs": run.get("outputs"),
            "error": run.get("error"),
            "extra": extra,
            "tags": [run_tag],
            "start_time": new_start,
            "end_time": new_end,
        })

    # Build dotted_order via BFS from root for each trace
    all_transformed = []
    for trace_runs in traces.values():
        root = [r for r in trace_runs if r["parent_run_id"] is None]
        if not root:
            continue
        root = root[0]
        root["dotted_order"] = f'{to_dotted_ts(root["start_time"])}{root["id"]}'

        children_of = defaultdict(list)
        for r in trace_runs:
            if r["parent_run_id"]:
                children_of[r["parent_run_id"]].append(r)

        queue = [root]
        while queue:
            node = queue.pop(0)
            for child in children_of.get(node["id"], []):
                child["dotted_order"] = f'{node["dotted_order"]}.{to_dotted_ts(child["start_time"])}{child["id"]}'
                queue.append(child)

        all_transformed.extend(trace_runs)

    # Build separate create and update lists for batch_ingest_runs.
    # Two-step create+update mimics native LangChain behavior so the
    # monitoring pipeline correctly indexes token/cost data.
    client = Client()
    total = len(all_transformed)
    print(f"Uploading {total} runs ({len(traces)} traces)...")

    create_list = []
    update_list = []
    for run in all_transformed:
        create_list.append({
            "id": run["id"],
            "trace_id": run["trace_id"],
            "dotted_order": run["dotted_order"],
            "parent_run_id": run["parent_run_id"],
            "name": run["name"],
            "run_type": run["run_type"],
            "inputs": run["inputs"],
            "extra": run.get("extra"),
            "tags": run["tags"],
            "start_time": run["start_time"],
            "session_name": args.project,
        })
        update_list.append({
            "id": run["id"],
            "trace_id": run["trace_id"],
            "dotted_order": run["dotted_order"],
            "parent_run_id": run["parent_run_id"],
            "extra": run.get("extra"),
            "outputs": run.get("outputs"),
            "error": run.get("error"),
            "end_time": run["end_time"],
        })

    t0 = time.time()
    batch_size = 250

    # Step 1: Send all creates
    print("Sending creates...")
    for i in range(0, total, batch_size):
        c_batch = create_list[i:i + batch_size]
        client.batch_ingest_runs(create=c_batch)
        print(f"  Created {min(i + batch_size, total)}/{total}")
    client.flush()

    # Step 2: Send all updates (outputs, end_time)
    print("Sending updates...")
    for i in range(0, total, batch_size):
        u_batch = update_list[i:i + batch_size]
        client.batch_ingest_runs(update=u_batch)
        print(f"  Updated {min(i + batch_size, total)}/{total}")
    print("Flushing...")
    client.flush()
    elapsed = time.time() - t0
    print(f"Done! Tag: {run_tag} ({elapsed:.1f}s)")


if __name__ == "__main__":
    main()
```

</details>

---

## Checklist

- [ ] El uso se clasifica en entrada, salida y otros (herramientas, recuperación…); cada categoría tiene subtipos (lecturas de caché, razonamiento…).
- [ ] Coste de LLM = recuentos de tokens × precio de la tabla de precios de modelos (se casa por `ls_model_name` / `ls_provider` con un patrón regex).
- [ ] Los cambios de precios NO son retroactivos.
- [ ] Captura automática con LangChain, `@traceable` + OpenAI/Anthropic y los wrappers; manual con `usage_metadata` en los metadatos o en la salida.
- [ ] Costes que no son de LLM: `total_cost` dentro de `usage_metadata`.
- [ ] Se ve en el árbol de trazas, en las estadísticas del proyecto y en los paneles (con Group by sobre cualquier clave de metadatos).


## Siguiente

Módulo 2 · Analítica de producto con Insights.

# Bienvenida y preparación · Quickstart: LangSmith Essentials

> **Curso:** Quickstart: LangSmith Essentials (LangChain Academy)
> **Fuentes:** lecciones oficiales del curso (páginas alojadas en `langchain-ai.github.io/lca-lessons/langsmith-essentials/`, incrustadas en la plataforma) y repositorio `langchain-ai/lca-langsmith-essentials`. Página del curso: https://academy.langchain.com/courses/take/quickstart-langsmith-essentials
> **Nota de fidelidad:** este curso se imparte con **lecciones en texto** (cada una con un vídeo de Descript al lado). **No hay archivo de transcripciones** ni transcripción accesible de los vídeos; por eso aquí se traduce la **versión en texto** de cada lección, que es lo que el curso publica. Los bloques de código, comandos y prompts van **sin modificar**; los comentarios del código y las salidas de ejemplo se dejan en inglés. Las capturas de pantalla no se incluyen (se indica con una nota en cursiva).

## Qué es este curso

Curso gratuito para llevar un agente (un asistente de pedidos de pizza, **LangSlice**) por todo el ciclo ADLC —Build, Test, Deploy, Monitor— usando LangSmith. Dos agentes equivalentes en el repo: `langgraph-agent` (los vídeos lo usan) y `claude-sdk-agent`.

| Módulo | Etapa | Lecciones |
|---|---|---|
| 0 | Bienvenida | Welcome (vídeo), Introduction to LangSmith, Getting Set Up |
| 1 | Build | What is Tracing?, Debugging with Studio, Capstone - Agent Observability |
| 2 | Test | Datasets and Offline Evals, Experiments, Capstone - Testing Your Agent Pre-Production |
| 3 | Deploy | Deployments |
| 4 | Monitor | Online Evaluators and Automations, Annotation Queues, Insights, Dashboards, Capstone - Monitoring in Production |
| 5 | Cerrar el bucle | Closing the Loop, Automating the ADLC with LangSmith Engine, Conclusion (vídeo) |

> **Sin texto accesible:** los vídeos «Welcome to the Course!» (2 min) y «Conclusion», que son vídeos sin versión en texto; no se resumen aquí. Cada lección de texto trae además su vídeo de Descript, pero no hay transcripción accesible (la transcripción que expone el reproductor está vacía), así que lo traducido es el texto de la lección.

## Preparación (resumen de la lección «Getting Set Up», traducida completa más abajo)

```bash
git clone https://github.com/langchain-ai/lca-langsmith-essentials
cd lca-langsmith-essentials
cp .env.example .env     # y rellena las claves
cd langgraph-agent
uv sync
uv run python check_setup.py
```

Necesitas: Python 3.11+ (lo instala `uv`), `uv`, cuenta gratuita de LangSmith, `LANGSMITH_API_KEY` y `OPENAI_API_KEY` (y la clave de OpenAI también como *workspace secret* en LangSmith).

`.env.example` del repo:

```env
# Copy to .env and fill in. .env is gitignored.

# LangSmith: tracing and observability
LANGSMITH_TRACING=true
LANGSMITH_API_KEY=lsv2_...
LANGSMITH_PROJECT=langslice-pizza-agent
# Non-US region? Uncomment your endpoint (else your API key won't authenticate):
# LANGSMITH_ENDPOINT=https://eu.api.smith.langchain.com    # GCP EU
# LANGSMITH_ENDPOINT=https://apac.api.smith.langchain.com  # GCP APAC

# Model provider API keys: set the one you're using
OPENAI_API_KEY=your-openai-api-key
# ANTHROPIC_API_KEY=your-anthropic-api-key
# GOOGLE_API_KEY=your-google-api-key

# App-level config: default dataset for the Module 2 evaluations
DATASET_NAME=langslice-dataset

# Optional overrides. Leave these commented to take the defaults shown.
# Uncommenting a line here makes the setup checker treat it as required.

# langgraph-agent
# PIZZA_AGENT_MODEL=openai:gpt-5-nano
# PIZZA_AGENT_REASONING_EFFORT=low

# claude-sdk-agent
# PIZZA_AGENT_CLAUDE_MODEL=claude-opus-5
# PIZZA_AGENT_CLAUDE_EFFORT=low
# EVAL_CONCURRENCY=2
```

<details>
<summary><code>langgraph-agent/check_setup.py</code></summary>

**`langgraph-agent/check_setup.py`**

```python
"""Setup checker: verifies your keys load and this project's packages installed.

The implementation lives in `env_utils.py` at the repo root, next to the `.env`
that both projects share. This file runs it with the repo root still as the
anchor for `.env`, while the interpreter stays this project's `.venv`, so the
package check reports on the project you ran it from.

    uv run python check_setup.py
"""
import runpy
from pathlib import Path

runpy.run_path(
    str(Path(__file__).resolve().parent.parent / "env_utils.py"),
    run_name="__main__",
)
```

</details>


## Adaptación a tu configuración (DeepSeek)

El agente obtiene su modelo con `init_chat_model` y el texto de la lección dice que se puede cambiar con `PIZZA_AGENT_MODEL` en `.env` («sin tocar el código»). Con tu configuración habitual sería `deepseek:deepseek-chat` (y `DEEPSEEK_API_KEY`).

> Es una **sugerencia mía, no del curso, y no la he probado**. El curso advierte de que con otros proveedores «las salidas no coincidirán línea por línea con las demos». Además, los evaluadores/jueces online de LangSmith usan el secreto `OPENAI_API_KEY` del workspace, así que esa clave sigue haciendo falta para el Módulo 4.

---

## Introducción a LangSmith

> En la página original hay un vídeo y una versión en texto; aquí se traduce la versión en texto.

### ¡Bienvenido!

¡Bienvenido a LangSmith Essentials! En este curso construiremos un agente y lo llevaremos hasta producción, usando LangSmith para construir, probar, desplegar y monitorizar nuestro agente en cada paso. Al terminar el curso habrás recorrido el ciclo de desarrollo completo.

### Tu agente es una caja negra

Los agentes rompen los hábitos de depuración que te enseñó el software ordinario.

Cuando el software tradicional falla, deja un rastro. Las entradas están acotadas, la misma entrada produce la misma salida, y un fallo te entrega una traza de pila que apunta a la línea de código culpable.

Los agentes no ofrecen nada de eso:

* **Las entradas no tienen límite.** El lenguaje natural no tiene un conjunto fijo de entradas válidas, así que no puedes anticipar cómo formularán una petición ni qué pedirán.
* **Las salidas varían.** Los LLM muestrean de forma probabilística, así que una misma pregunta puede dar respuestas distintas en ejecuciones consecutivas.
* **El razonamiento es invisible.** Una sola respuesta puede esconder una docena de llamadas a modelos y herramientas. El agente eligió las herramientas, el orden y qué hacer con cada resultado, y nada de eso llega al usuario.

Así que cuando un cliente dice que el agente estropeó su pedido, tienes un párrafo de texto y ni idea de qué paso anterior falló. Peor aún, un agente puede llegar a una respuesta plausible por un camino roto, de modo que una buena salida no es prueba de buen comportamiento. **No puedes depurar un agente solo a partir de su salida.**

**Pregunta:** ¿Por qué la salida final de un agente es una señal débil de si el agente se comportó correctamente?

**A)** Oculta las llamadas a modelos y herramientas que hay detrás, así que un fallo no tiene causa visible

**B)** Las salidas de un agente no son fiables en la primera ejecución y solo se estabilizan tras varias ejecuciones posteriores

**C)** Las salidas de un LLM no pueden almacenarse ni revisarse una vez termina la ejecución que las produjo

**D)** Los agentes devuelven datos estructurados en vez de texto legible, así que no hay nada útil que inspeccionar

**Respuesta: A** ✅

Una respuesta errónea no te dice qué paso la causó, y una correcta aún puede venir de un camino roto. Por eso el trazado, que registra cada paso que dio el agente, sostiene todo lo demás en este curso.

### El ciclo de vida de desarrollo de agentes

Hacer más pruebas antes del lanzamiento no te salvará, porque un espacio de entradas infinito no se puede cubrir de forma exhaustiva. En su lugar usamos un bucle que convierte cada fallo de producción en una mejora: el **Agent Development Lifecycle** (ciclo de vida de desarrollo de agentes), o **ADLC**.

*[Imagen: el bucle del ADLC, con Build, Test, Deploy y Monitor dispuestos en ciclo y Govern abarcando todo el bucle.]*

* **Build** (construir): da forma al prompt, las herramientas y la lógica del agente con el trazado activado desde la primera ejecución, para que cada paso sea visible.
* **Test** (probar): convierte «parece que funciona» en «sabemos que funciona» con datasets, evaluadores y experimentos que puntúan el comportamiento antes y después de un cambio.
* **Deploy** (desplegar): pon el agente delante de tráfico real, con el trazado aún activo, para que cada ejecución de producción quede registrada.
* **Monitor** (monitorizar): observa el comportamiento en vivo con evaluadores online, paneles y alertas, y convierte cada fallo en una nueva prueba y una corrección.

Ese último paso cierra una vuelta del bucle. Un fallo de producción se convierte en un ejemplo de dataset, un evaluador y una corrección, de modo que la siguiente ronda se protege contra él. Y mientras una lista de comprobación termina tras una pasada, el bucle sigue girando.

### Dónde encaja LangSmith

LangSmith es la plataforma sobre la que corre el bucle, y cada módulo de este curso cubre una etapa.

| Etapa | Qué haces en LangSmith | Módulo |
| --- | --- | --- |
| Build | Trazar cada ejecución y depurar de forma interactiva en Studio | Módulo 1 |
| Test | Construir datasets, escribir evaluadores, comparar experimentos | Módulo 2 |
| Deploy | Lanzar el agente y dirigir el tráfico real a un proyecto de trazado | Módulo 3 |
| Monitor | Evaluadores online, automatizaciones, colas de anotación, Insights, paneles | Módulo 4 |

El Módulo 5 cierra nuestra vuelta del bucle e introduce LangSmith Engine para automatizar todo el ADLC.

### Nuestro ejemplo recurrente: un agente de pedidos de pizza 🍕

*[Imagen: el agente de pedidos de pizza de LangSlice, dibujado como un robot con gorro de chef que sostiene una pizza y hace un pulgar arriba.]*

Un solo agente recorre todo el curso: un asistente de pedidos para LangSlice, una pizzería ficticia. Atiende preguntas sobre la carta en conversación normal, monta una pizza, añade complementos y confirma el pedido para reparto.

Tres cosas que debes saber de él.

**Tiene bugs 🪲.** Descubrirás el primero en una traza en el Módulo 1 y lo arreglarás en el Módulo 2. El segundo queda enterrado hasta el Módulo 4, cuando el tráfico en vivo lo saca a la luz. Encontrarlos es el ejercicio.

**El proyecto es agnóstico del framework.** La versión principal está construida con `create_agent` de LangChain, y entregamos una segunda versión construida con el Claude Agent SDK, porque LangSmith traza lo que ejecutes. Nada aquí te ata a un stack.

**El modelo también es intercambiable.** El agente obtiene su modelo de `init_chat_model`, que convierte una cadena con prefijo de proveedor como `openai:gpt-5-nano` en el modelo de chat correcto. Define `PIZZA_AGENT_MODEL` en tu `.env` para ejecutar el agente con otro proveedor sin tocar el código.

**No se requiere experiencia con agentes.** Si sabes leer Python y has llamado antes a una API de LLM, estás listo. Todo lo específico de agentes se introduce cuando aparece.

### Resumen

* Los agentes son **no deterministas**: entradas de lenguaje natural sin límite, salidas que varían de una ejecución a otra y un razonamiento que nunca ves.
* **No puedes depurar un agente solo con su salida.** Los fallos llegan sin traza de pila, y una respuesta plausible puede venir de un camino roto.
* El **ADLC** responde a eso con cuatro etapas, **Build**, **Test**, **Deploy** y **Monitor**, donde la producción alimenta la siguiente ronda.
* **LangSmith** es donde corre ese bucle, un módulo por etapa.
* Un único agente de pedidos de pizza recorre todo el curso, con sus bugs incluidos.

### Referencias

* [El Agent Development Lifecycle (blog de LangChain)](https://www.langchain.com/blog/the-agent-development-lifecycle)
* [No sabes lo que hará tu agente hasta que está en producción (blog de LangChain)](https://www.langchain.com/blog/production-monitoring)

### Siguiente

Continúa con la lección de preparación, donde creas una cuenta de LangSmith, consigues tus claves de API y haces funcionar el repo del curso en local.

---

## Preparación (Getting Set Up)

**Repositorio del curso:** [github.com/langchain-ai/lca-langsmith-essentials](https://github.com/langchain-ai/lca-langsmith-essentials)

### Qué necesitas

En esta lección clonamos el repo del curso, instalamos las herramientas y colocamos las claves. Con diez minutos ahora, el agente de pizza se ejecuta en tu máquina con el trazado ya activado.

* **Un navegador**, se recomienda Chrome
* **Python 3.11+**, que `uv` instala por ti
* **[uv](https://docs.astral.sh/uv/)**, el gestor de paquetes que usamos en todo el curso
* **Una cuenta de LangSmith**, donde llegarán tus trazas
* **Dos claves de API**: LangSmith y OpenAI

También querrás un **editor de código** para leer y ejecutar el código. Usamos VS Code (gratuito y multiplataforma), pero Cursor o el que ya uses funciona igual.

**¡Una cuenta gratuita de LangSmith basta para este curso!** Todo lo que hacemos cabe dentro de la cuota mensual de trazas del plan gratuito. Consulta el [desglose de precios de LangSmith](https://www.langchain.com/pricing-langsmith) si quieres los detalles.

### Clonar el repo

Clona el repo del curso y entra en él:

```
git clone --depth 1 https://github.com/langchain-ai/lca-langsmith-essentials.git
cd lca-langsmith-essentials
```

El primer archivo que necesitas es `.env.example`, una plantilla incluida en git que lista todas las variables que usa el curso y no contiene secretos. Cópiala a `.env`, que git ignora:

```
cp .env.example .env
```

Ahí guardarás tus claves de API.

### Las claves de API

Necesitas dos claves.

**`LANGSMITH_API_KEY`** envía las trazas del agente a tu cuenta para que podamos inspeccionarlas. Crea una cuenta en [LangSmith](https://smith.langchain.com/) si no la tienes, abre **Settings** en la parte inferior de la barra lateral izquierda, ve a **API Keys** y pulsa **+ API Key**. Tu clave empieza por `lsv2_`.

*[Imagen: la página de inicio de LangSmith con Settings marcado en la parte inferior de la barra lateral izquierda.]*

*[Imagen: la página de claves de API de Settings, con «API Keys» marcado en la barra lateral y el botón «+ API Key» marcado arriba a la derecha.]*

Copia la clave en cuanto aparezca, porque LangSmith no te la volverá a mostrar.

**`OPENAI_API_KEY`** permite que el agente llame a un modelo. [Crea una clave de API de OpenAI aquí](https://platform.openai.com/api-keys). Otros proveedores como Anthropic y Google también funcionan, pero las salidas no coincidirán línea por línea con las demos. Para seguir el curso lo más fielmente posible, quédate con OpenAI, que además es bastante barato para un proyecto de este tamaño.

**Nunca subas tus claves a git.** Viven en tu archivo `.env` local, que el repo ya mantiene fuera de git.

### Añadir tu clave de OpenAI a LangSmith

Tu archivo `.env` solo cubre el código que se ejecuta en tu máquina. Más adelante en el curso, es el propio LangSmith quien llama a un modelo, así que tu workspace necesita su propia copia de la clave.

Añádela como **workspace secret**:

1. En LangSmith, abre **Settings** en la parte inferior de la barra lateral izquierda.
2. En **Integrations**, pulsa **Provider secrets**.
3. En el panel **Workspace Secrets**, pulsa **+ Secret**.
4. Nómbrala `OPENAI_API_KEY`, pega la misma clave que pusiste en `.env` y guarda.

*[Imagen: la página Provider secrets de LangSmith, con el panel Workspace Secrets mostrando el botón + Secret y una entrada OPENAI_API_KEY.]*

Una vez guardada, verás `OPENAI_API_KEY` listada en **Workspace Secrets**, como en la captura anterior.

**Dos copias, una clave.** La misma clave de OpenAI va en dos sitios: tu `.env` local, que tu agente lee cuando se ejecuta en tu máquina, y los workspace secrets de LangSmith, que LangSmith lee cuando ejecuta evaluadores por ti.

### Rellenar tu .env

Abre el `.env` que creaste antes y pega tus claves. Poner `LANGSMITH_TRACING` a `true` es lo que realmente activa el trazado, así que no te saltes esa línea:

```
# LangSmith: tracing and observability
LANGSMITH_TRACING=true
LANGSMITH_API_KEY=lsv2_...
LANGSMITH_PROJECT=langslice-pizza-agent
# Non-US region? Uncomment your endpoint (else your API key won't authenticate):
# LANGSMITH_ENDPOINT=https://eu.api.smith.langchain.com    # GCP EU
# LANGSMITH_ENDPOINT=https://apac.api.smith.langchain.com  # GCP APAC

# Model provider API keys: set the one you're using
OPENAI_API_KEY=your-openai-api-key
# ANTHROPIC_API_KEY=your-anthropic-api-key
# GOOGLE_API_KEY=your-google-api-key

# App-level config: default dataset for the Module 2 evaluations
DATASET_NAME=langslice-dataset

# Optional overrides. Leave these commented to take the defaults shown.
# Uncommenting a line here makes the setup checker treat it as required.

# langgraph-agent
# PIZZA_AGENT_MODEL=openai:gpt-5-nano
# PIZZA_AGENT_REASONING_EFFORT=low

# claude-sdk-agent
# PIZZA_AGENT_CLAUDE_MODEL=claude-opus-5
# PIZZA_AGENT_CLAUDE_EFFORT=low
# EVAL_CONCURRENCY=2
```

Dos de esos nombres volverán a aparecer. `LANGSMITH_PROJECT` es el contenedor donde aterrizan tus trazas, y `DATASET_NAME` es el dataset que construimos y contra el que evaluamos en el Módulo 2. Deja ambos con sus valores por defecto para que tu workspace coincida con lo que ves en los vídeos.

Las líneas comentadas del final son sobrescrituras opcionales del modelo y la configuración del agente, agrupadas según la carpeta de agente que las lee. Si las dejas como están, obtienes los valores por defecto mostrados. Si descomentas una, `check_setup.py` empieza a tratarla como obligatoria, así que un valor vacío ahí aparecerá como ausente.

Este curso usa `load_dotenv(override=True)`, así que los valores de `.env` siempre ganan a las variables de entorno del sistema operativo.

### Por qué uv

`uv` es un gestor de paquetes de Python rápido. Instala la versión correcta de Python, crea el entorno virtual y trae todas las dependencias desde un único archivo de bloqueo, de modo que todos los que hacen este curso acaban con la misma configuración.

Instálalo con la línea para tu sistema:

```
# macOS / Linux
curl -LsSf https://astral.sh/uv/install.sh | sh

# macOS with Homebrew
brew install uv

# Windows (PowerShell)
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
```

Consulta la [documentación de instalación de uv](https://docs.astral.sh/uv/getting-started/installation/) para instrucciones completas.

### Instalar y verificar

El repo tiene dos carpetas de agente, `langgraph-agent` y `claude-sdk-agent`. Construyen el mismo agente de pizza sobre frameworks distintos y solo necesitas una. Cada una es su propio proyecto, con sus propias dependencias y su propio verificador de configuración, así que instalas desde dentro de la que elijas.

Los vídeos siguen `langgraph-agent`, así que es la que recomiendo configurar ahora:

```
cd langgraph-agent
uv sync
uv run python check_setup.py
```

Si tus claves se imprimen enmascaradas y nada dice `<not set>`, estás listo. Un `ModuleNotFoundError` significa que ejecutaste `python` a secas en vez de `uv run python`. Mira «Problemas de verificación» más abajo para el resto.

Si prefieres trabajar en `claude-sdk-agent`, haz `cd` a esa carpeta y ejecuta los mismos dos comandos. El Módulo 1 presenta ambos agentes y lo que tienen en común.

---

### Detalles de la configuración

#### Problemas de verificación

**ImportError al ejecutar check\_setup.py**

Si ves `ModuleNotFoundError: No module named 'dotenv'`, probablemente estás ejecutando Python fuera del entorno virtual.

**Solución:** usa `uv run python check_setup.py` (recomendado), o activa antes el entorno virtual de esa carpeta. Cada carpeta de agente tiene el suyo, así que desde la raíz del repo:
- macOS/Linux: `source langgraph-agent/.venv/bin/activate`
- Windows: `langgraph-agent\.venv\Scripts\activate`

**Una clave aparece como `<not set>`**

La clave existe en `.env.example` pero no tiene valor en tu archivo `.env`.

**Solución:** abre `.env` y rellena el valor que falta.

**Errores de trazado de LangSmith**

Si ves errores de trazado en ejecución, comprueba que en tu `.env` estén tanto `LANGSMITH_TRACING=true` como una `LANGSMITH_API_KEY` válida.

Si estás fuera de EE. UU., tu cuenta vive en un despliegue regional y el endpoint por defecto rechazará tu clave. Descomenta la línea `LANGSMITH_ENDPOINT` de tu región.

**Versión de Python incorrecta**

El curso requiere Python 3.11 o posterior.

**Solución:** ejecuta `uv sync` desde dentro de la carpeta del agente, que instala automáticamente la versión correcta de Python.

**Configuración en Windows**

Recomendamos ejecutar el curso mediante [WSL (Windows Subsystem for Linux)](https://learn.microsoft.com/en-us/windows/wsl/install). Así todos los comandos del curso coinciden exactamente con las instrucciones de macOS y Linux.

---

### Resumen

* Necesitas Chrome, Python 3.11+, uv, una cuenta de LangSmith y dos claves de API (LangSmith y OpenAI).
* Una **cuenta gratuita de LangSmith** cubre todo el curso.
* Clona el repo, copia `.env.example` a `.env` y rellena tus claves.
* Añade también `OPENAI_API_KEY` a tus **workspace secrets de LangSmith**, para que LangSmith pueda llamar a un modelo en tu nombre al ejecutar los evaluadores online y los trabajos de Insights del Módulo 4.
* **`LANGSMITH_TRACING=true`** es la línea que activa el trazado. Fuera de EE. UU., descomenta el `LANGSMITH_ENDPOINT` de tu región.
* Elige **una** carpeta de agente, entra con `cd`, y ejecuta `uv sync` y `uv run python check_setup.py` para confirmar la configuración antes de seguir. Los vídeos usan `langgraph-agent`.

### Referencias

* [Instalación de uv](https://docs.astral.sh/uv/getting-started/installation/)
* [Precios de LangSmith](https://www.langchain.com/pricing-langsmith)
* [Documentación de LangSmith](https://docs.langchain.com/langsmith/home)

### Siguiente

El Módulo 1 abre la etapa **Build**. Conoceremos al agente de pizza de LangSlice, enviaremos sus primeras ejecuciones a LangSmith y leeremos lo que realmente nos dice una traza.

---

## Siguiente

`01-Modulo-1-Observabilidad-Build.md`

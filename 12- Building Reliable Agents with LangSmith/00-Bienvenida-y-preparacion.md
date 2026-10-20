# Bienvenida y preparación · Building Reliable Agents with LangSmith

> **Curso:** Building Reliable Agents with LangSmith (LangChain Academy)
> **Fuentes:** lecciones oficiales en texto (páginas de `langchain-ai.github.io/lca-lessons/reliable-agents/`, incrustadas en la plataforma) y repositorio `langchain-ai/lca-reliable-agents`. Página: https://academy.langchain.com/courses/take/building-reliable-agents
> **Nota de fidelidad:** este curso se imparte con **lecciones en texto**; algunas llevan un vídeo de Descript, cuyo enlace se indica pero **sin transcripción accesible** (no hay archivo de transcripciones), por lo que no se resumen. Tampoco hay transcripción de los vídeos «Course Introduction», «Getting Set Up (Video)», introducciones de módulo y «Conclusion». Aquí se traduce la **versión en texto**. Los bloques de código, comandos y prompts van **sin modificar** (solo la versión **Python**: se omite todo lo de TypeScript); los comentarios del código, nombres de dataset y salidas de ejemplo se dejan en inglés. Las capturas y diagramas no se incluyen (se indica con una nota en cursiva). Las encuestas de feedback de cada módulo no se incluyen.

## Qué es este curso

Lleva un agente desde la primera ejecución hasta un sistema listo para producción mediante ciclos de mejora iterativos con LangSmith, centrado en las fases **Test** y **Monitor** del ADLC (Agent Development Lifecycle). El agente de ejemplo es **Emma**, de atención al cliente de OfficeFlow Supply Co., con versiones v0–v5.

| Módulo | Tema | Lecciones |
|---|---|---|
| 1 | Observabilidad y depuración | Observability, Tracing with LangSmith, Analyzing your Agent |
| 2 | Evaluación offline | Evaluating Agents, Creating Datasets, Running Experiments, Eval 1 código, Eval 2 LLM como juez, Eval 3 por pares |
| 3 | Monitorización en producción | Production Monitoring, Insights Agent, Online Evals, Automations |

## Preparación (lección oficial «Getting Set Up · Python»)

- Python **>=3.12, <=3.13** (en `pyproject.toml`), `uv` recomendado. El curso usa **scripts**, no notebooks.
- Claves: LangSmith y OpenAI (el curso usa sobre todo `gpt-5-nano`); Anthropic es opcional (generador de preguntas).

```bash
git clone https://github.com/langchain-ai/lca-reliable-agents
cd lca-reliable-agents/python
cp example.env .env      # añade tus claves
uv sync
uv run python env_utils.py   # verificación del entorno
```

`example.env` del repositorio (carpeta `python/`):

```env
# Required
OPENAI_API_KEY='your_openai_api_key_here'

# Optional, used by the question generator
ANTHROPIC_API_KEY='your_anthropic_api_key_here'

# Required for evaluation and tracing
LANGSMITH_API_KEY='your_langsmith_api_key_here'
LANGSMITH_TRACING=true
LANGSMITH_PROJECT=lca-reliable-agents
# Uncomment the following if you are on the EU instance:
#LANGSMITH_ENDPOINT=https://eu.api.smith.langchain.com
```

`pyproject.toml`:

```toml
[project]
name = "lca-reliable-agents"
version = "0.1.0"
description = "LangChain Academy: Building Reliable Agents"
readme = "README.md"
requires-python = ">=3.12, <=3.13"
dependencies = [
    "anthropic",
    "langsmith>=0.8.18",
    "langsmith-fetch>=0.3.1",
    "python-dotenv>=1.2.2",
    "numpy>=1.24.0",
    "openai>=2.14.0",
]
```

**Nota:** el repositorio `lca-reliable-agents` es público; la lección «Getting Set Up» da el comando `git clone` de arriba y dice que los scripts se ejecutan con `cd lca-reliable-agents/python/module-X/lesson-Y` + `uv run python ...`.

## El ciclo de vida del desarrollo de agentes

Prototipar un agente lleva una tarde. Lograr que funcione de forma *fiable* en producción es donde los equipos se atascan.

### Por qué es difícil la fiabilidad de los agentes

Dos hechos rompen el manual tradicional de pruebas de software:

* **Las entradas de los usuarios son infinitas.** No puedes enumerar todas las preguntas posibles.
* **Aunque pudieras, los agentes no son deterministas.** La misma entrada puede producir una llamada a herramienta o una respuesta distinta en la siguiente ejecución.

Por tanto no hay una lista finita de entradas ni una salida fija por entrada. No puedes llegar a la corrección solo con pruebas unitarias. Eso es lo que realmente frena los proyectos de agentes: la incertidumbre percibida sobre lo que pasará en producción.

### El truco es iterar rápido, no probar a la perfección

No puedes probar hasta alcanzar certeza, así que deja de intentarlo. En su lugar:

1. Prueba los errores obvios y protégete de regresiones.
2. Compara versiones con A/B cuando un cambio sea subjetivo.
3. **Despliega y monitoriza el comportamiento real lo antes posible.**

El tráfico de producción es la única verdad de referencia (*ground truth*) sobre cómo usan realmente tu agente los usuarios. Cuanto antes aprendas de él, antes mejora el agente. Ese bucle es el **Agent Development Lifecycle** (ADLC, ciclo de vida del desarrollo de agentes).

Son cuatro fases que se repiten continuamente: **Build, Test, Deploy, Monitor** (construir, probar, desplegar, monitorizar). **Govern** (gobernanza: coste, acceso, auditoría) las envuelve. El planteamiento completo está en la [entrada del ADLC](https://www.langchain.com/blog/the-agent-development-lifecycle) de LangChain.

### Las cuatro fases

**Build.** Terminas esta fase con un agente ejecutable: modelo, prompt, herramientas, orquestación. Frameworks como [LangChain](https://academy.langchain.com/courses/foundation-introduction-to-langchain-python), [LangGraph](https://academy.langchain.com/courses/langgraph-essentials-python) y [Deep Agents](https://academy.langchain.com/courses/foundation-introduction-to-deepagents) lo hacen rápido, y LangChain Academy tiene un curso de cada uno. Construir el agente en sí queda fuera de este curso, así que trae el tuyo o usa el nuestro.

**Test.** Dos modos que se mezclan durante el desarrollo:  
- *Manual*: ejecuta escenarios, lee trazas, depura. Cada arreglo vuelve directamente a Build. Aquí encuentras los primeros fallos.  
- *Sistemático*: convierte esos escenarios en datasets, escribe evaluadores, ejecuta experimentos. Ahora las mismas comprobaciones se disparan en cada cambio, detectando regresiones y permitiéndote comparar versiones del agente con A/B.

El objetivo de esta fase es la confianza.

**Deploy.** Poner el agente delante de usuarios reales. Hay mucho que considerar (ejecución duradera, humano en el bucle, *sandboxes*, un hub de contexto compartido), y no lo cubrimos en este curso. Para profundizar, mira el curso [**LangSmith Deployment**](https://academy.langchain.com/courses/langsmith-deployment) de LangChain Academy.

**Monitor.** Monitor es donde ves cómo rinde *realmente* tu agente, si el arreglo que desplegaste funcionó de verdad y si ha provocado una regresión que las pruebas no detectaron. Lo haces mediante:

* **Evaluaciones online** que puntúan cada traza (o un subconjunto muestreado) a medida que entra.
* **Insights**, que agrupan trazas para revelar patrones reales de uso.
* [**LangSmith Engine**](https://www.langchain.com/blog/introducing-langsmith-engine), que trabaja en segundo plano para sacar a la luz modos de fallo reales.
* **Dashboards y alertas**, que convierten esa señal en algo accionable.

Monitor es lo que hace iterativo todo el ADLC, devolviendo el comportamiento real a Build ↔ Test.

### Qué enseña este curso

**Cómo generar pruebas lo bastante buenas para desplegar con confianza, sabiendo que Monitor detectará lo que se te escapó.**

| Módulo | Fase del ADLC | Qué aprenderás |
| --- | --- | --- |
| **Módulo 1**: Observabilidad y depuración | Build ↔ Test | Trazar tu agente, encontrar fallos, depurar con LangSmith |
| **Módulo 2**: Evaluación offline | Test | Datasets, evaluadores, experimentos, comparaciones A/B |
| **Módulo 3**: Monitorización en producción | Deploy → Monitor | Insights, evaluaciones online, automatizaciones |

### Combínalo con Production Monitoring

Cubrimos Monitor lo justo para cerrar el bucle, no de forma exhaustiva. Para el panorama completo de producción (costes, dashboards, alertas, patrones operativos), combina este curso con el curso [**Production Monitoring**](https://langchain-ai.github.io/lca-lessons/production-monitoring/module-0/Getting_Started_python) de LangChain Academy. Juntos cubren todo el ADLC.

Empecemos haciendo observable tu agente.

## Building Reliable Agents · Python

### Introducción

¡Te damos la bienvenida al curso **Building Reliable Agents** de LangChain Academy!

---

### 🚀 Preparación

#### Requisitos previos

* Se recomienda el navegador Chrome.
* Python >=3.12, <=3.13 ([más información](#entornos-virtuales-de-python)).
* Un gestor de paquetes/proyectos: [uv](https://docs.astral.sh/uv/) (recomendado) o [pip](https://pypi.org/project/pip/).

#### Instalación

Descarga el repositorio del curso:

```bash
# Clone the repo (shallow — latest code only)
git clone --depth 1 https://github.com/langchain-ai/lca-reliable-agents.git
cd lca-reliable-agents/python
```

Haz una copia de `example.env`:

```bash
# Create .env file
cp example.env .env
```

Edita el archivo `.env` para incluir las claves siguientes ([más información](#proveedores-de-modelos)):

```bash
# Required
OPENAI_API_KEY='your_openai_api_key_here'

# Optional, used by the question generator
ANTHROPIC_API_KEY='your_anthropic_api_key_here'

# Required for evaluation and tracing
LANGSMITH_API_KEY='your_langsmith_api_key_here'
LANGSMITH_TRACING=true
LANGSMITH_PROJECT=lca-reliable-agents
# Uncomment the following if you are on the EU instance:
#LANGSMITH_ENDPOINT=https://eu.api.smith.langchain.com
```

Crea una cuenta de [LangSmith](https://smith.langchain.com/) y una clave de API.  
Consigue una clave de API de OpenAI [aquí](https://openai.com/index/openai-api/).  
Opcional: una clave de API de Anthropic [aquí](https://console.anthropic.com).

Crea un entorno virtual e instala las dependencias ([más información](#entornos-virtuales-de-python)).

Con uv (recomendado):

```bash
uv sync
```

Con pip:

```bash
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

#### Verificación de la preparación

Tras completar la preparación, recomendamos ejecutar este comando para verificar tu entorno:

Con uv:

```bash
uv run python env_utils.py
```

Con pip:

```bash
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
python env_utils.py
```

[Si el script detecta problemas, consulta la sección de más abajo.](#problemas-de-verificación)

#### Ejecución de scripts

Este curso usa scripts de Python (no notebooks).

Con uv (recomendado):

```bash
# Example: run the agent interactively
uv run python officeflow-agent/agent_v5.py

# Example: run an experiment
uv run python module-2/lesson-3/run_experiment.py
```

Con pip:

```bash
source .venv/bin/activate  # On Windows: .venv\Scripts\activate

# Example: run the agent interactively
python officeflow-agent/agent_v5.py

# Example: run an experiment
python module-2/lesson-3/run_experiment.py
```

#### Si usas agentes de código en el curso

Puedes darle a tu agente acceso a la documentación de LangSmith. Las instrucciones están [aquí](https://docs.langchain.com/use-these-docs).

### 🎓 Lecciones

#### Agente OfficeFlow

El curso construye un agente iterativo de atención al cliente (versiones v0–v6) para OfficeFlow Supply Co., con herramientas para consultas a base de datos y búsqueda en una base de conocimiento.

El curso recorre el Agent Development Lifecycle (ADLC), centrándose en **Test** (evaluación offline) y **Monitor** (observabilidad en producción), con el bucle fluido de depuración Build ↔ Test cubierto en el Módulo 1.

#### Módulo 1: Observabilidad y depuración (Build ↔ Test)

* **Lección 1 · Observability.** Por qué la depuración tradicional se queda corta con agentes de IA y cómo las herramientas de observabilidad llenan el hueco.
* **Lección 2 · Tracing with LangSmith.** Instrumenta tu agente para que cada llamada al LLM, invocación de herramienta y decisión quede capturada en una traza.
* **Lección 3 · Analyzing your Agent.** Usa trazas para recorrer escenarios del PRD, detectar fallos y depurar iterativamente tu agente a lo largo de varias versiones.

#### Módulo 2: Evaluación offline (Test)

* **Lección 1 · Evaluating Agents.** Por qué necesitas evaluaciones automáticas para seguir la calidad del agente en el tiempo y detectar regresiones durante el desarrollo.
* **Lección 2 · Creating Datasets.** Construye colecciones de entradas de prueba y salidas de referencia para una evaluación repetible.
* **Lección 3 · Running Experiments.** Conecta un objetivo, un dataset y evaluadores para ejecutar tu primer experimento en LangSmith.
* **Lección 4 · Eval 1: Code-based Eval.** Escribe evaluadores deterministas que funcionan como pruebas unitarias, comprobando uso de herramientas, forma de la salida y coincidencia de palabras clave.
* **Lección 5 · Eval 2: LLM-as-Judge.** Usa un LLM para evaluar criterios subjetivos difíciles de probar solo con código.
* **Lección 6 · Eval 3: Pairwise Evaluations.** Compara dos versiones del agente lado a lado para medir cuál rinde mejor.

#### Módulo 3: Monitorización en producción (Deploy → Monitor)

* **Lección 1 · Production Monitoring.** Transición de las pruebas internas a usuarios reales, y técnicas necesarias para observar y evaluar a escala de producción.
* **Lección 2 · Insights Agent.** Analiza automáticamente trazas a escala para detectar patrones de uso y modos de fallo entre cientos de trazas.
* **Lección 3 · Online Evals.** Puntúa automáticamente cada traza de producción según entra, dando señal continua sobre la calidad del agente.
* **Lección 4 · Automations.** Enruta trazas según sus puntuaciones, cerrando el bucle de Monitor de vuelta a Build y Test.

### 📖 Recursos relacionados

#### Problemas de verificación

**Qué comprueba la verificación:**  
- ✅ Ubicación y versión del ejecutable de Python (debe ser >=3.12, <=3.13)  
- ✅ Que el entorno virtual está correctamente activado  
- ✅ Que los paquetes necesarios están instalados con las versiones correctas  
- ✅ Que los paquetes están en el site-packages de la versión de Python correcta  
- ✅ Que las variables de entorno (claves de API) están bien configuradas

**Problemas de configuración y soluciones:**

ImportError al ejecutar `env_utils.py`

Si ves un error como `ModuleNotFoundError: No module named 'dotenv'`, probablemente estás ejecutando Python fuera del entorno virtual.

**Solución:**  
- Usa `uv run python xxx.py` (recomendado), o  
- Activa primero el entorno virtual:  
- macOS/Linux: `source .venv/bin/activate`  
- Windows: `.venv\Scripts\activate`

Conflictos de variables de entorno

Si ves un aviso «ENVIRONMENT VARIABLE CONFLICTS DETECTED», tienes claves de API definidas en tu entorno del sistema que difieren de tu archivo `.env`. Como `load_dotenv()` no sobrescribe variables existentes por defecto, se usarán los valores del sistema.

**Soluciones:**  
1. Elimina las variables de entorno del sistema en conflicto (el aviso da los comandos).  
2. Usa `load_dotenv(override=True)` en tus scripts para que prevalezcan los valores de `.env`.  
3. Actualiza tu archivo `.env` para que coincida con el entorno del sistema.

Errores de trazado de LangSmith

Si ves «LANGSMITH_TRACING is enabled but LANGSMITH_API_KEY still has the example/placeholder value», debes poner una clave de API de LangSmith válida en tu `.env`.

Versión de Python incorrecta

Si ves un aviso de que la versión de Python no cumple los requisitos, necesitas Python >=3.12 y <=3.13.

**Solución:**  
- Si usas `uv`: ejecuta `uv sync`, que instalará automáticamente la versión correcta de Python.  
- Si usas pip: instala Python 3.12 o 3.13 con [pyenv](#entornos-virtuales-de-python) o desde [python.org](https://www.python.org/downloads/).

#### Entornos virtuales de Python

Gestionar tu versión de Python suele hacerse mejor con entornos virtuales. Así puedes elegir una versión de Python para el curso independiente de la del sistema.

Con uv (recomendado):  
`uv` instalará en `.venv` una versión de Python compatible con las versiones especificadas en el `pyproject.toml` al ejecutar el `uv sync` indicado arriba, y la usará al invocar con `uv run`. Para más información, consulta [uv](https://docs.astral.sh/uv/).

Con pyenv + pip:

Si usas pip en vez de uv, quizá prefieras pyenv para gestionar tus versiones de Python. Para más información, consulta [pyenv](https://github.com/pyenv/pyenv).

```bash
pyenv install 3.13
pyenv local 3.13
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

#### Proveedores de modelos

Si no tienes una clave de API de OpenAI, puedes registrarte [aquí](https://openai.com/index/openai-api/). El curso usa principalmente gpt-5-nano, que es muy barato.  
También puedes obtener claves adicionales para [Anthropic](https://console.anthropic.com).

Este curso se ha creado con modelos y proveedores concretos. Puedes usar otros, pero tendrás que actualizar las claves de API en el `.env` y hacer algunos cambios necesarios en el código. LangChain admite muchos proveedores de modelos de chat [aquí](https://docs.langchain.com/oss/python/integrations/providers/all_providers).

#### Primeros pasos con LangSmith

* Crea una cuenta de [LangSmith](https://smith.langchain.com/).
* Crea una clave de API de LangSmith.

*(Capturas de pantalla del panel de LangSmith y de las claves de API; no se incluyen.)*

* Actualiza el `.env` que creaste con tu nueva clave de API de LangSmith.
* Comprueba que `LANGSMITH_TRACING=true` está en tu `.env`.

Para más información sobre LangSmith, consulta la [documentación](https://docs.langchain.com/langsmith/home).

**Nota:** Si activas el trazado de LangSmith con `LANGSMITH_TRACING=true` en tu `.env`, asegúrate de tener una `LANGSMITH_API_KEY` válida. El script de verificación (`env_utils.py`) te avisará si el trazado está activado sin una clave válida.

#### Variables de entorno

Este curso usa el módulo [dotenv](https://pypi.org/project/python-dotenv) para leer los pares clave-valor del `.env` y fijarlos en el entorno de tus scripts. No hace falta definirlas globalmente en tu sistema.

**Nota:** Si ya tienes claves de API en el entorno de tu sistema, pueden entrar en conflicto con las de tu `.env`. El script `env_utils.py` detectará y avisará de esos conflictos. Por defecto, `load_dotenv()` no sobrescribe las variables de entorno existentes.

#### Entorno de desarrollo

Este curso usa scripts de Python. Puedes editarlos y ejecutarlos en cualquier editor, incluidos VSCode, Cursor o Windsurf.

## Glosario

*Los términos en cursiva con enlace se definen en otro punto de este glosario. Los términos técnicos se dejan también en inglés entre paréntesis, porque así aparecen en la plataforma.*

**Agent Development Lifecycle (ADLC)**: la práctica iterativa de construir, probar, desplegar y monitorizar un agente, con la gobernanza envolviendo las cuatro fases. Los mejores equipos recorren estas fases de forma rápida y sistemática para que el comportamiento en producción alimente directamente la siguiente ronda de trabajo de Build y Test. Ver [The Agent Development Lifecycle](https://www.langchain.com/blog/the-agent-development-lifecycle).

**Cola de anotación (Annotation Queue)**: una cola en LangSmith donde revisores humanos etiquetan salidas del agente, por ejemplo puntuando respuestas como correctas o incorrectas. Se usan para recoger feedback humano que luego sirve para alinear y mejorar los [*evaluadores LLM como juez*](#evaluador-llm-como-juez-llm-as-judge-evaluator). Ver [Improve LLM-as-judge evaluators using human feedback](https://docs.langchain.com/langsmith/improve-judge-evaluator-feedback).

**Agrupamiento (Clustering)**: el proceso de agrupar elementos similares según características compartidas. En la evaluación de IA se usa para organizar [*fallos*](#fallo-failure), consultas de usuarios o comportamientos del agente en categorías con sentido. (Anthropic, 2024). Cemri et al. (2025) agrupan los fallos de sistemas multiagente en una taxonomía de 14 [*modos de fallo*](#modo-de-fallo-failure-mode) en 3 categorías. El agrupamiento es una técnica clave para escalar el análisis de fallos más allá de lo que permite la revisión manual.

**Evaluador de código (Code-based Evaluator)**: un [*evaluador*](#evaluador-evaluator) implementado como función determinista, sin llamadas a LLM. Comprueban propiedades concretas y verificables, como si se llamó a una herramienta concreta, si la salida cumple un formato esperado o si hay una palabra clave.

**Dataset**: una colección de ejemplos en LangSmith usada para la [*evaluación*](#evaluación-evaluation). Cada ejemplo contiene entradas (p. ej., una pregunta de usuario) y, opcionalmente, salidas de referencia o metadatos. Los datasets se versionan y pueden reutilizarse entre experimentos.

**Evaluación (Evaluation)**: el proceso de medir sistemáticamente el rendimiento de un agente frente a un [*dataset*](#dataset). En LangSmith, una evaluación ejecuta tu agente sobre cada ejemplo de un dataset, aplica uno o más [*evaluadores*](#evaluador-evaluator) y registra los resultados como un experimento.

**Experimento (Experiment)**: el resultado registrado de ejecutar una [*evaluación*](#evaluación-evaluation): una pasada de tu agente sobre un [*dataset*](#dataset), puntuada por [*evaluadores*](#evaluador-evaluator). Cada experimento captura las entradas, las salidas del agente, las puntuaciones de los evaluadores y los metadatos de cada ejemplo. Los experimentos son la unidad de comparación en LangSmith: se comparan entre iteraciones para ver si un cambio mejoró o empeoró el rendimiento.

**Evaluador (Evaluator)**: una función que puntúa la salida de un agente para un ejemplo dado de un [*dataset*](#dataset). Pueden ser de código (comprobaciones deterministas, como verificar el uso de herramientas) o basados en LLM (un modelo juez que valora la calidad). Devuelven una clave, una puntuación y un comentario opcional.

**Fallo (Failure)**: una instancia concreta en que un sistema, componente o agente produce una salida o un comportamiento que no cumple sus requisitos o expectativas. En pruebas, un fallo es el síntoma observable, lo que detectas en una evaluación. Ejemplo: un agente devuelve una fecha incorrecta en un informe estructurado.

**Modo de fallo (Failure Mode)**: una categoría que describe cómo puede fallar un sistema o agente, en lugar de una única instancia de [*fallo*](#fallo-failure). Tomado del AMFE (Análisis de Modos de Fallo y Efectos, FMEA), un modo de fallo agrupa fallos individuales por su naturaleza o causa. En la evaluación de IA/agentes, identificar modos de fallo ayuda a diseñar evaluaciones específicas y a priorizar mejoras. Ejemplos: alucinación, incumplimiento de instrucciones, selección incorrecta de herramienta, violaciones de formato de salida. Un solo modo de fallo puede explicar muchos fallos individuales en muchas ejecuciones de prueba.

**Verdad de referencia (Ground Truth)**: la respuesta o etiqueta correcta conocida para una entrada dada, usada como estándar con el que se compara la salida del sistema. En la evaluación de agentes se proporciona normalmente como salidas de referencia en un [*dataset*](#dataset) (por ejemplo, la consulta SQL esperada, la fecha extraída correcta o la respuesta ideal). Permite la [*evaluación basada en referencia*](#evaluación-basada-en-referencia-reference-based-evaluation) y es esencial para calcular métricas de la [*matriz de confusión*](#confusion-matrix) (TP, TN, FP, FN). No todas las evaluaciones tienen verdad de referencia; las [*evaluaciones sin referencia*](#evaluación-sin-referencia-reference-free-evaluation) valoran la calidad sin ella.

**Evaluador LLM como juez (LLM-as-Judge Evaluator)**: un [*evaluador*](#evaluador-evaluator) que usa un modelo de lenguaje para puntuar o calificar la salida de un agente. Un prompt describe los criterios de evaluación y el LLM devuelve un juicio (puntuación, etiqueta o explicación). Es útil cuando la dimensión de calidad es subjetiva o difícil de capturar en código, como utilidad, tono, concisión o corrección factual. El término lo acuñaron Zheng et al. (2023) en «Judging LLM-as-a-Judge with MT-Bench and Chatbot Arena», que mostró que GPT-4 como juez podía igualar las preferencias humanas con más del 80 % de acuerdo, comparable al acuerdo entre humanos. (Zheng et al., 2023, Sección 3, pp. 4–6; Ito et al., 2025, Sección 4.4.3)

**Evaluación offline (Offline Evaluation)**: [*evaluación*](#evaluación-evaluation) realizada sobre un [*dataset*](#dataset) fijo antes de producción o fuera de ella. El agente se ejecuta contra un conjunto curado de ejemplos y sus salidas las puntúan [*evaluadores*](#evaluador-evaluator). Es repetible, controlada y adecuada para pruebas de regresión, comparar experimentos y detectar [*modos de fallo*](#modo-de-fallo-failure-mode) conocidos. En LangSmith corresponde a ejecutar un experimento contra un dataset. Es la actividad central de la fase **Test** del [*ADLC*](#agent-development-lifecycle-adlc). La contrapartida es que solo puede probar escenarios que has anticipado: no detectará fallos con entradas que aún no has visto.

**Evaluación online (Online Evaluation)**: [*evaluación*](#evaluación-evaluation) realizada sobre tráfico real de producción mientras el agente atiende a usuarios reales. En vez de ejecutarse contra un [*dataset*](#dataset) fijo, puntúa las respuestas reales del agente en tiempo real (o casi). Detecta fallos que la [*evaluación offline*](#evaluación-offline-offline-evaluation) no ve: entradas nuevas, casos límite y cambios de distribución. En LangSmith se implementa aplicando [*evaluadores*](#evaluador-evaluator) a [*trazas*](#traza-trace) de producción mediante reglas o automatizaciones. Es una actividad central de la fase **Monitor** del [*ADLC*](#agent-development-lifecycle-adlc). La evaluación online y la offline son complementarias: la offline controla qué se despliega, la online observa lo desplegado.

**Prompt**: la instrucción o plantilla dada a un modelo de lenguaje que define su tarea y comportamiento. En la evaluación de agentes el prompt tiene un papel doble: guía el comportamiento del agente (el prompt de sistema) y también define los criterios de evaluación cuando se usa en un [*evaluador LLM como juez*](#evaluador-llm-como-juez-llm-as-judge-evaluator), donde el prompt indica al modelo juez qué valorar y cómo puntuar.

**Evaluación basada en referencia (Reference-based Evaluation)**: [*evaluación*](#evaluación-evaluation) que compara la salida de un modelo con referencias de referencia escritas por humanos para valorar la calidad. La referencia sirve como la respuesta «correcta» y las métricas miden cuánto se acerca la salida. En la evaluación de agentes significa tener salidas esperadas en tu [*dataset*](#dataset) con las que comparar. (Ito et al., 2025, Secciones 1–2)

**Evaluación sin referencia (Reference-free Evaluation)**: [*evaluación*](#evaluación-evaluation) que valora la calidad de la salida sin referencias de oro. En su lugar, la calidad se estima mediante otros indicadores, como la correspondencia entre entrada y salida, modelos aprendidos del juicio humano o [*LLM como juez*](#evaluador-llm-como-juez-llm-as-judge-evaluator). Son especialmente valiosas en tareas abiertas sin una única respuesta correcta. La mayoría de los evaluadores LLM como juez son sin referencia. (Ito et al., 2025, Secciones 1–2)

**Regresión (Regression)**: un comportamiento que antes pasaba y ahora falla tras un cambio en el agente. Las pruebas de regresión consisten en volver a ejecutar tus [*evaluaciones*](#evaluación-evaluation) tras cada cambio para verificar que nada de lo que funcionaba se ha roto. En LangSmith detectas regresiones comparando [*experimentos*](#experimento-experiment): si baja una puntuación en ejemplos que antes pasaban, es una regresión.

**Run (Span)**: una sola operación dentro de una [*traza*](#traza-trace), un paso discreto de tu aplicación. Cada run tiene un `run_type` (p. ej., `llm`, `chain`, `tool`), entradas, salidas, tiempos y metadatos de tokens/coste. Los runs pueden anidarse: un run padre puede tener hijos, formando la estructura de árbol que ves en el visor de trazas de LangSmith. Los términos «run» y «span» son intercambiables en LangSmith: «span» sigue la terminología de OpenTelemetry y «run» es el término propio de LangSmith. Ver [Run (span) data format](https://docs.langchain.com/langsmith/run-data-format).

**Hilo (Thread)**: una conversación de varios turnos entre un usuario y un agente, compuesta por varias [*trazas*](#traza-trace) enlazadas por un ID de hilo compartido. Cada turno produce su propia traza y el hilo las agrupa en una sesión conversacional. La jerarquía completa en LangSmith es: un hilo contiene trazas, una traza contiene [*runs (spans)*](#run-span). Ver [Configure threads](https://docs.langchain.com/langsmith/threads).

**Traza (Trace)**: el registro completo de una sola petición a través de tu aplicación, de la entrada a la salida. Captura cada paso que da tu agente para atender una invocación: todas las llamadas al LLM, llamadas a herramientas, pasos de recuperación y procesamiento intermedio. Se compone de uno o más [*runs (spans)*](#run-span) organizados en un árbol padre-hijo. El ID del run raíz es también el ID de la traza. Ver [Traces](https://docs.langchain.com/langsmith/observability-concepts).

### Referencias

*(La bibliografía se deja tal cual, en su idioma original.)*

Anthropic. (2024). Clio: Privacy-Preserving Insights into Real-World AI Use. *arXiv preprint* [arXiv:2412.13678](https://arxiv.org/abs/2412.13678).

Cemri, M., Pan, M. Z., Yang, S., Agrawal, L. A., Chopra, B., Tiwari, R., Keutzer, K., Parameswaran, A., Klein, D., Ramchandran, K., Zaharia, M., Gonzalez, J. E., & Stoica, I. (2025). Why Do Multi-Agent LLM Systems Fail? *arXiv preprint* [arXiv:2503.13657](https://arxiv.org/abs/2503.13657).

Gupta, A., Ciftci, Y. U., & Bansal, S. (2025). From Perception Logs to Failure Modes: Language-Driven Semantic Clustering of Failures for Robot Safety. *arXiv preprint* [arXiv:2506.06570](https://arxiv.org/abs/2506.06570).

IBM Research. (2026). AssetOpsBench: Bridging the Gap Between AI Agent Benchmarks and Industrial Reality. *Hugging Face Blog*. [Link](https://huggingface.co/blog/ibm-research/assetopsbench-playground-on-hugging-face).

Ito, T., van Deemter, K., & Suzuki, J. (2025). Reference-free Evaluation Metrics for Text Generation: A Survey. *arXiv preprint* [arXiv:2501.12011](https://arxiv.org/abs/2501.12011).

LangChain. Improve LLM-as-judge evaluators using human feedback. *LangSmith Documentation*. [Link](https://docs.langchain.com/langsmith/improve-judge-evaluator-feedback).

LangChain. Run (span) data format. *LangSmith Documentation*. [Link](https://docs.langchain.com/langsmith/run-data-format).

LangChain. Configure threads. *LangSmith Documentation*. [Link](https://docs.langchain.com/langsmith/threads).

LangChain. Traces. *LangSmith Documentation*. [Link](https://docs.langchain.com/langsmith/observability-concepts).

Vir, R., Shankar, S., Chase, H., Fu-Hinthorn, W., & Parameswaran, A. G. (2025). PromptEvals: A Dataset of Assertions and Guardrails for Custom Production Large Language Model Pipelines. *arXiv preprint* [arXiv:2504.14738](https://arxiv.org/abs/2504.14738).

Zhang, S., Yin, M., Zhang, J., Liu, J., Han, Z., Zhang, J., Li, B., Wang, C., Wang, H., Chen, Y., & Wu, Q. (2025). Which Agent Causes Task Failures and When? On Automated Failure Attribution of LLM Multi-Agent Systems. *Proceedings of the 42nd International Conference on Machine Learning (ICML 2025)*, PMLR 267:76583–76599. [Paper](https://proceedings.mlr.press/v267/zhang25cq.html).

Zheng, L., Chiang, W.-L., Sheng, Y., Zhuang, S., Wu, Z., Zhuang, Y., Lin, Z., Li, Z., Li, D., Xing, E. P., Zhang, H., Gonzalez, J. E., & Stoica, I. (2023). Judging LLM-as-a-Judge with MT-Bench and Chatbot Arena. *37th Conference on Neural Information Processing Systems (NeurIPS 2023)*. [Paper](https://proceedings.neurips.cc/paper_files/paper/2023/file/91f18a1287b398d378ef22505bf41832-Paper-Datasets_and_Benchmarks.pdf).

## Adaptación a tu configuración (DeepSeek)

El curso usa modelos de OpenAI (`gpt-5-nano`) llamando directamente al SDK de OpenAI (`wrap_openai`, `chat.completions`). Si prefieres DeepSeek, haría falta cambiar el cliente (DeepSeek ofrece una API compatible con OpenAI, `base_url` propia) y poner `DEEPSEEK_API_KEY` en `.env`, **pero es una sugerencia mía, no del curso, y no la he probado**. Además los evaluadores LLM como juez creados en la interfaz de LangSmith usan el proveedor configurado en los secretos del espacio de trabajo, y el curso asume modelos de OpenAI en varios puntos.

## Siguiente

`01-Modulo-1-Observabilidad-y-Depuracion.md`

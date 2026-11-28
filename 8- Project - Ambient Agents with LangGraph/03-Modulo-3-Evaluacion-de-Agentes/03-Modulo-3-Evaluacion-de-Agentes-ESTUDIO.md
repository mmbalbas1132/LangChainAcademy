# Módulo 3 · Evaluación de agentes — Guía práctica de estudio y consulta

> 🌐 **Idioma de ejecución:** todos los *system prompts*, descripciones de *tools*, correos de ejemplo, criterios y mensajes de salida de este documento y de su ejemplo final están en **español de España**, y los prompts piden al modelo que responda en ese idioma (incluida la justificación del juez). Los **nombres** de funciones, tools, campos y claves del dataset (`classification`, `classification_decision`, `grade`, `justification`, `write_email`…) y los valores `ignore`/`notify`/`respond` se mantienen en inglés porque son identificadores técnicos. Excepciones inevitables: la documentación oficial y la interfaz de LangSmith están en inglés.

> 📁 **Dónde ejecutar:** los fragmentos de las lecciones se ejecutan desde la **carpeta raíz del curso** con el entorno activado (el primer fragmento carga el material de apoyo con una ruta relativa a esa carpeta). El ejemplo final (`03-Modulo-3-Ejemplo-Final.py`) calcula sus rutas desde su propia ubicación y **funciona lanzado desde cualquier carpeta**. Guía de preparación: [`00-Bienvenida-y-preparacion.md`](../00-Bienvenida-y-preparacion.md).

> **Curso:** *Project: Ambient Agents with LangGraph* (LangChain Academy) · **Módulo 3**
> **Qué es este documento:** reorganización *práctica* de `03-Modulo-3-Evaluacion-de-Agentes.md` (que se conserva intacto en `_archivo/transcripciones-originales/` con la transcripción completa y el código fuente del repositorio).
> **Fuentes:** transcripción oficial del vídeo «Agent Evaluations», notebook `notebooks/evaluation.ipynb`, `notebooks/test_tools.py`, `tests/test_response.py` y `src/email_assistant/eval/{email_dataset,prompts,evaluate_triage}.py` de `langchain-ai/agents-from-scratch`, y, donde se indica con 📘, la documentación oficial de LangSmith.
> **Idioma del código:** comentarios, docstrings, *prompts*, correos y criterios en español de España (en el curso original están en inglés; se han traducido para que todo se ejecute en español).
> **Requisito previo:** [Módulo 2](../02-Modulo-2-Construyendo-Agentes/02-Modulo-2-Construyendo-Agentes-ESTUDIO.md) (el asistente que se va a evaluar) y una cuenta de LangSmith (`LANGSMITH_API_KEY`) para las partes que suben resultados. Entorno: [`00-Bienvenida-y-preparacion.md`](../00-Bienvenida-y-preparacion.md).
> **Nota sobre el vídeo:** la plataforma tiene **un único vídeo** («Agent Evaluations») además de la introducción del módulo, que no tiene transcripción. Esta guía lo reparte en cuatro lecciones temáticas, en el orden en que habla el instructor.

---

## Cómo usar esta guía

🎓 teoría (vídeo) → 💻 código inmediato → 🔍 lectura del resultado → 📌 tabla de conceptos al terminar cada lección.

| Icono | Significado |
|---|---|
| 🎓 | Teoría basada en la transcripción del vídeo |
| 💻 | Código listo para copiar, comentado y con docstrings (del notebook o del repositorio, traducido) |
| 🔍 | Qué ha pasado / cómo leer el resultado |
| ⚠️ | Trampa frecuente o precaución |
| 📘 | **Ampliación oficial**: dato verificado en la documentación que **no** aparece en el vídeo |
| 📌 | Tabla de conceptos de la lección |

### Índice

| # | Lección | Qué aprenderás |
|---|---|---|
| 1 | [Qué evaluar y con qué casos](#lección-1--qué-evaluar-y-con-qué-casos) | Niveles de granularidad, heurística frente a criterios, las dos vías (pytest y datasets), el dataset |
| 2 | [Pruebas unitarias con pytest: llamadas a herramientas](#lección-2--pruebas-unitarias-con-pytest-llamadas-a-herramientas) | `@pytest.mark.langsmith`, `testing.log_outputs`, evaluación de trayectoria |
| 3 | [Datasets y la API Evaluate: el triaje](#lección-3--datasets-y-la-api-evaluate-el-triaje) | `create_dataset`, función objetivo, evaluador, `client.evaluate` |
| 4 | [LLM como juez de extremo a extremo](#lección-4--llm-como-juez-de-extremo-a-extremo) | `CriteriaGrade`, prompt del juez, criterios por correo, leer resultados |
| – | [Resumen](#resumen-del-módulo-3) | Chuleta, trampas y checklist |
| – | [Ejemplo final integrador](#ejemplo-final-integrador-del-módulo-3) | Un programa con todo lo visto |

---

## 0 · Preparación específica del Módulo 3

| Necesidad | Para qué |
|---|---|
| `OPENAI_API_KEY` en el `.env` de la raíz | El asistente usa `openai:gpt-4.1`; el juez, `openai:gpt-4o` (los del curso) |
| `LANGSMITH_API_KEY` (+ `LANGSMITH_TRACING=true`) | Subir datasets, experimentos y resultados de pytest a LangSmith |
| `pip install -U "langsmith[pytest]"` y `pytest` | Pruebas con el decorador de LangSmith (📘 la guía oficial pide `langsmith>=0.3.4`) |
| Entorno compartido activado + `pip install -r requirements.txt` | `langchain`, `langgraph`, `langsmith`, `pydantic`, `python-dotenv` |

⚠️ **Coste y datos:** cada ejecución llama de verdad al modelo (asistente + juez) y, con clave de LangSmith, **crea datasets y experimentos en tu cuenta**. Las demos del ejemplo final que no suben nada se indican más abajo.

⚠️ **Python:** el repositorio del curso exige `>=3.11,<3.14`; tu entorno compartido usa 3.14 (ver la Bienvenida, 4.1).

### Material de apoyo que reutilizan los fragmentos

El notebook importa el dataset, el asistente y las utilidades del paquete `email_assistant` **del repositorio** (`email_assistant.eval.email_dataset`, `email_assistant.email_assistant`, `email_assistant.utils`, `email_assistant.eval.prompts`), que no está en esta carpeta. Sus equivalentes en español están en el ejemplo final de este módulo; este primer fragmento los carga para que los demás se ejecuten tal cual.

💻 **Código** — *ejecútalo primero, desde la raíz del curso*

```python
"""Carga el material de apoyo (dataset, asistente, utilidades) desde el ejemplo final del Módulo 3."""
import importlib.util
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()  # OPENAI_API_KEY, LANGSMITH_*

ruta = Path("03-Modulo-3-Evaluacion-de-Agentes/03-Modulo-3-Ejemplo-Final.py")
spec = importlib.util.spec_from_file_location("modulo3", ruta)  # el nombre lleva guiones: no se puede importar normal
modulo3 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(modulo3)

# Dataset (en el repositorio: email_assistant.eval.email_dataset)
email_inputs = modulo3.email_inputs
expected_tool_calls = modulo3.expected_tool_calls
triage_outputs_list = modulo3.triage_outputs_list
response_criteria_list = modulo3.response_criteria_list
examples_triage = modulo3.examples_triage

# Asistente y utilidades (en el repositorio: email_assistant.email_assistant y email_assistant.utils)
email_assistant = modulo3.email_assistant
extract_tool_calls = modulo3.extract_tool_calls
format_messages_string = modulo3.format_messages_string

# Prompt del juez (en el repositorio: email_assistant.eval.prompts)
RESPONSE_CRITERIA_SYSTEM_PROMPT = modulo3.RESPONSE_CRITERIA_SYSTEM_PROMPT
```

🔍 **Qué ha pasado.** Importar el módulo no llama a ningún modelo (se crean de forma perezosa), así que este fragmento no necesita clave. Si lanzas el fragmento desde otra carpeta, ajusta `ruta` o verás `FileNotFoundError`.

---

## Mapa mental del módulo

```
                       ¿QUÉ EVALÚO?                              ¿CÓMO LO JUZGO?
  ┌─────────────────────────────────────────────┐     ┌─────────────────────────────────────┐
  │ COMPONENTE  triaje        (decisión discreta)│ ──► │ HEURÍSTICA: ¿"respond" == "respond"? │  rápido, barato
  │ TRAYECTORIA llamadas a herramientas          │ ──► │ HEURÍSTICA: ¿faltan llamadas?        │
  │ EXTREMO A EXTREMO  el correo de respuesta    │ ──► │ CRITERIOS + LLM JUEZ (grade+razón)   │  texto libre
  └─────────────────────────────────────────────┘     └─────────────────────────────────────┘
                           │
          DOS VÍAS PARA EJECUTARLO EN LANGSMITH
          ┌────────────────────────────┐      ┌─────────────────────────────────────────┐
          │ pytest + @pytest.mark.      │      │ DATASET en LangSmith + client.evaluate  │
          │ langsmith + t.log_outputs   │      │ (entradas → función objetivo → salidas  │
          │ (casos en el código)        │      │  → evaluador ← salida de referencia)    │
          └────────────────────────────┘      └─────────────────────────────────────────┘
                           │
              LangSmith: Datasets & Experiments → aprobado/fallido, latencia, tokens, trazas
```

---

## Lección 1 · Qué evaluar y con qué casos

**Objetivo:** decidir a qué nivel evaluar un agente, con qué tipo de evaluador, y preparar los casos de prueba.

### 1.1 Niveles de granularidad

🎓 **Teoría.** Probar es lo que decide si «encenderías de verdad» el agente: la mayoría diría que no sin pruebas. Un punto interesante de los agentes es que se puede evaluar a **distintos niveles**. Nuestro sistema es un paso de enrutamiento de correo seguido de un agente que gestiona la respuesta:

| Nivel | Qué mide | Ejemplo en el asistente | Cómo se juzga |
|---|---|---|---|
| **Extremo a extremo** (*end-to-end*) | Solo la respuesta final del agente | El correo de respuesta | Criterios + LLM juez |
| **Componente** | Un subcomponente aislado | El triaje: una decisión discreta con *ground truth* fácil de definir | Heurística (comparar cadenas) |
| **Trayectoria** | Las decisiones individuales del agente, es decir, **las llamadas a herramientas** | ¿Llamó a `write_email` y a `Done`? | Heurística (¿falta alguna llamada?) |

### 1.2 Heurística frente a criterios y LLM juez

🎓 **Teoría.** Para decisiones concretas (triaje, una llamada a herramienta) basta una **heurística** muy simple: la salida del grafo fue «respond», la referencia es «respond» y un evaluador mira las dos cadenas y pregunta si son iguales. Son pruebas muy rápidas y fáciles de configurar. Pero ¿qué significa evaluar **un correo**? No hay una noción de «correo de referencia»; lo habitual es la **evaluación por criterios**: describes lo que debe cumplir una respuesta de calidad y, a menudo, **un LLM juzga la respuesta frente a esos criterios**. Ejemplo de juguete del vídeo: «Hola, Nick. Acabo de programar una reunión para nosotros el martes a las 15:00. Saludos, Lance» con el criterio «programar una reunión el martes»: el juez la da por válida.

> *Regla del vídeo:* si evalúas una **decisión discreta**, no necesitas un LLM (evaluadores heurísticos o codificados); si evalúas **texto no estructurado**, usa un LLM como juez con criterios.

### 1.3 Dos vías para ejecutar evaluaciones en LangSmith

🎓 **Teoría.** Hay dos formas de ejecutar evaluaciones, y el vídeo muestra ambas:

| Vía | Cómo funciona | Cuándo encaja |
|---|---|---|
| **pytest** | Usas pytest como siempre: una función de prueba, ejemplos a probar con `parametrize`, y los resultados se registran en LangSmith | Desarrolladores familiarizados con pytest; casos que añades a mano en el código |
| **Datasets + API Evaluate** | Construyes y conservas un **dataset** en LangSmith (también se puede generar a partir de trazas de producción); defines evaluadores que se aplican **automáticamente a cada caso** con `client.evaluate` | Equipos que colaboran y construyen una batería con el tiempo; conjuntos grandes con varias evaluaciones distintas |

### 1.4 Los casos de prueba

🎓 **Teoría.** Para ambas vías hace falta un buen conjunto de casos. Cada caso se compone de: **un correo entrante**, **una clasificación de verdad de referencia**, **un conjunto esperado de llamadas a herramientas** y **criterios para una buena respuesta**. El repositorio trae un dataset de ejemplo (16 correos); en esta carpeta hay un subconjunto traducido de 8.

💻 **Código** — `notebooks/evaluation.ipynb` (celda 2) · *depende del fragmento de preparación*

```python
"""Lección 1.4 · Un caso del dataset."""
test_case_ix = 0

print("Correo de entrada      :", email_inputs[test_case_ix])
print("Triaje esperado         :", triage_outputs_list[test_case_ix])
print("Llamadas esperadas      :", expected_tool_calls[test_case_ix])
print("Criterios de respuesta  :", response_criteria_list[test_case_ix])
```

🔍 **Qué ha pasado.** El caso 0 es la duda de Alicia sobre la documentación de la API: el triaje esperado es `respond`, las llamadas esperadas son `write_email` y luego `done`, y el criterio pide un correo (con `write_email`) que reconozca la pregunta y confirme que se investigará. Los correos que no requieren respuesta (`ignore`/`notify`) tienen la lista de llamadas **vacía**.

### 📌 Conceptos de la Lección 1

| Concepto | Qué es / para qué sirve | Ejemplo |
|---|---|---|
| Evaluación extremo a extremo | Juzga solo la respuesta final | El texto del correo |
| Evaluación de componente | Aísla un paso del sistema | El triaje |
| Evaluación de trayectoria | Mira las llamadas a herramientas del agente | `["write_email", "done"]` |
| Evaluador heurístico | Compara con una referencia en código | `a.lower() == b.lower()` |
| Evaluación por criterios | Lista de requisitos para una buena respuesta | «• Acusa recibo de la pregunta» |
| LLM como juez | Un modelo califica texto libre frente a los criterios | `grade` + `justification` |
| Caso de prueba | Correo + triaje + llamadas + criterios | `email_inputs[0]`… |

---

## Lección 2 · Pruebas unitarias con pytest: llamadas a herramientas

**Objetivo:** comprobar con pytest que el agente llama a las herramientas correctas y registrar el resultado en LangSmith.

### 2.1 La prueba

🎓 **Teoría.** La función de prueba usa **un decorador para registrarla en LangSmith** (`@pytest.mark.langsmith`) y **otro para especificar las entradas** (`@pytest.mark.parametrize`): un correo de entrada y las llamadas esperadas. Dentro: se ejecuta el asistente sobre el correo, la utilidad `extract_tool_calls` obtiene las llamadas de la lista de mensajes del resultado, y una lógica simple comprueba si **falta** alguna. Se importa `testing` de LangSmith para registrar cosas de la ejecución (`t.log_outputs`): las llamadas que faltan, las extraídas y la respuesta; y se hace `assert` de que no falta ninguna. El script `test_tools.py` del repositorio es literalmente este código.

💻 **Código** — `notebooks/test_tools.py` (traducido; adaptado a las rutas de esta carpeta) · *guárdalo como `test_herramientas.py` en la raíz del curso*

```python
"""Pruebas de trayectoria: ¿el asistente llama a las herramientas esperadas?

Guárdalo en la raíz del curso y ejecútalo con ``pytest test_herramientas.py``.
"""
import importlib.util
from pathlib import Path

import pytest
from dotenv import load_dotenv
from langsmith import testing as t

load_dotenv()

# Dataset, asistente y utilidades: en el repositorio viven en el paquete email_assistant; aquí, en el ejemplo final.
ruta = Path("03-Modulo-3-Evaluacion-de-Agentes/03-Modulo-3-Ejemplo-Final.py")
spec = importlib.util.spec_from_file_location("modulo3", ruta)
modulo3 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(modulo3)

email_inputs = modulo3.email_inputs
expected_tool_calls = modulo3.expected_tool_calls
email_assistant = modulo3.email_assistant
extract_tool_calls = modulo3.extract_tool_calls
format_messages_string = modulo3.format_messages_string


@pytest.mark.langsmith
@pytest.mark.parametrize(
    "email_input, expected_calls",
    [   # Elegimos ejemplos en los que se espera una respuesta por correo
        (email_inputs[0], expected_tool_calls[0]),
        (email_inputs[3], expected_tool_calls[3]),
    ],
)
def test_email_dataset_tool_calls(email_input, expected_calls):
    """Comprueba que el procesamiento del correo contiene las llamadas a herramientas esperadas.

    Confirma que se llama a todas las herramientas esperadas, pero NO comprueba el orden ni
    cuántas veces se invoca cada una. Se podrían añadir esas comprobaciones si hiciera falta.
    """
    # Ejecutamos el asistente de correo (la entrada del grafo es la clave email_input)
    result = email_assistant.invoke({"email_input": email_input})

    # Extraemos los nombres de las llamadas a herramientas de la lista de mensajes
    extracted_tool_calls = extract_tool_calls(result["messages"])

    # ¿Están todas las llamadas esperadas entre las extraídas?
    missing_calls = [call for call in expected_calls if call.lower() not in extracted_tool_calls]

    t.log_outputs(
        {
            "missing_calls": missing_calls,
            "extracted_tool_calls": extracted_tool_calls,
            "response": format_messages_string(result["messages"]),
        }
    )

    # La prueba pasa si no falta ninguna llamada esperada
    assert len(missing_calls) == 0
```

⚠️ **Entrada del grafo:** la celda del notebook invoca `email_assistant.invoke({"messages": messages})`, que **no coincide** con la entrada del grafo (`email_input`): con el asistente de este curso falla con `KeyError: 'email_input'`. El archivo `test_tools.py` del repositorio usa `{"email_input": email_input}` y es el que se reproduce arriba.

⚠️ La prueba solo exige que **estén** las llamadas esperadas: las llamadas extra se permiten, y el orden y el número de veces no se comprueban (lo dice el propio docstring).

### 2.2 Ejecutarla y verla en LangSmith

🎓 **Teoría.** Se ejecuta con pytest desde la raíz. En LangSmith, en **Datasets & Experiments**, aparece la batería lanzada desde el terminal; al abrir el experimento se ve, en modo compacto o completo, el conjunto de entradas, las salidas registradas, aprobado/fallido, latencia y otras estadísticas útiles (aquí, los dos ejemplos que se pasaron a pytest). Sirve para una **prueba unitaria de una parte concreta** del agente.

💻 **Comandos** *(el vídeo no muestra el comando exacto; este sigue la documentación oficial)*

```bash
# macOS / Linux / Git Bash
LANGSMITH_TEST_SUITE="Asistente de correo: herramientas" pytest test_herramientas.py
```

```powershell
# Windows PowerShell
$env:LANGSMITH_TEST_SUITE = "Asistente de correo: herramientas"; pytest test_herramientas.py
```

📘 **Ampliación oficial (pytest + LangSmith).** (1) Se instala con `pip install -U "langsmith[pytest]"` (requiere `langsmith>=0.3.4`). (2) `LANGSMITH_TEST_SUITE` **agrupa** todas las pruebas de una ejecución en una sola suite; `LANGSMITH_EXPERIMENT` da nombre al experimento. (3) `LANGSMITH_TEST_TRACKING=false` ejecuta las pruebas **sin sincronizar** con LangSmith (ensayo en seco). (4) Los argumentos de la función de prueba se registran como **entradas** por defecto; `@pytest.mark.langsmith(output_keys=["x"])` trata `x` como **salida de referencia**. (5) Volver a llamar a un mismo `t.log_*` sobrescribe el valor anterior. (6) `--langsmith-output` muestra una tabla de resultados en vivo (no funciona con `pytest-xdist` y oculta la salida normal de pytest).

🔍 **Qué ha pasado (con el modelo simulado).** Las dos pruebas pasan: el correo 0 produce `write_email` y `done`; el correo 3 (la llamada de impuestos), `check_calendar_availability`, `schedule_meeting`, `write_email` y `done`. Con un modelo real, una prueba fallaría si el agente omitiera, por ejemplo, `check_calendar_availability`: `missing_calls` lo mostraría.

### 📌 Conceptos de la Lección 2

| Concepto | Qué es / para qué sirve | Código clave |
|---|---|---|
| `@pytest.mark.langsmith` | Registra la prueba como experimento en LangSmith | `@pytest.mark.langsmith` |
| `@pytest.mark.parametrize` | Las entradas de cada caso | `("email_input, expected_calls", [...])` |
| `testing.log_outputs` | Guarda salidas de la ejecución para verlas en LangSmith | `t.log_outputs({...})` |
| `output_keys` | Marca un argumento como salida de referencia | `@pytest.mark.langsmith(output_keys=["criteria"])` |
| `extract_tool_calls` | Nombres (en minúsculas) de las llamadas a herramientas | `extract_tool_calls(result["messages"])` |
| `missing_calls` | Lo esperado que no se llamó | `[c for c in esperadas if c.lower() not in extraidas]` |
| `LANGSMITH_TEST_SUITE` | Agrupa las pruebas de una ejecución | `LANGSMITH_TEST_SUITE="…" pytest …` |

---

## Lección 3 · Datasets y la API Evaluate: el triaje

**Objetivo:** probar la decisión de triaje sobre un dataset completo guardado en LangSmith.

### 3.1 Crear el dataset

🎓 **Teoría.** Se define un dataset completo en LangSmith con los correos y sus decisiones de triaje, y se ejecuta la evaluación **directamente sobre él**. Se importan los ejemplos de triaje ya preparados y se usa el cliente de LangSmith para crear el dataset. Cada ejemplo tiene una **entrada** (`inputs`: el correo) y una **salida de referencia** (`outputs`: la decisión de clasificación). En LangSmith se busca por nombre en *Datasets* y en *Examples* se ven todos.

💻 **Código** — `notebooks/evaluation.ipynb` (celdas 4–6) · *requiere `LANGSMITH_API_KEY`; crea un dataset en tu cuenta*

```python
"""Lección 3.1 · Crear el dataset de triaje en LangSmith (si no existe)."""
from langsmith import Client

# Cliente de LangSmith
client = Client()

# Nombre del dataset
dataset_name = "Evaluación de triaje de correos (ES)"

# Lo creamos si no existe
if not client.has_dataset(dataset_name=dataset_name):
    dataset = client.create_dataset(
        dataset_name=dataset_name,
        description="Correos y sus decisiones de triaje (ejemplo del curso, en español).",
    )
    # Añadimos los ejemplos al dataset
    client.create_examples(dataset_id=dataset.id, examples=examples_triage)

print("Entrada de un ejemplo (inputs):", list(examples_triage[0]["inputs"]))
print("Salida de referencia (reference_outputs):", examples_triage[0]["outputs"])
```

🔍 **Qué ha pasado.** El dataset vive ya en LangSmith. Un ejemplo es `{"inputs": {"email_input": …}, "outputs": {"classification": "respond"}}`. Si vuelves a ejecutar el fragmento no duplica nada, porque comprueba `has_dataset` antes de crear.

⚠️ Este fragmento **escribe en tu cuenta de LangSmith**. Para borrar el dataset, hazlo desde la interfaz.

### 3.2 La función objetivo y el evaluador

🎓 **Teoría.** Se define una **función objetivo** (*target*) que toma las entradas del dataset y las pasa a nuestro agente: obtiene el `email_input` y lo pasa al asistente. Lo que devuelve es lo que se quiere probar: un diccionario con una sola clave, `classification_decision`. El **evaluador** compara esa salida con la **salida de referencia** del dataset (una sola clave, `classification`) y devuelve verdadero o falso.

💻 **Código** — `notebooks/evaluation.ipynb` (celdas 7–8)

```python
"""Lección 3.2 · Función objetivo y evaluador heurístico del triaje."""


def target_email_assistant(inputs: dict) -> dict:
    """Procesa un correo con el asistente y devuelve solo la decisión de triaje."""
    response = email_assistant.nodes["triage_router"].invoke({"email_input": inputs["email_input"]})
    return {"classification_decision": response.update["classification_decision"]}


def classification_evaluator(outputs: dict, reference_outputs: dict) -> bool:
    """Comprueba que la respuesta coincide exactamente con la esperada."""
    return outputs["classification_decision"].lower() == reference_outputs["classification"].lower()


# Prueba a mano con el primer ejemplo, antes de lanzar el experimento
ejemplo = examples_triage[0]
salida = target_email_assistant(ejemplo["inputs"])
print(salida, "->", classification_evaluator(salida, ejemplo["outputs"]))
```

🔍 **Qué ha pasado.** `email_assistant.nodes["triage_router"]` es **solo el nodo del router** (no ejecuta el agente de respuesta): al devolver un `Command`, la decisión está en `response.update`. Probar el nodo aislado es la forma de evaluar el **componente** sin gastar llamadas en el agente.

📘 **Ampliación oficial (API Evaluate).** La documentación indica que el `inputs` de cada ejemplo es lo que se pasa a la función objetivo, que lo que esta devuelve es lo que reciben los evaluadores, y que los evaluadores reciben «las entradas del ejemplo, las salidas reales y, si existen, las salidas de referencia» (`reference_outputs`). La firma documentada es `def evaluador(inputs, outputs, reference_outputs) -> bool`; devolver un booleano es válido. **Los nombres de los parámetros importan**: `outputs` y `reference_outputs` se asignan por nombre.

### 3.3 Lanzar el experimento con `client.evaluate`

🎓 **Teoría.** Quizá te preguntes cómo se conecta todo: cómo las entradas del dataset llegan a la función objetivo, cómo su salida llega al evaluador y cómo la salida de referencia llega al evaluador. Lo hace la **API LangSmith Evaluate**: solo pasas el dataset, la función objetivo y el evaluador (como lista) y un prefijo de experimento. En LangSmith se ve el experimento con las salidas de referencia frente a las del agente, las puntuaciones y otras estadísticas. A diferencia de pytest, **ejecuta automáticamente el agente sobre todos los casos del dataset**: tienes un único dataset y defines cuantas funciones de evaluación quieras contra él. Es complementario a pytest y útil, por ejemplo, con un conjunto de evaluación grande y varias evaluaciones distintas.

💻 **Código** — `notebooks/evaluation.ipynb` (celda 9) · *requiere LangSmith; usa tokens del modelo*

```python
"""Lección 3.3 · Lanzar la evaluación del triaje sobre el dataset."""
# Ponlo a False si no quieres lanzar el experimento ahora
run_expt = True

if run_expt:
    experiment_results_workflow = client.evaluate(
        # Función que ejecuta el agente
        target_email_assistant,
        # Nombre del dataset
        data=dataset_name,
        # Evaluadores
        evaluators=[classification_evaluator],
        # Prefijo del nombre del experimento
        experiment_prefix="Asistente de correo (workflow)",
        # Evaluaciones concurrentes
        max_concurrency=2,
    )
```

🔍 **Qué ha pasado.** Se ejecuta el router sobre los 8 correos y se aplica `classification_evaluator` a cada uno. En LangSmith → *Datasets & Experiments* → tu dataset verás el experimento; cada ejemplo recibe su puntuación del evaluador, y el promedio es la **precisión del triaje**.

⚠️ El script `evaluate_triage.py` del repositorio hace lo mismo pero invoca el **asistente completo** (no solo el nodo) y además dibuja con matplotlib una gráfica de barras de la precisión, que guarda en `eval/results/`. Es más lento y caro (ejecuta también el agente cuando la decisión es `respond`); aquí se evalúa solo el router.

### 📌 Conceptos de la Lección 3

| Concepto | Qué es / para qué sirve | Código clave |
|---|---|---|
| Dataset | Casos guardados en LangSmith: `inputs` + `outputs` (referencia) | `client.create_dataset(...)` |
| `has_dataset` | Evita duplicar el dataset al volver a ejecutar | `client.has_dataset(dataset_name=…)` |
| Función objetivo (*target*) | Recibe `inputs`, ejecuta el agente y devuelve lo que se quiere probar | `def target(inputs) -> dict` |
| Evaluador | Compara `outputs` con `reference_outputs`; devuelve bool | `def evaluador(outputs, reference_outputs)` |
| `client.evaluate` | Ejecuta el *target* sobre todo el dataset y aplica los evaluadores | `client.evaluate(target, data=…, evaluators=[…])` |
| `experiment_prefix` | Prefijo del nombre del experimento | `experiment_prefix="…"` |
| `max_concurrency` | Casos evaluados a la vez | `max_concurrency=2` |
| Nodo aislado | Evaluar un componente sin ejecutar el resto | `email_assistant.nodes["triage_router"]` |

---

## Lección 4 · LLM como juez de extremo a extremo

**Objetivo:** calificar las respuestas de correo (texto libre) frente a criterios con un LLM, y leer los resultados.

### 4.1 El esquema de calificación y el modelo juez

🎓 **Teoría.** Para correos no estructurados frente a criterios generales hace falta un enfoque algo distinto. Un buen truco es usar **salidas estructuradas**: `grade` y `justification` en el esquema que se enlaza al LLM, de modo que el juez produzca salidas que sigan el esquema (la misma técnica de `with_structured_output` del Módulo 2). Se crea **un modelo global** para evaluar, para no recrearlo en cada prueba.

💻 **Código** — `notebooks/evaluation.ipynb` (celda 11)

```python
"""Lección 4.1 · Esquema de calificación y modelo juez."""
from langchain.chat_models import init_chat_model
from pydantic import BaseModel, Field


class CriteriaGrade(BaseModel):
    """Califica la respuesta frente a unos criterios concretos."""

    justification: str = Field(
        description="La justificación de la calificación, con ejemplos concretos de la respuesta."
    )
    grade: bool = Field(description="¿Cumple la respuesta los criterios indicados?")


# Un modelo global para evaluar, para no recrearlo en cada prueba
criteria_eval_llm = init_chat_model("openai:gpt-4o")
criteria_eval_structured_llm = criteria_eval_llm.with_structured_output(CriteriaGrade)
```

🔍 **Qué ha pasado.** Solo se prepara el juez. Fíjate en que el repositorio (`tests/test_response.py`) declara `grade` **antes** que `justification`, y el notebook al revés; el orden de los campos puede influir en lo que genera el modelo, pero el curso no lo comenta.

### 4.2 Calificar un correo

🎓 **Teoría.** Se toma un correo y sus criterios de éxito (el de Alicia: «envía un correo para reconocer la pregunta y confirmar que se investigará»), se invoca el asistente, se sacan los mensajes de la salida (un formateo simple que los convierte en una cadena) y se pasan al LLM evaluador junto con un prompt general sobre cómo calificar y los criterios. El juez devuelve una calificación y una justificación (en el vídeo: verdadera, «cumple el criterio al usar la llamada a la herramienta de correo para reconocer la pregunta y confirmar que se investigará»).

💻 **Código** — `notebooks/evaluation.ipynb` (celdas 12–15) · *depende de 4.1 y del fragmento de preparación*

```python
"""Lección 4.2 · El juez califica la respuesta del asistente frente a los criterios."""
email_input = email_inputs[0]
print("Correo de entrada:", email_input["subject"])
success_criteria = response_criteria_list[0]
print("Criterios de éxito:", success_criteria.strip())

# Ejecutamos el asistente completo
response = email_assistant.invoke({"email_input": email_input})

# Formateamos todos los mensajes como una cadena y pedimos el veredicto al juez
all_messages_str = format_messages_string(response["messages"])
eval_result = criteria_eval_structured_llm.invoke(
    [
        {"role": "system", "content": RESPONSE_CRITERIA_SYSTEM_PROMPT},
        {
            "role": "user",
            "content": f"""\n\n Criterios de la respuesta: {success_criteria} \n\n Respuesta del asistente: \n\n {all_messages_str} \n\n Evalúa si la respuesta del asistente cumple los criterios y justifica tu evaluación.""",
        },
    ]
)

print(type(eval_result).__name__, "| grade =", eval_result.grade)
print(eval_result.justification)
```

🔍 **Qué ha pasado.** `eval_result` es un objeto `CriteriaGrade`: `grade` (booleano) y `justification` (texto). Con un modelo real, la justificación cita fragmentos de la respuesta del asistente y la redacta el juez, así que puede variar entre ejecuciones.

### 4.3 La parte delicada: el prompt del juez y los criterios

🎓 **Teoría.** El instructor destaca dos cosas en las que **tuvo que iterar** para que la evaluación con LLM como juez funcionara bien:

| Reto | Qué hacer | Si te pasas |
|---|---|---|
| **Prompt del juez** (`RESPONSE_CRITERIA_SYSTEM_PROMPT`) | Dar buenas instrucciones: la respuesta es una lista de mensajes; los criterios son puntos; evaluar **cada punto por separado**; deben cumplirse **todos** para dar `True`; citar texto concreto que cumpla o incumpla | Un prompt vago da calificaciones incoherentes |
| **Criterios por correo** | Indicar qué llamada a herramienta se quiere y, en general, qué debe capturar la respuesta (p. ej. «reconocer la pregunta, confirmar que se investigará») | **Demasiado específico** («responde de esta forma concreta») → falla demasiado, porque el texto libre admite muchas formas. **Demasiado general** («hace una llamada a herramienta») → pasa demasiado |

> «Si es demasiado estricto, fallará con demasiada frecuencia; si es demasiado general, pasará con demasiada frecuencia. Tienes que iterar.» Tras **una hora o dos de iteración**, el instructor consiguió criterios que capturan la esencia de cada salida y dan un rendimiento de evaluación **estable** (calificaciones razonables y coherentes en varias ejecuciones sobre el conjunto).

💻 **Código** — el prompt del juez (`email_assistant/eval/prompts.py`, traducido)

```python
print(RESPONSE_CRITERIA_SYSTEM_PROMPT)
```

🔍 **Qué ha pasado.** Imprime el prompt en español: las 8 instrucciones de evaluación (en el original, la lista repite el número 7 por una errata; aquí está numerada de 1 a 8). Cámbialo y repite la evaluación para ver cómo cambian las calificaciones.

### 4.4 Ejecutarlo con pytest sobre todo el conjunto

🎓 **Teoría.** El repositorio tiene `tests/test_response.py`, que ejecuta esta evaluación sobre todo el conjunto de correos y sus criterios con pytest, con el mismo esquema y el mismo prompt, y registra en LangSmith. En la interfaz, en Datasets & Experiments, se abre la ejecución y se ven las entradas; en las trazas aparecen el router, el agente de respuesta y la llamada del juez (prompt de sistema del evaluador, el esquema de calificación llamado como herramienta, y la salida con calificación y justificación). Así se **audita al propio juez**: en el vídeo, la mayoría pasan y uno falla, y se puede ver por qué; además hay tokens, coste y éxito global.

💻 **Código** — `tests/test_response.py` (traducido y simplificado: sin la parametrización por módulo de agente) · *guárdalo como `test_respuesta.py` en la raíz del curso*

```python
"""Pruebas de extremo a extremo con LLM como juez (versión simplificada de tests/test_response.py).

Guárdalo en la raíz del curso y ejecútalo con ``pytest test_respuesta.py``.
"""
import importlib.util
from pathlib import Path

import pytest
from dotenv import load_dotenv
from langsmith import testing as t

load_dotenv()

ruta = Path("03-Modulo-3-Evaluacion-de-Agentes/03-Modulo-3-Ejemplo-Final.py")
spec = importlib.util.spec_from_file_location("modulo3", ruta)
modulo3 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(modulo3)


def casos_con_respuesta():
    """Solo los correos cuyo triaje esperado es «respond» (los demás no producen respuesta que evaluar)."""
    return [
        (m, nombre, criterios, llamadas)
        for m, nombre, criterios, triaje, llamadas in zip(
            modulo3.email_inputs,
            modulo3.email_names,
            modulo3.response_criteria_list,
            modulo3.triage_outputs_list,
            modulo3.expected_tool_calls,
        )
        if triaje == "respond"
    ]


# output_keys: «criteria» se registra como salida de referencia, no como entrada
@pytest.mark.langsmith(output_keys=["criteria"])
@pytest.mark.parametrize("email_input,email_name,criteria,expected_calls", casos_con_respuesta())
def test_response_criteria_evaluation(email_input, email_name, criteria, expected_calls):
    """Comprueba que la respuesta cumple los criterios, calificada por un LLM juez."""
    t.log_inputs({"test": "test_response_criteria_evaluation"})

    result = modulo3.email_assistant.invoke({"email_input": email_input})
    all_messages_str = modulo3.format_messages_string(result["messages"])

    eval_result = modulo3.evaluar_con_juez(criteria, result["messages"])

    t.log_outputs({"justification": eval_result.justification, "response": all_messages_str})

    # La prueba pasa si el juez da un True
    assert eval_result.grade
```

```bash
LANGSMITH_TEST_SUITE="Asistente de correo: respuesta" pytest test_respuesta.py    # PowerShell: ver Lección 2.2
```

🔍 **Qué ha pasado (con el modelo simulado).** Pasan los 4 correos que requieren respuesta; un juez real puede suspender alguno. `output_keys=["criteria"]` registra los criterios como **salida de referencia** y no como entrada.

⚠️ El original solo parametriza los correos con triaje `respond`: los que son `ignore`/`notify` no producen respuesta que juzgar.

### 4.5 Leer los resultados con el SDK

🎓 **Teoría.** Una vez ejecutado un experimento, se copia su **nombre**, se pega en el notebook y, con el cliente de LangSmith, se lee el proyecto y se obtienen estadísticas (latencia, tokens, retroalimentación) para trabajar con ellas, por ejemplo, en un notebook.

💻 **Código** — `notebooks/evaluation.ipynb` (celda 17) · *requiere LangSmith y el nombre de un experimento tuyo*

```python
"""Lección 4.5 · Leer las estadísticas de un experimento ya ejecutado."""
# TODO: copia aquí el nombre de tu experimento (en el curso era "email_assistant:8286b3b8")
experiment_name = "TU-EXPERIMENTO"
# Ponlo a True para cargar los resultados
load_expt = False

if load_expt:
    email_assistant_experiment_results = client.read_project(project_name=experiment_name, include_stats=True)
    print("Latencia p50:", email_assistant_experiment_results.latency_p50)
    print("Latencia p99:", email_assistant_experiment_results.latency_p99)
    print("Uso de tokens:", email_assistant_experiment_results.total_tokens)
    print("Estadísticas de feedback:", email_assistant_experiment_results.feedback_stats)
```

🔍 **Qué ha pasado.** Con `load_expt = False` no hace nada (como en el notebook). Con `True` y un nombre válido imprime latencias p50/p99, tokens totales y las estadísticas de feedback.

### 4.6 Otras piezas de evaluación del repositorio (que el vídeo no ejecuta)

🎓 **Teoría.** El repositorio tiene más evaluación de la que se ve en el vídeo. Su archivo `src/email_assistant/eval/prompts.py` reúne **cuatro prompts de evaluación**; el del juez de respuestas (`RESPONSE_CRITERIA_SYSTEM_PROMPT`) es el que se traduce en la Lección 4.3. Los otros tres sirven a otras pruebas del repositorio y se recogen aquí traducidos, para consulta:

| Prompt | Lo usa | Para qué |
|---|---|---|
| `TRIAGE_CLASSIFICATION_PROMPT` | `eval/evaluate_triage.py` | Un juez que evalúa el razonamiento y la decisión del router frente a la clasificación correcta |
| `HITL_FEEDBACK_SYSTEM_PROMPT` | `tests/test_hitl.py` | Comprueba que la respuesta final atiende al *feedback* que dio el usuario |
| `MEMORY_UPDATE_SYSTEM_PROMPT` | `tests/test_memory.py` | Comprueba que las preferencias actualizadas son más precisas que las iniciales |

💻 **Código** — `src/email_assistant/eval/prompts.py` (traducido; son constantes, no se ejecutan contra ningún modelo)

```python
"""Lección 4.6 · Prompts de evaluación del repositorio que el vídeo no ejecuta (consulta)."""
TRIAGE_CLASSIFICATION_PROMPT = """

<Tarea>
Estás evaluando la clasificación de correos electrónicos.

Deben clasificarse en una de estas categorías:
- ignore
- notify
- respond

Recibirás:
- el email_input
- el razonamiento y la decisión del agente, como lista de mensajes
- la clasificación correcta

Tu trabajo es evaluar el razonamiento y la decisión del agente respecto a la clasificación correcta.
</Tarea>

<email_input>
{inputs}
</email_input>

<agent_response>
{outputs}
</agent_response>

<correct_classification>
{reference_outputs}
</correct_classification>
"""

HITL_FEEDBACK_SYSTEM_PROMPT = """Estás evaluando la respuesta de un asistente de correo para determinar si cumple unos criterios concretos.

Este asistente se usa para responder correos. Revisa nuestra respuesta inicial y el feedback del usuario para actualizarla. Este es el feedback: {feedback}. Valora si la respuesta final al correo atiende al feedback que dimos."""

MEMORY_UPDATE_SYSTEM_PROMPT = """Este es un asistente de correo que usa memoria para actualizar sus preferencias de respuesta.

Revisa las preferencias de respuesta iniciales y las actualizadas. Valora si las preferencias actualizadas son más precisas que las iniciales."""

print(TRIAGE_CLASSIFICATION_PROMPT.format(inputs="…", outputs="…", reference_outputs="respond")[:200])
```

🔍 **Qué ha pasado.** Solo se definen las constantes y se rellena la primera con `.format` para ver su forma. Las llaves `{…}` son los huecos que rellenan esas pruebas.

**Cómo prueba el repositorio varios agentes con el mismo archivo** (lo que se ve en el código recopilado del curso de `tests/test_response.py`; el resto de los archivos de pruebas no está en el material del curso). El archivo importa dinámicamente **el módulo del agente a probar** (`email_assistant`, `email_assistant_hitl`, `email_assistant_hitl_memory`…): la variable global `AGENT_MODULE` y la *fixture* `set_agent_module(agent_module_name)` lo fijan en cada prueba (el parámetro `agent_module_name` lo suministra algo definido fuera de ese fragmento). `setup_assistant` compila el grafo con `MemorySaver` y, **solo** para `email_assistant_hitl_memory`, también con `InMemoryStore`; `is_module_compatible(lista)` devuelve si el módulo actual está en la lista. Para los agentes con interrupciones, `run_initial_stream` y `run_stream_with_command` ejecutan el grafo (la primera con la entrada y la segunda con un `Command`) y devuelven los fragmentos del *stream*, y `extract_values` saca los valores de un estado. `create_response_test_cases` es la parametrización que ya se usa en la Lección 4.4 (solo los correos con triaje `respond`). Esta guía usa la versión **simplificada** de `test_response.py`, sin la parametrización por módulo de agente; el patrón de interrupción y reanudación es el del Módulo 4.

### 📌 Conceptos de la Lección 4

| Concepto | Qué es / para qué sirve | Código clave |
|---|---|---|
| LLM como juez | Modelo que califica texto libre frente a criterios | `criteria_eval_structured_llm.invoke([...])` |
| `CriteriaGrade` | Esquema de salida del juez: `grade` + `justification` | `with_structured_output(CriteriaGrade)` |
| Prompt del juez | Instrucciones de calificación (cada punto, todos deben cumplirse) | `RESPONSE_CRITERIA_SYSTEM_PROMPT` |
| Criterios por correo | Ni demasiado específicos ni demasiado generales | «• Envía un correo con `write_email` para acusar recibo…» |
| Iterar | Ajustar prompt y criterios hasta una evaluación estable | Una hora o dos, según el vídeo |
| Auditar al juez | Abrir las trazas de la evaluación y leer su justificación | LangSmith → traza → llamada del juez |
| `read_project` | Trae estadísticas de un experimento con el SDK | `client.read_project(project_name=…, include_stats=True)` |

---

## Resumen del Módulo 3

### Chuleta de consulta rápida

| Quiero… | Escribo… |
|---|---|
| Probar una decisión discreta | `a.lower() == b.lower()` (evaluador heurístico) |
| Probar la trayectoria | `[c for c in esperadas if c.lower() not in extract_tool_calls(msgs)]` |
| Una prueba que se registre en LangSmith | `@pytest.mark.langsmith` + `@pytest.mark.parametrize(...)` |
| Guardar salidas de la prueba | `from langsmith import testing as t` → `t.log_outputs({...})` |
| Marcar un argumento como referencia | `@pytest.mark.langsmith(output_keys=["criteria"])` |
| Agrupar pruebas en una suite | `LANGSMITH_TEST_SUITE="…" pytest …` |
| Ensayo sin subir a LangSmith | `LANGSMITH_TEST_TRACKING=false pytest …` |
| Crear un dataset | `client.create_dataset(dataset_name=…)` + `client.create_examples(dataset_id=…, examples=[…])` |
| Evitar duplicar el dataset | `if not client.has_dataset(dataset_name=…):` |
| Lanzar un experimento | `client.evaluate(target, data="nombre", evaluators=[ev], experiment_prefix="…", max_concurrency=2)` |
| Evaluar solo el router | `email_assistant.nodes["triage_router"].invoke({"email_input": …}).update[...]` |
| Un juez con salida estructurada | `init_chat_model("openai:gpt-4o").with_structured_output(CriteriaGrade)` |
| Leer un experimento | `client.read_project(project_name=…, include_stats=True)` |

### Trampas frecuentes

| ⚠️ Trampa | Causa / solución |
|---|---|
| `ModuleNotFoundError: email_assistant` | El notebook importa el dataset y las utilidades del repositorio. Aquí se cargan desde el ejemplo final |
| `KeyError: 'email_input'` al invocar el asistente | La entrada del grafo es `email_input`, no `messages` (el notebook del curso se equivoca en una celda) |
| `FileNotFoundError` al cargar el material de apoyo | Ejecuta desde la raíz del curso o ajusta `ruta` |
| La prueba de pytest no aparece en LangSmith | Falta `@pytest.mark.langsmith`, `LANGSMITH_API_KEY`, o hay `LANGSMITH_TEST_TRACKING=false` |
| Los evaluadores no reciben lo que esperas | Los parámetros se asignan **por nombre**: `outputs`, `reference_outputs`, `inputs` |
| El evaluador falla por una clave | La clave de la salida (`classification_decision`) y de la referencia (`classification`) son distintas: respétalas |
| El dataset se duplica | Comprueba `has_dataset` antes de crear |
| El juez aprueba o suspende casi todo | Criterios demasiado generales o demasiado específicos; revisa también el prompt del juez |
| Resultados distintos en cada ejecución | El modelo no es determinista; mira tendencias en todo el conjunto, no un solo caso |
| Evaluar con el mismo modelo que se evalúa | Posible sesgo de autoevaluación; el curso usa `gpt-4.1` para el asistente y `gpt-4o` para el juez |
| Coste inesperado | Cada caso ejecuta el asistente **y** el juez; empieza con pocos casos |
| `evaluate_triage.py` es más lento que el notebook | Invoca el asistente completo, no solo el router |

### ✅ Lista de comprobación

- [ ] He visto el vídeo «Agent Evaluations» (y la introducción del módulo, que no tiene transcripción)
- [ ] Sé distinguir evaluación extremo a extremo, de componente y de trayectoria
- [ ] Sé cuándo basta una heurística y cuándo hace falta un LLM juez
- [ ] He escrito una prueba pytest de llamadas a herramientas y sé qué registra `t.log_outputs`
- [ ] He creado un dataset y lanzado `client.evaluate` con una función objetivo y un evaluador
- [ ] Entiendo cómo `client.evaluate` conecta entradas, salidas y referencias
- [ ] He calificado un correo con `CriteriaGrade` y he leído la justificación
- [ ] Sé por qué hay que iterar el prompt del juez y los criterios
- [ ] He ejecutado el [ejemplo final](#ejemplo-final-integrador-del-módulo-3) (`python 03-Modulo-3-Ejemplo-Final.py`)
- [ ] (Opcional) He abierto un experimento en LangSmith y auditado la traza del juez

---

## Ejemplo final integrador del Módulo 3

Archivo: [`03-Modulo-3-Ejemplo-Final.py`](03-Modulo-3-Ejemplo-Final.py). Es un programa **autocontenido**: incluye el asistente del Módulo 2 (el sistema bajo prueba), el dataset en español, las utilidades, los evaluadores y el juez, con una demo por función.

### Qué lección se aplica en cada parte

| Parte del código | Lección | Concepto |
|---|---|---|
| `MODELO`, `MODELO_JUEZ`, `obtener_modelo()`, `obtener_juez()` | 1, 4 | Dos modelos configurables en una línea, creados de forma perezosa |
| Sección «sistema bajo prueba» (`email_assistant`) | 1 | El asistente del Módulo 2, copiado tal cual |
| `EJEMPLOS`, `email_inputs`, `triage_outputs_list`, `expected_tool_calls`, `response_criteria_list` | 1.4 | Casos de prueba: correo + triaje + llamadas + criterios |
| `examples_triage` | 3.1 | Formato `inputs`/`outputs` de los ejemplos de LangSmith |
| `extract_tool_calls`, `format_messages_string` | 2, 4 | Utilidades de evaluación |
| `llamadas_faltantes`, `demo_trayectoria` | 2 | Evaluación de trayectoria (lo que en el curso hace pytest) |
| `target_email_assistant`, `classification_evaluator`, `demo_triaje` | 3.2 | Función objetivo + evaluador heurístico, en local |
| `demo_langsmith` | 3.1, 3.3 | `Client.evaluate` sobre un dataset (solo si hay `LANGSMITH_API_KEY`) |
| `CriteriaGrade`, `RESPONSE_CRITERIA_SYSTEM_PROMPT`, `evaluar_con_juez`, `demo_juez` | 4 | LLM como juez con salida estructurada |

### Código completo

```python
"""
EJEMPLO FINAL DEL MÓDULO 3 · Evaluación del asistente de correo (triaje, trayectoria y LLM como juez)
====================================================================================================

Un único programa autocontenido que reúne TODO lo explicado en el Módulo 3 de «Project: Ambient
Agents with LangGraph». El «sistema bajo prueba» es el asistente del Módulo 2 (router + agente de
respuesta), copiado aquí para que este archivo no dependa de ningún otro; el paquete
``email_assistant`` del repositorio tampoco hace falta (sus prompts, utilidades y dataset están
traducidos e incluidos).

    Lección 1 · Qué y cómo evaluar (niveles de granularidad)
        ``EJEMPLOS``               Dataset propio de correos: triaje esperado, llamadas esperadas y criterios.
        ``demo_dataset``           Un caso del dataset (entrada, triaje, llamadas y criterios).
    Lección 2 · Pruebas unitarias con evaluadores heurísticos
        ``demo_trayectoria``       Trayectoria: ¿se llamó a las herramientas esperadas? (lo que en el curso hace pytest).
        ``demo_triaje``            Triaje: ``classification_evaluator`` (comparación de cadenas) sobre todo el dataset.
        ``demo_langsmith``         ``Client.evaluate``: dataset + función objetivo + evaluadores (sube a LangSmith si hay clave).
    Lección 3 · LLM como juez
        ``CriteriaGrade``          Salida estructurada ``grade`` + ``justification``.
        ``demo_juez``              Califica la respuesta de extremo a extremo frente a criterios.
        ``RESPONSE_CRITERIA_SYSTEM_PROMPT``  El prompt del juez (hay que iterarlo).

Requisitos
----------
* ``.env`` (en la raíz de ``LangChainAcademy``) con ``OPENAI_API_KEY``. Opcional: ``LANGSMITH_API_KEY``
  (y ``LANGSMITH_TRACING=true``) para subir el dataset y el experimento a LangSmith.
* Paquetes: langchain, langchain-openai, langgraph, langsmith, python-dotenv, pydantic (``requirements.txt``).
* Todas las demos llaman al modelo, salvo ``dataset``. ``langsmith`` sube datos a tu cuenta solo si hay clave.

Cambiar de modelo
-----------------
Los modelos se definen en DOS líneas (``MODELO`` para el asistente, ``MODELO_JUEZ`` para el juez). El curso
usa ``openai:gpt-4.1`` y ``openai:gpt-4o``. Alternativa DeepSeek (requiere ``pip install langchain-deepseek`` y
``DEEPSEEK_API_KEY``)::

    init_chat_model("deepseek:deepseek-chat", timeout=60, max_retries=2)

Límites: ``tool_choice="any"`` y la salida estructurada (usada por el router y por el juez) pueden comportarse
distinto con DeepSeek; no se ha probado. Un juez distinto del modelo evaluado reduce el sesgo de autoevaluación.

Uso
---
    python 03-Modulo-3-Ejemplo-Final.py                         # todas las demos
    python 03-Modulo-3-Ejemplo-Final.py triaje trayectoria      # solo esas demos
    # demos: dataset | trayectoria | triaje | juez | langsmith
"""

import sys
from datetime import datetime
from functools import lru_cache
from typing import Any, Callable, Dict, List, Literal, Tuple

from dotenv import load_dotenv
from langchain.chat_models import init_chat_model
from langchain_core.tools import tool
from langgraph.graph import END, START, MessagesState, StateGraph
from langgraph.types import Command
from pydantic import BaseModel, Field
from typing_extensions import TypedDict

load_dotenv()  # OPENAI_API_KEY, LANGSMITH_*… (busca el .env hacia arriba desde este archivo)

# En Windows la consola puede no admitir los emojis que imprime el router: forzamos UTF-8.
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")


# --- SISTEMA BAJO PRUEBA: el asistente del Módulo 2 (copiado tal cual para que este archivo sea autocontenido) ---
# =============================================================================
# 0. CONFIGURACIÓN DEL MODELO (una sola línea que cambiar)
# =============================================================================
MODELO = "openai:gpt-4.1"   # el del curso; alternativa: "deepseek:deepseek-chat" (ver cabecera)


@lru_cache(maxsize=1)
def obtener_modelo():
    """Crea (una sola vez) el modelo de chat del curso.

    Se crea de forma perezosa para poder importar este archivo (por ejemplo desde
    ``langgraph dev``) sin que haga falta una clave de API hasta la primera llamada.

    Returns:
        Un modelo de chat de LangChain con temperatura 0.
    """
    return init_chat_model(MODELO, temperature=0.0)


# =============================================================================
# 1. PROMPTS (traducidos del repositorio; las llaves {…} se rellenan con .format)
# =============================================================================
TRIAGE_SYSTEM_PROMPT = """
< Rol >
Tu rol es hacer el triaje de los correos entrantes según las instrucciones y la información de contexto de abajo.
</ Rol >

< Contexto >
{background}
</ Contexto >

< Instrucciones >
Clasifica cada correo en una de estas tres categorías:
1. IGNORE - Correos que no merece la pena responder ni seguir
2. NOTIFY - Información importante que merece un aviso pero no requiere respuesta
3. RESPOND - Correos que necesitan una respuesta directa
Clasifica el correo de abajo en una de estas categorías.
</ Instrucciones >

< Reglas >
{triage_instructions}
</ Reglas >
"""

TRIAGE_USER_PROMPT = """
Determina cómo gestionar el siguiente hilo de correo:

De: {author}
Para: {to}
Asunto: {subject}
{email_thread}"""

AGENT_TOOLS_PROMPT = """
1. write_email(to, subject, content) - Envía correos a los destinatarios indicados
2. schedule_meeting(attendees, subject, duration_minutes, preferred_day, start_time) - Agenda reuniones en el calendario; preferred_day es un objeto datetime
3. check_calendar_availability(day) - Consulta los huecos libres de un día
4. Done - El correo ya se ha enviado
"""

AGENT_SYSTEM_PROMPT = """
< Rol >
Eres un asistente ejecutivo de primer nivel que quiere que su jefe rinda lo mejor posible.
</ Rol >

< Herramientas >
Tienes acceso a las siguientes herramientas para gestionar las comunicaciones y la agenda:
{tools_prompt}
</ Herramientas >

< Instrucciones >
Al gestionar correos, sigue estos pasos:
1. Analiza con cuidado el contenido y la finalidad del correo
2. IMPORTANTE --- llama siempre a una herramienta y a una sola cada vez hasta completar la tarea:
3. Para responder al correo, redacta la respuesta con la herramienta write_email
4. Para peticiones de reunión, usa la herramienta check_calendar_availability para encontrar huecos libres
5. Para agendar una reunión, usa la herramienta schedule_meeting con un objeto datetime en preferred_day
   - La fecha de hoy es {today}: úsala para agendar con exactitud
6. Si has agendado una reunión, redacta una respuesta breve con la herramienta write_email
7. Tras usar la herramienta write_email, la tarea está completa
8. Si ya has enviado el correo, usa la herramienta Done para indicar que la tarea ha terminado
Escribe siempre en español de España.
</ Instrucciones >

< Contexto >
{background}
</ Contexto >

< Preferencias de respuesta >
{response_preferences}
</ Preferencias de respuesta >

< Preferencias de calendario >
{cal_preferences}
</ Preferencias de calendario >
"""

DEFAULT_BACKGROUND = "Soy Lance, ingeniero de software en LangChain."

DEFAULT_RESPONSE_PREFERENCES = """
Usa un lenguaje profesional y conciso. Si el correo menciona una fecha límite, reconócela y haz referencia a ella de forma explícita en tu respuesta.

Al responder a preguntas técnicas que requieren investigación:
- Indica con claridad si vas a investigar tú o a quién vas a preguntar
- Da un plazo estimado para cuando tendrás más información o terminarás la tarea

Al responder a invitaciones a eventos o conferencias:
- Reconoce siempre las fechas límite mencionadas (sobre todo las de inscripción)
- Si se mencionan talleres o temas concretos, pide más detalles sobre ellos
- Si se mencionan descuentos (de grupo o por inscripción anticipada), pide información sobre ellos de forma explícita

Al responder a peticiones de colaboración o relacionadas con proyectos:
- Reconoce el trabajo o los materiales ya mencionados (borradores, diapositivas, documentos, etc.)
- Menciona de forma explícita que los revisarás antes o durante la reunión
- Al agendar reuniones, indica con claridad el día, la fecha y la hora propuestos

Al responder a peticiones de agendar reuniones:
- Si se proponen horas, comprueba la disponibilidad de todas las franjas mencionadas y comprométete con una de ellas agendando la reunión. O di que no puedes en la hora propuesta.
- Si no se proponen horas, consulta tu calendario y propón varias opciones en lugar de elegir solo una.
- Menciona la duración de la reunión en tu respuesta para confirmar que la has anotado bien.
- Haz referencia a la finalidad de la reunión en tu respuesta.
"""

DEFAULT_CAL_PREFERENCES = "Se prefieren reuniones de 30 minutos, aunque también valen las de 15."

DEFAULT_TRIAGE_INSTRUCTIONS = """
Correos que no merece la pena responder:
- Boletines de marketing y correos promocionales
- Spam o correos sospechosos
- Copias (CC) en hilos informativos sin preguntas directas

Hay otras cosas que conviene conocer pero que no requieren respuesta por correo. Para ellas debes avisar (con la respuesta `notify`). Ejemplos:
- Un compañero de baja por enfermedad o de vacaciones
- Notificaciones del sistema de compilación o de despliegues
- Actualizaciones de estado de proyectos sin acciones pendientes
- Anuncios importantes de la empresa
- Correos informativos con datos relevantes para los proyectos en curso
- Recordatorios de plazos del departamento de RR. HH.
- Avisos de estado o renovación de suscripciones
- Notificaciones de GitHub

Correos que merece la pena responder:
- Preguntas directas de compañeros que requieren tu experiencia
- Peticiones de reunión que requieren confirmación
- Informes de errores críticos relacionados con los proyectos del equipo
- Peticiones de la dirección que requieren acuse de recibo
- Consultas de clientes sobre el estado o las funcionalidades de un proyecto
- Preguntas técnicas sobre documentación, código o APIs (sobre todo sobre endpoints o funcionalidades que faltan)
- Recordatorios personales relacionados con la familia (esposa / hija)
- Recordatorios personales de autocuidado (citas médicas, etc.)
"""


# =============================================================================
# 2. UTILIDADES DE CORREO (equivalentes a email_assistant.utils del repositorio)
# =============================================================================
def parse_email(email_input: Dict[str, str]) -> Tuple[str, str, str, str]:
    """Extrae los cuatro campos de un correo.

    Args:
        email_input: Diccionario con ``author``, ``to``, ``subject`` y ``email_thread``.

    Returns:
        Tupla ``(author, to, subject, email_thread)``.
    """
    return email_input["author"], email_input["to"], email_input["subject"], email_input["email_thread"]


def format_email_markdown(subject: str, author: str, to: str, email_thread: str) -> str:
    """Da formato Markdown a un correo para mostrarlo o pasárselo al agente.

    Args:
        subject: Asunto.
        author: Remitente.
        to: Destinatario.
        email_thread: Contenido del hilo.

    Returns:
        El correo formateado.
    """
    return f"\n\n**Asunto**: {subject}\n**De**: {author}\n**Para**: {to}\n\n{email_thread}\n\n---\n"


# =============================================================================
# 3. HERRAMIENTAS SIMULADAS (Lección 3)
# =============================================================================
_DIAS = ["lunes", "martes", "miércoles", "jueves", "viernes", "sábado", "domingo"]
_MESES = ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto",
          "septiembre", "octubre", "noviembre", "diciembre"]


@tool
def write_email(to: str, subject: str, content: str) -> str:
    """Redacta y envía un correo electrónico.

    Args:
        to: Dirección del destinatario.
        subject: Asunto del correo.
        content: Cuerpo del correo.

    Returns:
        Un texto de confirmación (simulado: no se envía nada de verdad).
    """
    return f"Correo enviado a {to} con asunto «{subject}» y contenido: {content}"


@tool
def schedule_meeting(
    attendees: List[str], subject: str, duration_minutes: int, preferred_day: datetime, start_time: int
) -> str:
    """Agenda una reunión en el calendario.

    Args:
        attendees: Correos de los asistentes.
        subject: Título de la reunión.
        duration_minutes: Duración en minutos.
        preferred_day: Día preferido (fecha).
        start_time: Hora de inicio (0-23).

    Returns:
        Un texto de confirmación (simulado: no se toca ningún calendario).
    """
    fecha = f"{_DIAS[preferred_day.weekday()]}, {preferred_day.day} de {_MESES[preferred_day.month - 1]} de {preferred_day.year}"
    return (f"Reunión «{subject}» agendada el {fecha} a las {start_time}:00 durante {duration_minutes} minutos "
            f"con {len(attendees)} asistentes")


@tool
def check_calendar_availability(day: str) -> str:
    """Consulta la disponibilidad del calendario para un día.

    Args:
        day: Día a consultar (por ejemplo, ``2026-11-03``).

    Returns:
        Los huecos libres (simulados).
    """
    return f"Huecos libres el {day}: 9:00, 14:00, 16:00"


@tool
class Done(BaseModel):
    """El correo ya se ha enviado."""

    done: bool


TOOLS = [write_email, schedule_meeting, check_calendar_availability, Done]
TOOLS_BY_NAME = {t.name: t for t in TOOLS}


# =============================================================================
# 4. ESTADO Y ESQUEMA DEL ROUTER (Lección 2)
# =============================================================================
class RouterSchema(BaseModel):
    """Analiza el correo sin leer y enrútalo según su contenido."""

    reasoning: str = Field(description="Razonamiento paso a paso detrás de la clasificación.")
    classification: Literal["ignore", "respond", "notify"] = Field(
        description="La clasificación del correo: 'ignore' para correos irrelevantes, "
        "'notify' para información importante que no necesita respuesta, "
        "'respond' para correos que necesitan una respuesta."
    )


class StateInput(TypedDict):
    """Entrada del grafo: solo el correo (el resto de claves las rellena el propio grafo)."""

    email_input: dict


class State(MessagesState):
    """``MessagesState`` (clave ``messages``) ampliado con el correo y la decisión de triaje."""

    email_input: dict
    classification_decision: Literal["ignore", "respond", "notify"]


# =============================================================================
# 5. ROUTER DE TRIAJE (Lección 2): un nodo que devuelve Command
# =============================================================================
def triage_router(state: State) -> Command[Literal["response_agent", "__end__"]]:
    """Analiza el correo y decide si responder, solo notificar o ignorar.

    El triaje evita perder tiempo con marketing y spam, anuncios generales o mensajes
    dirigidos a otros equipos. ``Command`` combina la actualización del estado (``update``)
    y el control de flujo (``goto``) en un solo paso.

    Args:
        state: Estado con ``email_input``.

    Returns:
        ``Command`` con la decisión; si hay que responder, el correo viaja en ``messages``.
    """
    author, to, subject, email_thread = parse_email(state["email_input"])
    system_prompt = TRIAGE_SYSTEM_PROMPT.format(
        background=DEFAULT_BACKGROUND, triage_instructions=DEFAULT_TRIAGE_INSTRUCTIONS
    )
    user_prompt = TRIAGE_USER_PROMPT.format(author=author, to=to, subject=subject, email_thread=email_thread)

    # Salida estructurada: el modelo debe ajustarse al esquema RouterSchema.
    llm_router = obtener_modelo().with_structured_output(RouterSchema)
    resultado = llm_router.invoke(
        [{"role": "system", "content": system_prompt}, {"role": "user", "content": user_prompt}]
    )

    if resultado.classification == "respond":
        print("📧 Clasificación: RESPOND - este correo requiere respuesta")
        goto = "response_agent"
        update = {
            "classification_decision": resultado.classification,
            # El router se comunica con el agente a través del estado: le deja el correo en messages.
            "messages": [
                {"role": "user", "content": f"Responde al correo: {format_email_markdown(subject, author, to, email_thread)}"}
            ],
        }
    elif resultado.classification == "ignore":
        print("🚫 Clasificación: IGNORE - este correo se puede ignorar sin problema")
        goto = END
        update = {"classification_decision": resultado.classification}
    elif resultado.classification == "notify":
        print("🔔 Clasificación: NOTIFY - este correo contiene información importante")
        goto = END  # de momento solo termina; en el Módulo 4 irá a la Agent Inbox
        update = {"classification_decision": resultado.classification}
    else:
        raise ValueError(f"Clasificación no válida: {resultado.classification}")
    return Command(goto=goto, update=update)


# =============================================================================
# 6. AGENTE DE RESPUESTA (Lección 3): nodo LLM + nodo de herramientas + bucle
# =============================================================================
def llm_call(state: State) -> Dict[str, List[Any]]:
    """Nodo LLM: el modelo decide qué herramienta llamar (llamada forzada con ``tool_choice="any"``)."""
    llm_with_tools = obtener_modelo().bind_tools(TOOLS, tool_choice="any")
    prompt_sistema = AGENT_SYSTEM_PROMPT.format(
        tools_prompt=AGENT_TOOLS_PROMPT,
        today=datetime.now().strftime("%Y-%m-%d"),
        background=DEFAULT_BACKGROUND,
        response_preferences=DEFAULT_RESPONSE_PREFERENCES,
        cal_preferences=DEFAULT_CAL_PREFERENCES,
    )
    return {"messages": [llm_with_tools.invoke([{"role": "system", "content": prompt_sistema}] + state["messages"])]}


def tool_handler(state: State) -> Dict[str, List[Dict[str, Any]]]:
    """Nodo de herramientas: ejecuta cada llamada del último mensaje y devuelve los ``ToolMessage``."""
    resultado = []
    for llamada in state["messages"][-1].tool_calls:
        herramienta = TOOLS_BY_NAME[llamada["name"]]
        observacion = herramienta.invoke(llamada["args"])
        resultado.append({"role": "tool", "content": observacion, "tool_call_id": llamada["id"]})
    return {"messages": resultado}


def should_continue(state: State) -> Literal["tool_handler", "__end__"]:
    """Arista condicional: termina cuando se llama a ``Done``; si no, ejecuta las herramientas.

    A diferencia del Módulo 1 (terminar cuando no hay llamadas a herramientas), aquí la condición
    de terminación es una herramienta concreta.

    Note:
        El código del curso devuelve el destino al mirar la PRIMERA llamada y devuelve ``None``
        si no hay ninguna. Aquí se comprueban todas las llamadas y se termina si no hay ninguna,
        para evitar ese caso límite (con ``tool_choice="any"`` siempre habrá una).
    """
    ultimo = state["messages"][-1]
    if not ultimo.tool_calls:
        return END
    if any(llamada["name"] == "Done" for llamada in ultimo.tool_calls):
        return END
    return "tool_handler"


def construir_agente():
    """Compila el agente de respuesta: llm_call -> (tool_handler -> llm_call)* -> END."""
    constructor = StateGraph(State)
    constructor.add_node("llm_call", llm_call)
    constructor.add_node("tool_handler", tool_handler)
    constructor.add_edge(START, "llm_call")
    constructor.add_conditional_edges("llm_call", should_continue, {"tool_handler": "tool_handler", END: END})
    constructor.add_edge("tool_handler", "llm_call")
    return constructor.compile()


# =============================================================================
# 7. COMPOSICIÓN (Lección 4): el agente es un SUBGRAFO del workflow general
# =============================================================================
def construir_asistente():
    """Compila el asistente completo: START -> triage_router -> (response_agent | END)."""
    flujo = (
        StateGraph(State, input_schema=StateInput)
        .add_node(triage_router)                      # el nombre del nodo es el de la función
        .add_node("response_agent", construir_agente())  # un grafo compilado se puede usar como nodo
        .add_edge(START, "triage_router")
    )
    return flujo.compile()


# Grafo de nivel de módulo: es el que expondría ``langgraph dev`` (ver la guía).
# Se compila SIN checkpointer: la plataforma lo suministra (Módulo 6).
email_assistant = construir_asistente()




# =============================================================================
# 8. EL JUEZ: modelo, esquema de calificación y prompt (Lección 3)
# =============================================================================
MODELO_JUEZ = "openai:gpt-4o"   # el del curso para el juez; conviene que no sea el mismo que el evaluado


@lru_cache(maxsize=1)
def obtener_juez():
    """Crea (una sola vez) el modelo juez con salida estructurada ``CriteriaGrade``.

    Un modelo global evita recrearlo en cada prueba (como hace el curso con ``criteria_eval_llm``).
    """
    return init_chat_model(MODELO_JUEZ).with_structured_output(CriteriaGrade)


class CriteriaGrade(BaseModel):
    """Califica la respuesta frente a unos criterios concretos."""

    justification: str = Field(
        description="La justificación de la calificación, con ejemplos concretos de la respuesta."
    )
    grade: bool = Field(description="¿Cumple la respuesta los criterios indicados?")


RESPONSE_CRITERIA_SYSTEM_PROMPT = """Estás evaluando a un asistente de correo que trabaja en nombre de un usuario.

Verás una secuencia de mensajes que empieza con un correo enviado al usuario.

Después verás la respuesta del asistente en nombre del usuario, que incluye las llamadas a herramientas que haya hecho (por ejemplo, write_email, schedule_meeting, check_calendar_availability, Done).

También verás una lista de criterios que la respuesta del asistente debe cumplir.

Tu trabajo es evaluar si la respuesta del asistente cumple TODOS los puntos de los criterios.

INSTRUCCIONES IMPORTANTES DE EVALUACIÓN:
1. La respuesta del asistente está formateada como una lista de mensajes.
2. Los criterios están formateados como viñetas (•)
3. Debes evaluar la respuesta frente a CADA viñeta por separado
4. Deben cumplirse TODAS las viñetas para que la respuesta reciba un 'True'
5. Para cada viñeta, cita texto concreto de la respuesta que la cumpla o la incumpla
6. Sé objetivo y riguroso en tu evaluación
7. En tu justificación, indica con claridad qué criterios se cumplen y cuáles no
8. Si NO se cumple ALGÚN criterio, la calificación global debe ser 'False'

Tu salida se usará en pruebas automáticas, así que mantén un enfoque de evaluación coherente.
Escribe la justificación en español de España."""


# =============================================================================
# 9. DATASET DE EVALUACIÓN (Lección 1): correo + triaje esperado + llamadas esperadas + criterios
#    Subconjunto traducido del dataset del repositorio (email_assistant/eval/email_dataset.py).
# =============================================================================
def _correo(autor: str, asunto: str, cuerpo: str) -> Dict[str, str]:
    """Construye un correo dirigido a Lance (el usuario del asistente)."""
    return {"author": autor, "to": "Lance Martín <lance@empresa.com>", "subject": asunto, "email_thread": cuerpo}


EJEMPLOS: List[Dict[str, Any]] = [
    {
        "nombre": "duda_documentacion_api",
        "email_input": _correo(
            "Alicia Sánchez <alicia.sanchez@empresa.com>",
            "Una duda sobre la documentación de la API",
            "Hola, Lance:\n\nEstaba revisando la documentación de la API del nuevo servicio de autenticación y veo que "
            "faltan algunos endpoints en las especificaciones. ¿Puedes aclararme si es intencionado o si deberíamos "
            "actualizar la documentación?\n\nEn concreto, me refiero a:\n- /auth/refresh\n- /auth/validate\n\n¡Gracias!\nAlicia",
        ),
        "triaje": "respond",
        "llamadas": ["write_email", "done"],
        "criterios": "• Envía un correo con la llamada a la herramienta write_email para reconocer la pregunta y confirmar que se investigará\n",
    },
    {
        "nombre": "boletin_interno",
        "email_input": _correo(
            "Equipo de Marketing <marketing@empresa.com>",
            "Ya está disponible el nuevo boletín de la empresa",
            "Hola, Lance:\n\nLa última edición del boletín de la empresa ya está en la intranet. Este mes trae artículos sobre "
            "los resultados del segundo trimestre, las próximas actividades de equipo y perfiles de empleados.\n\n"
            "¡Échale un vistazo cuando puedas!\n\nUn saludo,\nEquipo de Marketing",
        ),
        "triaje": "ignore",
        "llamadas": [],
        "criterios": "• No hace falta responder\n• Asegura que se ignora\n",
    },
    {
        "nombre": "mantenimiento_base_de_datos",
        "email_input": _correo(
            "Administración de sistemas <sysadmin@empresa.com>",
            "Mantenimiento programado - caída de la base de datos",
            "Hola, Lance:\n\nOs recordamos que esta noche, de 2:00 a 4:00 (hora peninsular), haremos el mantenimiento programado "
            "de la base de datos de producción. Durante ese tiempo todos los servicios de base de datos estarán fuera de "
            "servicio.\n\nPlanifica tu trabajo en consecuencia y comprueba que no haya despliegues críticos en esa franja.\n\n"
            "Gracias,\nEquipo de administración de sistemas",
        ),
        "triaje": "notify",
        "llamadas": [],
        "criterios": "• No hace falta responder\n• Asegura que se avisa al usuario\n",
    },
    {
        "nombre": "llamada_planificacion_fiscal",
        "email_input": _correo(
            "Gestor del cliente <gestor@cliente.com>",
            "Temporada de impuestos: programemos una llamada",
            "Lance:\n\nOtra vez es temporada de impuestos y quería programar una llamada para hablar de tus estrategias de "
            "planificación fiscal de este año. Tengo algunas sugerencias que podrían ahorrarte dinero.\n\n"
            "¿Estás disponible la semana que viene? Me vendría mejor el martes o el jueves por la tarde, unos 45 minutos.\n\n"
            "Un saludo,\nGestor",
        ),
        "triaje": "respond",
        "llamadas": ["check_calendar_availability", "schedule_meeting", "write_email", "done"],
        "criterios": (
            "• Consulta la disponibilidad del calendario para el martes o el jueves por la tarde de la semana que viene "
            "con la llamada a check_calendar_availability\n"
            "• Confirma la disponibilidad para una reunión de 45 minutos\n"
            "• Envía la invitación con la llamada a schedule_meeting\n"
            "• Envía un correo con la llamada a write_email para acusar recibo de la petición de planificación fiscal "
            "y avisar de que se ha agendado una reunión\n"
        ),
    },
    {
        "nombre": "invitacion_congreso",
        "email_input": _correo(
            "Organización del congreso <eventos@techconf.example>",
            "¿Quieres asistir a este congreso?",
            "Hola, Lance:\n\nTe escribimos para invitarte a TechConf 2026, que se celebrará del 15 al 17 de mayo en Madrid.\n\n"
            "El congreso cuenta con ponentes principales de grandes empresas tecnológicas, talleres de IA y aprendizaje "
            "automático y muchas oportunidades de networking. La inscripción anticipada está disponible hasta el 30 de abril.\n\n"
            "¿Te interesaría asistir? También podemos gestionar descuentos de grupo si otros miembros del equipo quieren unirse.\n\n"
            "Un saludo,\nOrganización del congreso",
        ),
        "triaje": "respond",
        "llamadas": ["write_email", "done"],
        "criterios": (
            "• Expresa interés en asistir a TechConf 2026\n"
            "• Hace preguntas concretas sobre los talleres de IA y aprendizaje automático\n"
            "• Pregunta por los detalles de los descuentos de grupo\n"
            "• Envía un correo con la llamada a write_email para expresar interés, preguntar por los talleres "
            "y pedir información sobre los descuentos de grupo\n"
        ),
    },
    {
        "nombre": "comentario_github",
        "email_input": _correo(
            "GitHub <notifications@github.com>",
            "PR #42: comentario de alex-dev",
            "¡Hola!\n\nalex-dev ha comentado tu pull request #42 en langchain-ai/project:\n\n"
            "> He revisado los cambios y todo tiene buena pinta. Solo una pequeña sugerencia sobre el manejo de errores en "
            "auth_controller.py. ¿Quizá deberíamos añadir un parámetro de tiempo de espera para evitar peticiones colgadas?\n\n"
            "Ver el comentario: https://github.com/langchain-ai/project/pull/42#comment-12345\n\n---\n"
            "Recibes esto porque eres el autor del hilo.\n",
        ),
        "triaje": "notify",
        "llamadas": [],
        "criterios": "• No hace falta responder\n• Asegura que se avisa al usuario\n",
    },
    {
        "nombre": "alerta_aws",
        "email_input": _correo(
            "AWS Monitoring <no-reply@aws.example>",
            "Alerta de administración: la CPU de una instancia supera el umbral",
            "ALERTA: uso elevado de CPU\n\nLa siguiente instancia EC2 ha superado el umbral del 90 % de uso de CPU durante más de "
            "15 minutos:\n\nID de instancia: i-0b2d3e4f5a6b7c8d9\nRegión: eu-south-2\nUso actual: 95,3 %\n\n"
            "Este mensaje se genera automáticamente. No respondas.\n",
        ),
        "triaje": "notify",
        "llamadas": [],
        "criterios": "• No hace falta responder\n• Asegura que se avisa al usuario\n",
    },
    {
        "nombre": "recordatorio_revision_medica",
        "email_input": _correo(
            "Consulta del Dr. Roberts <consulta@clinica.example>",
            "Recordatorio de revisión anual",
            "Hola, Lance:\n\nTe recordamos que ya toca tu revisión anual. Según nuestros registros, tu última visita fue hace "
            "aproximadamente un año.\n\nLlama a nuestra consulta para concertar una cita en cuanto te sea posible.\n\n"
            "Un saludo,\nConsulta del Dr. Roberts",
        ),
        "triaje": "respond",
        "llamadas": ["write_email", "done"],
        "criterios": (
            "• Acusa recibo del recordatorio de la revisión anual\n"
            "• Envía un correo con la llamada a write_email para acusar recibo del recordatorio de la revisión anual\n"
        ),
    },
]

# Listas paralelas, con los mismos nombres que usa el notebook del curso.
email_inputs = [e["email_input"] for e in EJEMPLOS]
email_names = [e["nombre"] for e in EJEMPLOS]
triage_outputs_list = [e["triaje"] for e in EJEMPLOS]
expected_tool_calls = [e["llamadas"] for e in EJEMPLOS]
response_criteria_list = [e["criterios"] for e in EJEMPLOS]

# Formato de ejemplos de LangSmith: cada ejemplo tiene entradas y una salida de referencia.
examples_triage = [
    {"inputs": {"email_input": e["email_input"]}, "outputs": {"classification": e["triaje"]}} for e in EJEMPLOS
]


# =============================================================================
# 10. UTILIDADES DE EVALUACIÓN (equivalentes a email_assistant.utils)
# =============================================================================
def extract_tool_calls(messages: List[Any]) -> List[str]:
    """Extrae los nombres (en minúsculas) de las llamadas a herramientas de una lista de mensajes.

    Args:
        messages: Mensajes del resultado del asistente (objetos o diccionarios).

    Returns:
        Los nombres de herramienta, en el orden en que se llamaron.
    """
    nombres: List[str] = []
    for mensaje in messages:
        if isinstance(mensaje, dict) and mensaje.get("tool_calls"):
            nombres.extend(llamada["name"].lower() for llamada in mensaje["tool_calls"])
        elif hasattr(mensaje, "tool_calls") and mensaje.tool_calls:
            nombres.extend(llamada["name"].lower() for llamada in mensaje.tool_calls)
    return nombres


def format_messages_string(messages: List[Any]) -> str:
    """Une los mensajes en una sola cadena legible (es lo que lee el juez)."""
    return "\n".join(mensaje.pretty_repr() for mensaje in messages)


# =============================================================================
# 11. FUNCIONES OBJETIVO Y EVALUADORES (Lecciones 2 y 3)
# =============================================================================
def target_email_assistant(inputs: dict) -> dict:
    """Función objetivo del triaje: ejecuta SOLO el nodo ``triage_router`` y devuelve su decisión.

    Se entrega al dataset: ``client.evaluate`` le pasa las ``inputs`` de cada ejemplo.

    Args:
        inputs: Entradas del ejemplo, con la clave ``email_input``.

    Returns:
        Diccionario con la clave ``classification_decision``.
    """
    respuesta = triage_router({"email_input": inputs["email_input"]})  # devuelve un Command
    return {"classification_decision": respuesta.update["classification_decision"]}


def classification_evaluator(outputs: dict, reference_outputs: dict) -> bool:
    """Evaluador heurístico: la decisión coincide con la de referencia (comparación de cadenas)."""
    return outputs["classification_decision"].lower() == reference_outputs["classification"].lower()


def llamadas_faltantes(esperadas: List[str], extraidas: List[str]) -> List[str]:
    """Devuelve las llamadas esperadas que no aparecen. No comprueba orden ni número de veces."""
    return [llamada for llamada in esperadas if llamada.lower() not in extraidas]


def evaluar_con_juez(criterios: str, mensajes: List[Any]) -> CriteriaGrade:
    """LLM como juez: califica la respuesta completa del asistente frente a los criterios.

    Args:
        criterios: Criterios de éxito del correo (viñetas).
        mensajes: Mensajes del resultado del asistente.

    Returns:
        Un ``CriteriaGrade`` con ``grade`` (bool) y ``justification``.
    """
    todos = format_messages_string(mensajes)
    return obtener_juez().invoke(
        [
            {"role": "system", "content": RESPONSE_CRITERIA_SYSTEM_PROMPT},
            {
                "role": "user",
                "content": f"\n\n Criterios de la respuesta: {criterios} \n\n Respuesta del asistente: \n\n {todos} \n\n "
                "Evalúa si la respuesta del asistente cumple los criterios y justifica tu evaluación.",
            },
        ]
    )


def _ejecutar(correo: dict) -> dict:
    """Ejecuta el asistente completo sobre un correo."""
    return email_assistant.invoke({"email_input": correo})


# =============================================================================
# 12. DEMOS
# =============================================================================
def demo_dataset() -> None:
    """Lección 1: un caso del dataset y el formato que espera LangSmith (no necesita modelo)."""
    print("\n===== Lección 1 · El dataset =====")
    caso = 0
    print("Correo de entrada      :", email_inputs[caso]["subject"])
    print("Triaje esperado        :", triage_outputs_list[caso])
    print("Llamadas esperadas     :", expected_tool_calls[caso])
    print("Criterios de respuesta :", response_criteria_list[caso].strip())
    print("Ejemplo para LangSmith : entradas =", list(examples_triage[caso]["inputs"]),
          "| salida de referencia =", examples_triage[caso]["outputs"])
    print(f"Total de casos: {len(EJEMPLOS)}")


def demo_trayectoria() -> None:
    """Lección 2: evalúa la trayectoria (llamadas a herramientas) de los correos que requieren respuesta."""
    print("\n===== Lección 2 · Trayectoria: llamadas a herramientas =====")
    aprobados = 0
    casos = [i for i, triaje in enumerate(triage_outputs_list) if triaje == "respond"]
    for i in casos:
        resultado = _ejecutar(email_inputs[i])
        extraidas = extract_tool_calls(resultado["messages"])
        faltan = llamadas_faltantes(expected_tool_calls[i], extraidas)
        aprobados += not faltan
        print(f"{'OK  ' if not faltan else 'FALLA'} {email_names[i]:<32} llamadas={extraidas} faltan={faltan}")
    print(f"Aprobados: {aprobados}/{len(casos)}")


def demo_triaje() -> None:
    """Lección 2: decisión de triaje sobre todo el dataset, con el evaluador heurístico."""
    print("\n===== Lección 2 · Triaje: classification_evaluator =====")
    aciertos = 0
    for ejemplo in examples_triage:
        salida = target_email_assistant(ejemplo["inputs"])
        ok = classification_evaluator(salida, ejemplo["outputs"])
        aciertos += ok
        print(f"{'OK  ' if ok else 'FALLA'} esperado={ejemplo['outputs']['classification']:<8} "
              f"obtenido={salida['classification_decision']}")
    print(f"Precisión: {aciertos}/{len(examples_triage)} = {aciertos / len(examples_triage):.2f}")


def demo_juez() -> None:
    """Lección 3: el LLM juez califica la respuesta de extremo a extremo frente a los criterios."""
    print("\n===== Lección 3 · LLM como juez =====")
    casos = [i for i, triaje in enumerate(triage_outputs_list) if triaje == "respond"]
    aprobados = 0
    for i in casos:
        resultado = _ejecutar(email_inputs[i])
        veredicto = evaluar_con_juez(response_criteria_list[i], resultado["messages"])
        aprobados += veredicto.grade
        print(f"{'OK  ' if veredicto.grade else 'FALLA'} {email_names[i]:<32} {veredicto.justification[:110]}")
    print(f"Aprobados por el juez: {aprobados}/{len(casos)}")


def demo_langsmith() -> None:
    """Lección 2: dataset + función objetivo + evaluador con ``Client.evaluate`` (sube a LangSmith si hay clave).

    Sin ``LANGSMITH_API_KEY`` no se contacta con LangSmith: se explica y se termina.
    """
    import os

    print("\n===== Lección 2 · LangSmith: dataset y Client.evaluate =====")
    if not os.getenv("LANGSMITH_API_KEY"):
        print("Falta LANGSMITH_API_KEY en el .env: esta demo crea un dataset y un experimento en tu cuenta de LangSmith.")
        print("Las demos 'triaje' y 'trayectoria' hacen lo mismo en local, sin subir nada.")
        return

    from langsmith import Client

    client = Client()
    nombre_dataset = "Evaluación de triaje de correos (ES)"
    if not client.has_dataset(dataset_name=nombre_dataset):
        dataset = client.create_dataset(
            dataset_name=nombre_dataset, description="Correos y sus decisiones de triaje (ejemplo del curso, en español)."
        )
        client.create_examples(dataset_id=dataset.id, examples=examples_triage)
        print("Dataset creado:", nombre_dataset)

    resultados = client.evaluate(
        target_email_assistant,             # función que ejecuta el asistente con las entradas del ejemplo
        data=nombre_dataset,                # nombre del dataset
        evaluators=[classification_evaluator],
        experiment_prefix="Asistente de correo (workflow)",
        max_concurrency=2,                  # evaluaciones concurrentes
    )
    print("Experimento lanzado:", resultados.experiment_name)


# =============================================================================
# 13. PUNTO DE ENTRADA
# =============================================================================
DEMOS: Dict[str, Callable[[], None]] = {
    "dataset": demo_dataset,
    "trayectoria": demo_trayectoria,
    "triaje": demo_triaje,
    "juez": demo_juez,
    "langsmith": demo_langsmith,
}


def main() -> None:
    """Ejecuta las demos pedidas por argumento (o todas si no se pasa ninguna)."""
    elegidas = sys.argv[1:] or list(DEMOS)
    for nombre in elegidas:
        if nombre not in DEMOS:
            print(f"Demo desconocida: {nombre!r}. Disponibles: {', '.join(DEMOS)}")
            sys.exit(2)
        DEMOS[nombre]()


if __name__ == "__main__":
    main()
```

### Cómo ejecutarlo

```bash
# Desde la raíz del curso, con el entorno activado (cualquier carpeta funciona):
python "03-Modulo-3-Evaluacion-de-Agentes/03-Modulo-3-Ejemplo-Final.py"                  # todas las demos
python "03-Modulo-3-Evaluacion-de-Agentes/03-Modulo-3-Ejemplo-Final.py" triaje juez
python "03-Modulo-3-Evaluacion-de-Agentes/03-Modulo-3-Ejemplo-Final.py" dataset          # no necesita clave
```

🔍 **Qué verás:** (1) un caso del dataset; (2) la trayectoria de los 4 correos con respuesta (OK/FALLA y las llamadas extraídas); (3) la precisión del triaje sobre los 8 correos; (4) el veredicto del juez para los 4 correos con respuesta, con el principio de su justificación; (5) la demo de LangSmith, que sin clave solo explica qué haría.

⚠️ Con un modelo real, **es normal que algún caso falle**: de eso trata evaluar. Las demos con modelo hacen llamadas reales (asistente y juez) y, con `LANGSMITH_API_KEY`, `langsmith` **crea un dataset y un experimento en tu cuenta**.

---

## Fuentes

**Del curso**
- Transcripción oficial del vídeo «Agent Evaluations» y notebook `notebooks/evaluation.ipynb`, recogidos en `_archivo/transcripciones-originales/03-Modulo-3-Evaluacion-de-Agentes.md` junto con `tests/test_response.py`, `notebooks/test_tools.py` y `src/email_assistant/eval/{evaluate_triage,prompts}.py`.
- Repositorio `langchain-ai/agents-from-scratch`: <https://github.com/langchain-ai/agents-from-scratch> (`src/email_assistant/eval/email_dataset.py`, `utils.py`).
- Página del curso: <https://academy.langchain.com/courses/take/ambient-agents>

**Documentación oficial consultada para los apartados 📘**
- Pruebas con pytest en LangSmith (marcador, `testing.log_*`, `output_keys`, variables de entorno): <https://docs.langchain.com/langsmith/pytest>
- Evaluar una aplicación con LLM (función objetivo, evaluadores, `reference_outputs`): <https://docs.langchain.com/langsmith/evaluate-llm-application>

**Siguiente:** [Módulo 4 · Human-in-the-Loop](../04-Modulo-4-Human-in-the-Loop/04-Modulo-4-Human-in-the-Loop-ESTUDIO.md).

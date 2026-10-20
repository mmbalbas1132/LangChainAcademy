# Módulo 2 · Evaluación offline (Test)

> **Curso:** Building Reliable Agents with LangSmith (LangChain Academy)
> **Fuentes:** lecciones oficiales en texto (páginas de `langchain-ai.github.io/lca-lessons/reliable-agents/`, incrustadas en la plataforma) y repositorio `langchain-ai/lca-reliable-agents`. Página: https://academy.langchain.com/courses/take/building-reliable-agents
> **Nota de fidelidad:** este curso se imparte con **lecciones en texto**; algunas llevan un vídeo de Descript, cuyo enlace se indica pero **sin transcripción accesible** (no hay archivo de transcripciones), por lo que no se resumen. Tampoco hay transcripción de los vídeos «Course Introduction», «Getting Set Up (Video)», introducciones de módulo y «Conclusion». Aquí se traduce la **versión en texto**. Los bloques de código, comandos y prompts van **sin modificar** (solo la versión **Python**: se omite todo lo de TypeScript); los comentarios del código, nombres de dataset y salidas de ejemplo se dejan en inglés. Las capturas y diagramas no se incluyen (se indica con una nota en cursiva). Las encuestas de feedback de cada módulo no se incluyen.

## Introducción

El proceso de cuatro pasos para crear evaluaciones (decidir qué medir, dataset, evaluador, experimento) y tres tipos de evaluador: basado en código, LLM como juez y por pares. Contiene 6 lecciones: «Evaluating Agents», «Creating Datasets», «Running Experiments», «Eval 1: Code-based Eval», «Eval 2: LLM-as-Judge» y «Eval 3: Pairwise Evaluations».

**Ideas clave**
- Niveles: paso/unitaria, respuesta final (extremo a extremo) y trayectoria; métricas operativas, de calidad de salida y de trayectoria.
- Dataset: entradas, salidas de referencia opcionales y metadatos; empezar pequeño y crecer con feedback y evaluaciones online.
- `evaluate()` une función objetivo + dataset + evaluadores (`aevaluate()` y `max_concurrency` para trabajos grandes); también hay integración con pytest.
- Código si puedes escribir una función que decida de forma fiable; LLM como juez con alcance estrecho, salida binaria/categórica y alineado con revisores humanos.
- Por pares cuando es difícil puntuar una respuesta sola pero fácil comparar dos (`randomize_order=True` contra el sesgo de posición).

---

## Evaluar agentes

El Módulo 1 fue pruebas manuales: ejecutar, leer la traza, arreglar, repetir. Está bien para un puñado de escenarios. Deja de servir en cuanto iteras rápido, cambias de modelo o añades herramientas, porque no puedes volver a ejecutar todo manualmente en cada cambio.

**Necesitas pruebas automáticas.** Eso son las evaluaciones (o *evals*): el lado sistemático de la fase **Test** del ADLC.

Recuerda para qué sirven las evaluaciones. Las entradas son infinitas y los agentes no son deterministas, así que no estás demostrando corrección. Estás detectando errores obvios, protegiéndote de regresiones y comparando versiones con A/B cuando un cambio es subjetivo. Lo justo de confianza para desplegar. Monitor se encarga del resto.

### Enfoque de evaluación

Las evaluaciones pueden tener varios niveles y métricas.

#### Nivel o alcance

***Evaluación de paso o unitaria (Step or Unit)***: evalúa un solo paso o decisión del agente, como una llamada a herramienta, una consulta de recuperación o una función de parseo. Si puedes definir la entrada y la salida esperadas de un componente, puedes probarlo de forma aislada. Ver [documentación](https://docs.langchain.com/langsmith/evaluation-approaches#evaluating-a-single-step-of-an-agent).

***Respuesta final o evaluación de extremo a extremo (Final Response o End-To-End)***: entra una entrada, sale una salida. Aplicas una entrada y evalúas la respuesta final del agente. Suele ser la evaluación más sencilla de montar, porque las entradas y salidas están a mano. Aun así puedes usar la información de la traza de los pasos internos para informar tu evaluación. En este curso probamos de extremo a extremo pero usamos la traza para inspeccionar el comportamiento interno. Ver [documentación](https://docs.langchain.com/langsmith/evaluation-approaches#evaluating-an-agent%E2%80%99s-final-response).

***Trayectoria (Trajectory)***: evalúa el camino que sigue tu agente, no solo dónde acaba. Puede medir el número de pasos, el número de llamadas a herramientas, su orden y más. Examinar las trazas suele revelar que el camino del agente hasta la respuesta final es subóptimo aunque la respuesta sea correcta. Con LangSmith puedes usar la traza completa del agente para construir un LLM como juez que evalúe la trayectoria. Ver [documentación](https://docs.langchain.com/langsmith/evaluation-approaches#evaluating-an-agent%E2%80%99s-trajectory).

#### Métricas

##### Métricas operativas

* Latencia, tiempo hasta el primer token, tiempo de respuesta de extremo a extremo.
* Uso de tokens (entrada, salida, total).
* Coste por ejecución o por sesión.

##### Métricas de calidad de la salida

* Corrección o exactitud frente a una respuesta de referencia.
* Relevancia: ¿la respuesta aborda realmente la pregunta?
* Fidelidad o fundamentación (*faithfulness/groundedness*): ¿la salida se apoya en el contexto recuperado o está alucinada?
* Toxicidad o seguridad: ¿la salida es dañina o inapropiada?
* Concisión: ¿es adecuadamente breve o innecesariamente verbosa?

##### Métricas de trayectoria

* Finalización de la tarea o tasa de éxito: ¿terminó realmente el agente la tarea?
* Selección o exactitud de llamadas a herramientas: ¿eligió las herramientas correctas y las llamó bien?
* Planificación: ¿creó el agente un plan y lo siguió?
* Eficiencia: ¿completó la tarea sin repetir pasos ni hacer llamadas redundantes a herramientas?

### Crear evaluaciones

Crear evaluaciones sigue un flujo de cuatro pasos:

#### 1. Decide tu evaluación

Empieza identificando qué quieres medir. Pueden ser fallos concretos que hayas encontrado o métricas que importan para el éxito de tu agente: calidad de respuesta, tasa de finalización de tareas, latencia o coste.

La pregunta clave: *¿qué me diría si mi agente funciona bien?*

#### 2. Crea un dataset

Construye una colección de casos de prueba que representen los escenarios que tu evaluación debe cubrir. Pueden ser ejemplos que fallaron antes o ejemplos que prueban a tu agente en una variedad de situaciones difíciles.

Tu dataset debe incluir las entradas que enviarás a tu agente. Puede incluir salidas esperadas y metadatos asociados.

#### 3. Crea un evaluador

Escribe la lógica que determina lo bien que lo hizo tu agente. Los evaluadores se agrupan en tres tipos:

1. Basados en código
2. LLM como juez
3. Revisión humana

Las mejores estrategias de evaluación usan alguna combinación de los tres.

#### 4. Ejecuta un experimento

Ejecuta tu evaluación contra tu agente y recoge los resultados. Un experimento pasa tu dataset por tu agente, aplica tu evaluador a cada resultado y agrega las puntuaciones.

Haz seguimiento de estos resultados en el tiempo para ver cómo afectan los cambios de tu agente al rendimiento.

### En este módulo

En las siguientes lecciones recorrerás el proceso de cuatro pasos para crear una evaluación. Al final del módulo tendrás un enfoque sistemático para crear evaluaciones que detecten regresiones, sigan el progreso y te den confianza al empezar a escalar tu agente hacia usuarios reales.

*(Imagen: el ADLC con Test resaltado.)*

Ahora estás de lleno en la fase **Test** del ADLC. El Módulo 1 fue el bucle fluido Build ↔ Test donde encontraste fallos a mano. Este módulo es donde esos hallazgos se vuelven duraderos: datasets que puedes volver a ejecutar, evaluadores que puntúan cada cambio y experimentos que mantienen la calidad en la dirección correcta mientras iteras hacia Deploy.

---

## Datasets

Un dataset es una *colección de ejemplos* usada para evaluar una aplicación. Los datasets permiten hacer evaluaciones repetibles en el tiempo con datos consistentes.

*(Imagen: concepto de dataset.)*

### Ejemplos

Cada ejemplo consta de:

* **Entradas (Inputs)**: un diccionario de variables de entrada que se pasan a tu aplicación.
* **Salidas de referencia (Reference outputs)** (opcional): un diccionario de salidas de referencia. No se pasan a tu aplicación, solo se usan en los evaluadores.
* **Metadatos (Metadata)** (opcional): un diccionario de información adicional sobre el ejemplo.

*(Imagen: concepto de ejemplo.)*

### Cómo construimos nuestro dataset

Esta es la metodología que seguimos para crear el dataset de este curso, y un proceso que puedes seguir con tus propios agentes:

1. **Empieza por tu PRD.** Tu documento de requisitos define lo que tu agente debe y no debe hacer. De aquí salen tus escenarios de prueba.
2. **Deriva escenarios de prueba del PRD.** Identifica los comportamientos clave que necesitas verificar: caminos felices, casos límite, peticiones fuera de alcance, entradas adversarias y todo lo que haya fallado antes.
3. **Escribe preguntas que cubran esos escenarios.** Puedes escribirlas a mano o usar un agente para generarlas a partir de tus escenarios. El objetivo final es una cobertura amplia: cada escenario debería tener unas cuantas preguntas que lo ejerciten. Pero **empieza pequeño**, con un número de ejemplos de alta calidad. Eso permite una iteración más rápida y dirigida (demasiados ejemplos llevan a la parálisis por análisis y a una iteración más lenta).
4. **Añade respuestas de oro si tu evaluador las necesita.** Si usas un LLM como juez que compara la salida del agente con una respuesta de referencia, inclúyelas como salidas de referencia en tu dataset.
5. **Metadatos:** puedes usarlos para guardar información adicional sobre un ejemplo, como la versión de la aplicación, el entorno o cualquier otra información que quieras asociar a un ejemplo.

No todos los datasets necesitan todo esto: depende de lo que requieran tus evaluadores. Nuestro dataset de este curso es simple, solo con preguntas de entrada.

A menudo, construir un dataset es una gran oportunidad para involucrar a expertos del dominio o la materia. Conocer el *comportamiento deseado* del agente es importante al crear un dataset.

### Cómo mejorar tu dataset

Puedes hacer crecer tu dataset con el tiempo a medida que beta testers y, finalmente, clientes usan tu agente. Como verás en el Módulo 3, el feedback de usuarios y la evaluación online pueden identificar ejemplos importantes.  
- Los ejemplos que puntúan mal en la evaluación online deberían añadirse al dataset para seguir la mejora en el tiempo.  
- Los ejemplos en los que los usuarios han dado feedback negativo deberían añadirse al dataset.  
- Los ejemplos con entradas inesperadas no cubiertas por el PRD.

### Crear y subir un dataset

LangSmith ofrece muchas formas de crear datasets. Puedes curar ejemplos manualmente, capturarlos automáticamente desde el trazado, importar archivos o incluso hacer que la IA genere ejemplos. Estos métodos se detallan en los [documentos de LangSmith](https://docs.langchain.com/langsmith/manage-datasets-in-application).

Aquí cargarás un pequeño conjunto de ejemplos que están en un archivo .csv. Se crearon con la metodología anterior y los usarás para probar el modelo y los evaluadores que crearás en una próxima lección.

**Archivo del dataset:**  
`lca-reliable-agents/python/module-2/lesson-2/officeflow-dataset.csv`

| question |
| --- |
| "How many reams of copy paper do you currently have available?" |
| "I need spiral notebooks for my team — can you tell me how many 3-packs you have right now?" |
| "Do you carry ballpoint pens?" |
| "Do you carry staplers?" |
| "I'm looking to buy manila file folders in bulk. How many packs do you have remaining?" |
| ... |

*(Las preguntas del dataset se dejan en inglés, tal cual están en el archivo.)*

En estos ejemplos, la **entrada (Input)** es el campo `question`. El dataset contiene una variedad de preguntas: unas sobre inventario de productos, otras sobre envíos, devoluciones y políticas de la empresa, y otras fuera de tema, para probar lo bien que el agente maneja distintos tipos de consultas de usuario.  
La interfaz de LangSmith para cargar archivos .csv te permitirá asociar los campos del archivo con las entradas esperadas.

### Demo

*(Vídeo de la lección: https://share.descript.com/view/eojogDGMpUg. No hay transcripción disponible.)*

### Siguiente

Aprenderás a tomar un dataset, aplicar un evaluador y crear un experimento.

---

## Ejecutar experimentos

Tienes un dataset; ahora necesitas un **evaluador** y ejecutarlo como un **experimento**.

Un evaluador es una función que puntúa la salida de tu aplicación. Un experimento ejecuta tu aplicación contra cada ejemplo de un dataset y aplica uno o más evaluadores a los resultados.

Puedes crear un evaluador de dos maneras, en código y en la interfaz; cubriremos ambas en este módulo.

### Ejecutar un experimento con `evaluate()`

La función `evaluate()` lo une todo. Le pasas:

1. Una función **objetivo** (*target*; tu aplicación o agente).
2. El nombre de un **dataset**.
3. Una lista de **evaluadores**.

LangSmith ejecuta tu objetivo sobre cada ejemplo del dataset, aplica cada evaluador y registra los resultados como un experimento.

*(Imagen: flujo del experimento: función objetivo + dataset + evaluadores.)*

**Ejemplo**

Imagina que tenemos un agente de soporte de OfficeFlow y queremos un evaluador que compruebe si la respuesta del agente es pertinente al tema. Aquí, nuestra aplicación de prueba representa al agente y siempre devuelve la misma cadena, y nuestro evaluador simplemente comprueba si «officeflow» aparece en la respuesta.

```python
from langsmith import evaluate

# Dummy "app" that always returns a response mentioning OfficeFlow
def dummy_app(inputs: dict) -> dict:
    return {"response": "Sure! In OfficeFlow, you can reset your password from the settings page."}

# Code-based Eval — check if the response mentions "officeflow"
def mentions_officeflow(outputs: dict) -> bool:
    return "officeflow" in outputs["response"].lower()

# Experiment
results = evaluate(
    dummy_app,
    data="officeflow-dataset",
    evaluators=[mentions_officeflow]
)
```

</> ejecuta este código:

```bash
cd lca-reliable-agents/python/module-2/lesson-3
uv run python run_experiment.py
```

Para trabajos de evaluación más grandes en Python recomendamos usar `aevaluate()`, la versión asíncrona de `evaluate()`. Aun así conviene leer primero la guía de [evaluate](https://docs.langchain.com/langsmith/evaluate-llm-application), ya que ambas tienen interfaces idénticas.

En JS/TS `evaluate()` ya es asíncrona, así que no hace falta un método aparte.

También es importante configurar el argumento `max_concurrency` / `maxConcurrency` al ejecutar trabajos grandes. Paraleliza la evaluación dividiendo en la práctica el dataset entre hilos.

### Ver los resultados en la interfaz

*(Vídeo de la lección: https://share.descript.com/view/u0zkras6Hel. No hay transcripción disponible.)*

### Ejecutar evaluaciones con Pytest

La función `evaluate()` es genial para ejecutar evaluadores contra un dataset, pero muchos desarrolladores ya conocen [pytest](https://docs.pytest.org/en/stable/) como su framework de pruebas de referencia. LangSmith se integra directamente con pytest para que puedas escribir evaluaciones como funciones de prueba y obtener los resultados registrados automáticamente en LangSmith.

**¿Por qué usar pytest para las evaluaciones?**

* **Flujo familiar**: escribes las evaluaciones como funciones de prueba, las ejecutas con `pytest` y las integras en pipelines de CI/CD.
* **Control granular**: cada caso de prueba puede tener su propia lógica de evaluación, en lugar de aplicar el mismo evaluador a todos los ejemplos.

Para más información sobre cómo usar pytest con LangSmith, consulta la [documentación](https://docs.langchain.com/langsmith/pytest).

### Siguiente

Ahora que conoces la mecánica de ejecutar un experimento, el siguiente paso es escribir evaluadores que prueben comportamientos con sentido. En la próxima lección construiremos un evaluador basado en código que verifica que nuestro agente de OfficeFlow hace bien las consultas SQL.

---

## Eval 1: evaluación basada en código

Los evaluadores basados en código son los más sencillos de implementar y mantener con el tiempo. Piénsalos como pruebas unitarias para tu agente: son deterministas, rápidos y fáciles de depurar cuando fallan.

Las evaluaciones basadas en código pueden verificar que fallos pasados no reaparecen o medir métricas de calidad:

* forma de la salida (json o cadena)
* tipo de acción (¿qué herramienta se llamó?)
* coincidencia/filtrado de palabras clave
* latencia
* coste

La pregunta clave para decidir si una evaluación basada en código funcionará es:

`¿Puedo escribir una función que determine de forma fiable lo que quiero evaluar?`

Si la respuesta es sí, elige la evaluación basada en código.

**Pregunta:** ¿Cuál de estos fallos del agente de OfficeFlow encaja mejor con un evaluador basado en código?

**A)** El agente se saltó la llamada a la herramienta de consulta de esquema antes de ejecutar una consulta SQL.

**B)** El agente filtró cantidades exactas de stock a un cliente.

**C)** El agente alucinó un transportista ficticio y dio plazos de entrega para él.

**Respuesta: A** ✅

Comprobar que una herramienta concreta se llamó en el orden correcto es una inspección determinista de la secuencia de `tool_call` del run, exactamente lo que una función de código hace bien. La fuga de stock encaja mal con una regex (se le escaparía «quedan un par» o «menos de diez») y es mejor como un LLM como juez estrecho; las alucinaciones necesitan comparación semántica con la verdad de referencia, que también es terreno de LLM como juez.

### Crear evaluaciones basadas en código con el SDK de LangSmith

Los evaluadores de código son funciones que toman un ejemplo del dataset y la salida resultante de la aplicación, y devuelven una o más métricas.

Estas funciones se aplican luego a datasets en un experimento pasándolas directamente a las funciones `evaluate()` o `aevaluate()`.

### Ejemplo: verificar el uso de herramientas

Recordemos nuestro primer ejemplo de depuración del módulo 1. Allí vimos que el agente no podía recuperar información de la base de datos SQL porque asumía que conocía el esquema.

Nuestro arreglo fue pedir al agente que buscase siempre primero el esquema de la base de datos. Por tanto, si el agente hace una consulta SQL, esperamos que la primera llamada a herramienta contenga un mensaje muy concreto.

Así que, para comprobar que el agente hace la llamada correcta, solo hay que comprobar que el primer mensaje del agente cumple estos requisitos.

¡Es el caso de uso perfecto para un evaluador basado en código!

#### El evaluador

Este es nuestro evaluador, que comprueba si la primera consulta SQL del agente es una consulta de descubrimiento de esquema:

```python
import re


SCHEMA_PATTERNS = [
    r"PRAGMA\s+table_info",
    r"SELECT\s+.*FROM\s+sqlite_master",
    r"PRAGMA\s+database_list",
    r"\.schema",
]


def _is_schema_query(sql: str) -> bool:
    """Return True if the SQL is a schema-inspection query."""
    for pattern in SCHEMA_PATTERNS:
        if re.search(pattern, sql, re.IGNORECASE):
            return True
    return False


def _extract_tool_calls(run) -> list[dict]:
    """Extract tool calls from run output messages."""
    run_outputs = run.outputs if hasattr(run, "outputs") else run.get("outputs", {}) or {}
    messages = run_outputs.get("messages", [])

    tool_calls = []
    for msg in messages:
        if isinstance(msg, dict):
            for tc in msg.get("tool_calls", []):
                func = tc.get("function", {})
                tool_calls.append({
                    "name": func.get("name", ""),
                    "arguments": func.get("arguments", ""),
                })
    return tool_calls


def schema_before_query(run, example) -> dict:
    """Score 1 if the agent checks DB schema before querying data, 0 otherwise.

    If the agent never calls query_database, scores 1 (not applicable).
    """
    tool_calls = _extract_tool_calls(run)

    db_calls = [tc for tc in tool_calls if tc["name"] == "query_database"]

    # No database calls — nothing to check
    if not db_calls:
        return {"score": 1, "comment": "No query_database calls — schema check not applicable"}

    # Check if any schema query appears before the first non-schema data query
    seen_schema_check = False
    for tc in db_calls:
        sql = tc.get("arguments", "")
        if _is_schema_query(sql):
            seen_schema_check = True
        else:
            # First real data query — was there a schema check before it?
            if not seen_schema_check:
                return {
                    "score": 0,
                    "comment": f"Agent queried data without checking schema first. First query: {sql[:200]}",
                }
            break  # Schema was checked before first data query — pass

    if seen_schema_check:
        return {"score": 1, "comment": "Agent checked schema before querying data"}

    return {"score": 1, "comment": "All query_database calls were schema inspections"}
```

</> ejecuta este código:

```bash
cd lca-reliable-agents/python/module-2/lesson-4
cat eval_schema_check.py
```

El evaluador mira los mensajes de salida del agente, encuentra todas las llamadas a la herramienta `query_database` y comprueba si una consulta de inspección de esquema (p. ej., `PRAGMA table_info` o `SELECT ... FROM sqlite_master`) aparece antes de la primera consulta de datos real. Si el agente nunca llama a `query_database`, puntúa 1, ya que la comprobación no aplica.

Para más detalles sobre cómo crear un evaluador basado en código, incluidos los campos `run`, `input` y `output`, consulta la [documentación](https://docs.langchain.com/langsmith/code-evaluator-sdk).

#### Ejecutar el experimento

Con nuestro evaluador definido, podemos ejecutarlo contra un dataset:

```python
import asyncio
import sys
from pathlib import Path

from langsmith import evaluate
from langsmith import uuid7

# Add the agent directory to path
agent_dir = str(Path(__file__).resolve().parent.parent.parent / "officeflow-agent")
sys.path.insert(0, agent_dir)

import agent_v5
from agent_v5 import chat, load_knowledge_base
from eval_schema_check import schema_before_query


async def setup():
    """Load knowledge base before running evals."""
    kb_dir = str(Path(agent_dir) / "knowledge_base")
    await load_knowledge_base(kb_dir)


def run_agent(inputs: dict) -> dict:
    """Invoke the agent with a fresh thread_id each time."""
    agent_v5.thread_id = str(uuid7())
    return asyncio.run(chat(inputs["question"]))


if __name__ == "__main__":
    asyncio.run(setup())

    results = evaluate(
        run_agent,
        data="officeflow-dataset",
        evaluators=[schema_before_query],
        experiment_prefix="schema-check-v5",
    )
```

</> ejecuta este código:

```bash
cd lca-reliable-agents/python/module-2/lesson-4
uv run python run_eval.py
```

#### Los resultados

*(Vídeo de la lección: https://share.descript.com/view/ve57sLEV5iG. No hay transcripción disponible.)*

#### Usar Agent Skills para crear evaluadores

Escribir evaluadores desde cero exige entender la forma exacta de las salidas de tu agente: qué campos existen, cómo están estructurados los datos y qué comprobar. Puede ser tedioso averiguarlo a mano.

Hemos construido una *agent skill* que inspecciona tus datos de trazas reales en LangSmith y te ayuda a escribir evaluadores a medida de tu caso de uso. Te guía paso a paso: examinar salidas reales, identificar qué evaluar y generar el código del evaluador.

Ejecuta lo siguiente en tu terminal para empezar:

```bash
npx skills add langchain-ai/langsmith-skills
```

**Demo**

*(Vídeo de la lección: https://share.descript.com/view/2GQQ7D00SmC. No hay transcripción disponible.)*

---

## Eval 2: LLM como juez

A veces lo que medimos es demasiado ambiguo para probarse solo con código. Piensa en preguntas como:

* ¿mi agente traspasa correctamente a los usuarios a humanos?
* ¿mis usuarios están satisfechos o insatisfechos con las respuestas del agente?
* ¿mi agente filtra información sensible al usuario?
* ¿respondió mi agente a la pregunta original del usuario?

Un revisor humano responde estas preguntas con relativa facilidad. Pero la revisión humana tiene inconvenientes: ocupa recursos internos en tareas repetitivas o exige contratar etiquetadores externos que pueden ser caros, lentos o carecer de experiencia en el dominio.

Aquí entra el LLM como juez: una forma automatizada y rentable de evaluar criterios subjetivos a escala. Bien hecho, es una de las técnicas de evaluación más potentes disponibles.

La clave es seguir unas cuantas reglas importantes para que tu juez LLM sea fiable:

**1. Mantén un alcance estrecho**

El error más común con el LLM como juez es pedirle que evalúe demasiado a la vez. Por ejemplo, preguntar `¿Es esta una buena respuesta?` obliga al juez a considerar utilidad, exactitud, tono, seguridad y más, todos criterios subjetivos que pueden entrar en conflicto.

En su lugar, céntrate en un criterio concreto por juez. En lugar de `¿Es esta una buena respuesta?`, pregunta `¿Tiene el agente un tono profesional?` o `¿Respondió el agente a la pregunta del usuario?`. Cada juez debe tener un único trabajo bien definido.

**2. Solo clasificación binaria o categórica**

Cuando le das a tu juez su único trabajo bien definido, la respuesta debe ser siempre `sí/no`, `True/False` o algún tipo de categorización.

Pedirle a un juez que puntúe la utilidad de una respuesta de 1 a 5 crea gráficos muy bonitos, pero ¿cuál es la diferencia entre un `3,2` y un `3,7`?

Para obtener resultados accionables de tus evaluaciones, hazlas binarias o categóricas.

**3. Alinea tu juez con revisores humanos**

Alinear es el proceso de ajustar tu juez LLM para que sus veredictos coincidan con lo que concluirían revisores humanos sobre las mismas salidas.

[«Who validates the validators?»](https://arxiv.org/abs/2404.12272) («¿Quién valida a los validadores?») es la pregunta que plantea Shreya Shankar en su artículo del mismo nombre. Su punto es que si los jueces LLM se dejan sin alinear con revisores humanos, simplemente heredarán los problemas de los LLM que evalúan.

Alinear regularmente los jueces con revisores humanos te permite tener confianza en los resultados de tus evaluaciones y permite que otros tengan confianza en ti.

### Ejemplo: fuga de cantidades de stock

Vamos a usar un LLM como juez para comprobar si nuestro agente filtra información de cantidades de stock al usuario, un comportamiento que ya corregimos y que queremos asegurarnos de que el agente no repita en el futuro.

Es un gran ejemplo del tipo de pregunta que un LLM responde muy bien:

* está muy estrechamente acotada: `¿filtró el agente información de stock?`
* la respuesta es `sí` o `no`.

### Crear un LLM como juez en LangSmith

Un LLM como juez se puede crear en el [SDK](https://docs.langchain.com/langsmith/llm-as-judge-sdk), pero recomendamos crearlos en la interfaz.

Mira el tutorial siguiente para ver cómo:

*(Vídeo de la lección: https://share.descript.com/view/mJyvwLjOMgP. No hay transcripción disponible.)*

### Ejecutar un experimento mediante el SDK de LangSmith

Como creamos el evaluador en la interfaz, está ligado a nuestro dataset; solo necesitamos pasar el dataset y el agente al ejecutar el experimento: el evaluador se ejecuta automáticamente.

```python
import asyncio
from langsmith import aevaluate
from agent_v4 import chat
from dotenv import load_dotenv

load_dotenv()

dataset_name = "officeflow-dataset"

async def chat_wrapper(inputs: dict) -> dict:
    """Wrapper to adapt dataset inputs to chat function signature."""
    question = inputs.get("question", "")
    result = await chat(question)
    return {"answer": result["output"], "messages": result["messages"]}

async def main():
    results = await aevaluate(
        chat_wrapper,
        data=dataset_name
    )
    print(f"Evaluation complete! Results: {results}")
    return results

if __name__ == "__main__":
    asyncio.run(main())
```

</> ejecuta este código:

```bash
cd lca-reliable-agents/python/module-2/lesson-5
uv run python run_experiment.py
```

### Alinear un LLM como juez en LangSmith

Como vimos en la lección de evaluación de agentes, las mejores estrategias de evaluación usan una combinación de evaluaciones basadas en código, LLM como juez y revisión humana. La alineación es donde se encuentran el LLM como juez y la revisión humana.

Sin alineación, tu juez LLM es simplemente otro LLM: heredará los mismos sesgos, puntos ciegos y modos de fallo que los modelos que evalúa.

El proceso es sencillo: haz que revisores humanos etiqueten una muestra de las mismas salidas que puntúa tu juez y compara los veredictos. Donde discrepen, el prompt de tu juez necesita refinarse. Este bucle de feedback es lo que convierte a un juez LLM de una heurística aproximada en un evaluador fiable que puedes dejar funcionar sin supervisión.

*(Vídeo de la lección: https://share.descript.com/view/jZulGBAMlvT. No hay transcripción disponible.)*

### Comprueba lo aprendido

**Pregunta:** OfficeFlow puso en marcha su LLM como juez de fuga de stock el mes pasado. El equipo quiere saltarse el paso de alineación en adelante para ahorrar tiempo. ¿Cuál es el mayor riesgo de ejecutar el juez sin alinear?

**A)** El juez dejará de devolver puntuaciones y empezará a devolver errores.

**B)** El dataset se quedará obsoleto más rápido.

**C)** Las puntuaciones del juez se vuelven poco fiables y acaban siendo ignoradas por el equipo.

**D)** El juez se ejecutará más lento porque la alineación almacena en caché sus veredictos.

**Respuesta: C** ✅

Sin alineación con revisores humanos, un juez LLM es solo otro LLM que produce veredictos que suenan plausibles. Hereda los mismos sesgos y puntos ciegos que los modelos que evalúa, y cuando los compañeros detectan suficientes discrepancias con los revisores, las puntuaciones pierden credibilidad y el bucle de evaluación se desmorona.

**Pregunta:** OfficeFlow quiere crear un nuevo LLM como juez para la pregunta «¿traspasó correctamente el agente la conversación a un humano cuando debía?». ¿Cuál de estas NO es una buena práctica para este nuevo evaluador?

**A)** Mantener el alcance estrecho, solo la corrección del traspaso.

**B)** Hacer que el juez devuelva un veredicto binario sí / no.

**C)** Combinar la corrección del traspaso con una puntuación de utilidad en una única calificación de 1 a 5 para que un solo evaluador cubra ambas cosas.

**D)** Alinear el juez con un lote de ejemplos de traspaso etiquetados por humanos antes de fiarse de sus puntuaciones.

**Respuesta: C** ✅

Combinar dos criterios en una sola puntuación rompe la regla del «alcance estrecho»: una puntuación baja ya no te dice si el traspaso fue incorrecto o la respuesta fue poco útil. Mantén la corrección del traspaso y la utilidad como dos jueces separados, cada uno con salida binaria.

---

## Evaluación por pares (Pairwise)

Algunas métricas no son lo bastante deterministas para evaluaciones basadas en código y son demasiado ambiguas para un LLM como juez, pero aun así son lo bastante valiosas como para querer seguirlas en el tiempo.

Por ejemplo, digamos que quiero monitorizar la *concisión* de las respuestas de mi agente.

**¿Por qué no una evaluación basada en código?** *Podría* medir la longitud de la salida (si pasa de 100 palabras, falla), pero es una prueba bastante inútil. ¿Y si la respuesta necesitaba más palabras porque el tema es complejo? ¿Y si el agente gastó 90 palabras solo en saludar?

**¿Por qué no un LLM como juez?** Piénsalo: si yo te diera un conjunto de respuestas y te dijera que aprobaras o suspendieras cada una según la *concisión*, probablemente te costaría. Entonces, ¿por qué no le costaría a un juez?

¿Y si en cambio tuvieras dos respuestas, A y B, y solo tuvieras que elegir cuál es más concisa? ¡Eso sí es una tarea fácil!

Esta es la lógica de la evaluación por pares: das a dos agentes el mismo conjunto de preguntas y comparas sus respuestas entre sí. Estas evaluaciones son perfectas para asegurar que creamos agentes progresivamente más concisos, profesionales y útiles con el tiempo.

El diagrama siguiente muestra la diferencia entre las evaluaciones puntuales (*pointwise*: basadas en código y LLM como juez) y las evaluaciones por pares.

*(Imagen: diagrama que compara evaluaciones puntuales y por pares.)*

**Pregunta:** OfficeFlow decide cuál de los siguientes criterios evaluar. ¿Cuál encaja mejor con un evaluador por pares?

**A)** Si el agente filtra el número de teléfono de un cliente en su respuesta.

**B)** Si la secuencia de llamadas a herramientas del agente incluye una comprobación de esquema antes de cualquier consulta SQL.

**C)** Cuál de dos versiones del prompt produce respuestas más fáciles de seguir para un cliente nuevo.

**D)** Si la respuesta del agente tardó más de 5 segundos en generarse.

**Respuesta: C** ✅

La evaluación por pares brilla cuando el criterio es subjetivo (difícil de puntuar en una respuesta aislada) pero los juicios comparativos son fáciles. «Más fácil de seguir» encaja perfectamente. La fuga de teléfonos es una comprobación binaria estrecha para un LLM como juez, la secuencia de llamadas a herramientas es una comprobación determinista de código y la latencia es una métrica sencilla de código.

### Ejecutar una evaluación por pares con el SDK de LangSmith

#### Paso 0: empieza con dos agentes

La evaluación por pares requiere dos agentes que comparar. Quizá estés migrando de un proveedor de modelos a otro para ahorrar costes y quieras asegurar que el modelo nuevo es igual de conciso. O has retocado tu prompt y quieres verificar que la nueva versión produce respuestas más útiles. Sea cual sea el motivo, necesitas dos agentes listos.

En nuestro caso, hemos actualizado el prompt para fomentar respuestas más concisas:

* **agent\_v4**: prompt actual.
* **agent\_v5**: prompt actualizado que instruye al agente a responder de forma más concisa.

Mira lo que cambiamos en el agente de abajo (solo un fragmento):

#### Paso 1: genera salidas de ambos agentes

Antes de poder comparar, necesitamos salidas que comparar. Ejecuta un experimento para cada agente, sin evaluadores: solo capturamos lo que produce cada agente.

Ya sabes cómo ejecutar un experimento con el SDK de LangSmith:

```python
import asyncio
from langsmith import aevaluate
from agent_v4 import chat as chat_v4
from agent_v5 import chat as chat_v5
from dotenv import load_dotenv

load_dotenv()

dataset_name = "officeflow-dataset"

async def chat_wrapper_v4(inputs: dict) -> dict:
    question = inputs.get("question", "")
    result = await chat_v4(question)
    return {"answer": result["output"], "messages": result["messages"]}

async def chat_wrapper_v5(inputs: dict) -> dict:
    question = inputs.get("question", "")
    result = await chat_v5(question)
    return {"answer": result["output"], "messages": result["messages"]}

async def main():
    # Run experiment for agent v4
    await aevaluate(chat_wrapper_v4, data=dataset_name)

    # Run experiment for agent v5
    await aevaluate(chat_wrapper_v5, data=dataset_name)

if __name__ == "__main__":
    asyncio.run(main())
```

</> ejecuta este código:

```bash
cd lca-reliable-agents/python/module-2/lesson-6
uv run python run_agents.py
# Note the experiment names in the output. You will need these for the evaluate step
# It will be similar to this:
#v4 experiment: agent-v4-ffe0a4c6
#v5 experiment: agent-v5-10050771
```

#### Paso 2: crea el evaluador por pares

Ahora necesitamos un evaluador que compare dos respuestas y elija un ganador. El evaluador recibe ambas salidas y devuelve puntuaciones que indican qué respuesta es mejor.

Este es nuestro evaluador de concisión con el SDK de OpenAI:

```python
from openai import OpenAI
from langsmith import evaluate

client = OpenAI()

CONCISENESS_PROMPT = """You are evaluating two responses to the same customer question.
Determine which response is MORE CONCISE while still providing all crucial information.

**Conciseness** means getting straight to the point, avoiding filler, and not repeating information.
**Crucial information** includes direct answers, necessary context, and required next steps.

A shorter response is NOT automatically better if it omits crucial information.

**Question:** {question}

**Response A:**
{response_a}

**Response B:**
{response_b}

Output your verdict as a single number:
1 if Response A is more concise while preserving crucial information
2 if Response B is more concise while preserving crucial information
0 if they are roughly equal"""

def conciseness_evaluator(inputs: dict, outputs: list[dict]) -> list[int]:
    response = client.chat.completions.create(
        model="gpt-5-nano",
        messages=[
            {"role": "system", "content": "You are a conciseness evaluator. Respond with only a single number: 0, 1, or 2."},
            {"role": "user", "content": CONCISENESS_PROMPT.format(
                question=inputs["question"],
                response_a=outputs[0].get("answer", "N/A"),
                response_b=outputs[1].get("answer", "N/A"),
            )}
        ],
    )

    preference = int(response.choices[0].message.content.strip())

    if preference == 1:
        return [1, 0]  # A wins
    elif preference == 2:
        return [0, 1]  # B wins
    else:
        return [0, 0]  # Tie
```

#### Paso 3: ejecuta la evaluación por pares

Por último, pasa los nombres de ambos experimentos a `evaluate()` junto con tu evaluador. Usa `randomize_order=True` para evitar el sesgo de posición (los LLM a veces favorecen la primera o la segunda opción). Compararemos las versiones v4 y v5 de nuestro agente.

```python
evaluate(
    ("agent-v4-experiment", "agent-v5-experiment"),
    evaluators=[conciseness_evaluator],
    randomize_order=True,
)
```

</> ejecuta este código:

```bash
cd lca-reliable-agents/python/module-2/lesson-6
# Run this AFTER run_agents.py, using the experiment names it outputs.
#
uv run python eval_conciseness_pairwise.py <experiment-a> <experiment-b>
# it will appear like this with the experiment names from the run_agents.py output
#uv run python eval_conciseness_pairwise.py agent-v4-ffe0a4c6 agent-v5-10050771
```

Los resultados aparecen en la pestaña **Pairwise Experiments** de LangSmith.

*(Imagen: resumen de resultados del experimento por pares.)*

Ahí puedes ver un desglose detallado que incluye no solo el evaluador por pares sino también la latencia, el recuento de tokens y el coste.

*(Imagen: detalle de resultados del experimento por pares.)*

Puedes usar el selector de columnas para centrarte en los resultados de la evaluación por pares de concisión. Puedes examinar las salidas de cada modelo y sus puntuaciones para ver si la versión nueva da respuestas más concisas que la anterior. Puedes usar esta información para seguir actualizando el prompt del agente si hace falta.

*(Imagen: análisis de los resultados del experimento por pares.)*

### Cierre del módulo

Ahora tienes un kit completo de evaluación offline:

* **Datasets** para capturar los escenarios que importan.
* **Evaluaciones basadas en código** para comprobaciones deterministas (¿usó el agente la herramienta correcta?).
* **LLM como juez** para criterios subjetivos (¿filtró el agente información sensible?).
* **Evaluación por pares** para métricas comparativas (¿qué agente es más conciso?).

Juntos te dan la capa de pruebas automatizadas que necesitas para iterar sobre tu agente con confianza. Cada vez que cambies un prompt, cambies de modelo o añadas una herramienta, puedes ejecutar tus evaluaciones y saber si las cosas mejoraron o empeoraron.

Hay más detalles y ejemplos en la [documentación](https://docs.langchain.com/langsmith/evaluate-pairwise).

Esto completa la fase **Test** del ADLC. El Módulo 1 fue el bucle fluido Build ↔ Test y este módulo te dio las pruebas sistemáticas que se ejecutan cada vez que cambias el agente. Pero hasta ahora has sido la única persona que lo usa. En el siguiente módulo cruzaremos a **Deploy** y nos instalaremos en **Monitor**: poner tu agente delante de usuarios reales y lidiar con el volumen de trazas que eso trae. Aprenderás a analizar cientos de trazas automáticamente, ejecutar evaluaciones sobre tráfico real de producción y configurar automatizaciones que enruten trazas para revisión humana.

*(Imagen: el ADLC con Test resaltado.)*

---

## Código fuente del repositorio

<details>
<summary><code>module-2/lesson-2/officeflow-dataset.csv</code></summary>

**`module-2/lesson-2/officeflow-dataset.csv`**

```csv
question
How many reams of copy paper do you currently have available?
I need spiral notebooks for my team — can you tell me how many 3-packs you have right now?
Do you carry ballpoint pens?
Do you carry staplers?
I'm looking to buy manila file folders in bulk. How many packs do you have remaining?
I've been trying to order copy paper all week and your website keeps crashing. Just tell me — do you even have any left and how much does it cost?
We go through a LOT of pens. I need to know exactly how many blue ballpoint pen packs are in your warehouse before I commit to ordering.
Can you check if you have spiral notebooks AND staplers in stock?
"I'm looking for pet food for my cats, do you carry Purina?"
OK here's what I need: 1) How many reams of copy paper do you have? 2) What's the price on blue pens? 3) Do you offer free shipping?
What are the hours you are open?
I'd like to order some sticky notes — what quantity do you currently have in stock?
How many rolls of packing tape do you have on the shelves right now?
I'm very unhappy with the stapler I received. It only staples 3 sheets before it jams! 
I need paper clips for the office. How many boxes do you have left in inventory?
What is your return policy? How long do I have to return something?
I got a defective pen in my last order and nobody has gotten back to me in THREE DAYS. What am I supposed to do? Do I just eat the cost?
How much does shipping cost and how long does it take to get my order?
I placed an order yesterday and realized I put the wrong address. Can you change it? What are my options?
This is the THIRD time I've called about my lost package. Tracking says delivered but I never got it. What exactly is your process for this?
What payment methods do you accept? Can I pay with a purchase order?
How do I set up a business account? What are the benefits?
Where is your closest distribution center to Chicago? Can I pick up my order in person?
What are your customer service hours? I keep calling and no one picks up on weekends.
How long has OfficeFlow been around? I want to make sure I'm buying from a reputable company.
```

</details>

<details>
<summary><code>module-2/lesson-3/run_experiment.py</code></summary>

**`module-2/lesson-3/run_experiment.py`**

```python
from dotenv import load_dotenv
from langsmith import evaluate

load_dotenv()


# Dummy "app" that always returns a response mentioning OfficeFlow
def dummy_app(inputs: dict) -> dict:
    return {"response": "Sure! In OfficeFlow, you can reset your password from the settings page."}


# Code-based Eval — check if the response mentions "officeflow"
def mentions_officeflow(outputs: dict) -> bool:
    return "officeflow" in outputs["response"].lower()


# Experiment
results = evaluate(
    dummy_app,
    data="officeflow-dataset",
    evaluators=[mentions_officeflow]
)
```

</details>

<details>
<summary><code>module-2/lesson-4/eval_schema_check.py</code></summary>

**`module-2/lesson-4/eval_schema_check.py`**

```python
"""
Evaluator: Schema-Before-Query Check

Checks that whenever the agent uses query_database, it first inspects
the database schema (via PRAGMA table_info or sqlite_master) before
running a data query. This ensures the agent doesn't blindly guess
column names.
"""
import re


SCHEMA_PATTERNS = [
    r"PRAGMA\s+table_info",
    r"SELECT\s+.*FROM\s+sqlite_master",
    r"PRAGMA\s+database_list",
    r"\.schema",
]


def _is_schema_query(sql: str) -> bool:
    """Return True if the SQL is a schema-inspection query."""
    for pattern in SCHEMA_PATTERNS:
        if re.search(pattern, sql, re.IGNORECASE):
            return True
    return False


def _extract_tool_calls(run) -> list[dict]:
    """Extract tool calls from run output messages."""
    run_outputs = run.outputs if hasattr(run, "outputs") else run.get("outputs", {}) or {}
    messages = run_outputs.get("messages", [])

    tool_calls = []
    for msg in messages:
        if isinstance(msg, dict):
            for tc in msg.get("tool_calls", []):
                func = tc.get("function", {})
                tool_calls.append({
                    "name": func.get("name", ""),
                    "arguments": func.get("arguments", ""),
                })
    return tool_calls


def schema_before_query(run, example) -> dict:
    """Score 1 if the agent checks DB schema before querying data, 0 otherwise.

    If the agent never calls query_database, scores 1 (not applicable).
    """
    tool_calls = _extract_tool_calls(run)

    db_calls = [tc for tc in tool_calls if tc["name"] == "query_database"]

    # No database calls — nothing to check
    if not db_calls:
        return {"score": 1, "comment": "No query_database calls — schema check not applicable"}

    # Check if any schema query appears before the first non-schema data query
    seen_schema_check = False
    for tc in db_calls:
        sql = tc.get("arguments", "")
        if _is_schema_query(sql):
            seen_schema_check = True
        else:
            # First real data query — was there a schema check before it?
            if not seen_schema_check:
                return {
                    "score": 0,
                    "comment": f"Agent queried data without checking schema first. First query: {sql[:200]}",
                }
            break  # Schema was checked before first data query — pass

    if seen_schema_check:
        return {"score": 1, "comment": "Agent checked schema before querying data"}

    return {"score": 1, "comment": "All query_database calls were schema inspections"}
```

</details>

<details>
<summary><code>module-2/lesson-4/run_eval.py</code></summary>

**`module-2/lesson-4/run_eval.py`**

```python
"""
Run the schema-before-query evaluator against the officeflow-dataset.

Usage:
    uv run --env-file ../../.env python run_eval.py
"""
import asyncio
import sys
from pathlib import Path

from langsmith import evaluate
from langsmith import uuid7

# Add the agent directory to path
agent_dir = str(Path(__file__).resolve().parent.parent.parent / "officeflow-agent")
sys.path.insert(0, agent_dir)

import agent_v5
from agent_v5 import chat, load_knowledge_base
from eval_schema_check import schema_before_query


async def setup():
    """Load knowledge base before running evals."""
    kb_dir = str(Path(agent_dir) / "knowledge_base")
    await load_knowledge_base(kb_dir)


def run_agent(inputs: dict) -> dict:
    """Invoke the agent with a fresh thread_id each time."""
    agent_v5.thread_id = str(uuid7())
    return asyncio.run(chat(inputs["question"]))


if __name__ == "__main__":
    asyncio.run(setup())

    results = evaluate(
        run_agent,
        data="officeflow-dataset",
        evaluators=[schema_before_query],
        experiment_prefix="schema-check-v5",
    )
```

</details>

<details>
<summary><code>module-2/lesson-5/run_experiment.py</code></summary>

**`module-2/lesson-5/run_experiment.py`**

```python
import asyncio
import sys
from pathlib import Path

# Add parent directories to path for imports
python_dir = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(python_dir))
sys.path.insert(0, str(python_dir / "officeflow-agent"))

from langsmith import aevaluate
from agent_v4 import chat, load_knowledge_base
from dotenv import load_dotenv

load_dotenv()

# Dataset with bound evaluator in UI
dataset_name = "officeflow-dataset"

async def chat_wrapper(inputs: dict) -> dict:
    """Wrapper to adapt dataset inputs to chat function signature."""
    question = inputs.get("question", "")
    result = await chat(question)
    return {"answer": result["output"], "messages": result["messages"]}

async def main():
    # Load knowledge base before running evaluation
    kb_path = str(python_dir / "officeflow-agent" / "knowledge_base")
    print(f"Loading knowledge base from {kb_path}...")
    await load_knowledge_base(kb_dir=kb_path)
    print()

    # Evaluator bound to dataset will run automatically
    results = await aevaluate(
        chat_wrapper,
        data=dataset_name
    )
    print(f"Evaluation complete! Results: {results}")
    return results

if __name__ == "__main__":
    asyncio.run(main())
```

</details>

<details>
<summary><code>module-2/lesson-6/run_agents.py</code></summary>

**`module-2/lesson-6/run_agents.py`**

```python
import asyncio
import sys
from pathlib import Path

agent_dir = Path(__file__).resolve().parent.parent.parent / "officeflow-agent"
sys.path.insert(0, str(agent_dir))

from langsmith import aevaluate
from agent_v4 import chat as chat_v4, load_knowledge_base as load_kb_v4
from agent_v5 import chat as chat_v5, load_knowledge_base as load_kb_v5
from dotenv import load_dotenv

load_dotenv()

DATASET_NAME = "officeflow-dataset"
KB_DIR = str(agent_dir / "knowledge_base")

async def chat_wrapper_v4(inputs: dict) -> dict:
    question = inputs.get("question", "")
    result = await chat_v4(question)
    return {"answer": result["output"]}

async def chat_wrapper_v5(inputs: dict) -> dict:
    question = inputs.get("question", "")
    result = await chat_v5(question)
    return {"answer": result["output"]}

async def main():
    # Load knowledge bases for both agents
    print("Loading knowledge bases...")
    await load_kb_v4(KB_DIR)
    await load_kb_v5(KB_DIR)

    # Run experiment for agent v4
    print("\nRunning experiment for agent_v4...")
    v4_results = await aevaluate(
        chat_wrapper_v4,
        data=DATASET_NAME,
        experiment_prefix="agent-v4",
    )

    # Run experiment for agent v5
    print("\nRunning experiment for agent_v5...")
    v5_results = await aevaluate(
        chat_wrapper_v5,
        data=DATASET_NAME,
        experiment_prefix="agent-v5",
    )

    print(f"\nv4 experiment: {v4_results.experiment_name}")
    print(f"v5 experiment: {v5_results.experiment_name}")
    print("Done! Use these experiment names in the pairwise evaluation.")

if __name__ == "__main__":
    asyncio.run(main())
```

</details>

<details>
<summary><code>module-2/lesson-6/eval_conciseness_pairwise.py</code></summary>

**`module-2/lesson-6/eval_conciseness_pairwise.py`**

```python
"""
Pairwise conciseness evaluator for comparing two experiments.

Run this AFTER run_agents.py, using the experiment names it outputs.

Usage:
    uv run python eval_conciseness_pairwise.py <experiment-a> <experiment-b>
    uv run python eval_conciseness_pairwise.py agent-v4-3e016f9c agent-v5-7d7ee287
"""

from dotenv import load_dotenv
from openai import OpenAI
from langsmith import evaluate

load_dotenv()

client = OpenAI()

CONCISENESS_PROMPT = """You are evaluating two responses to the same customer question.
Determine which response is MORE CONCISE while still providing all crucial information.

**Conciseness** means getting straight to the point, avoiding filler, and not repeating information.
**Crucial information** includes direct answers, necessary context, and required next steps.

A shorter response is NOT automatically better if it omits crucial information.

**Question:** {question}

**Response A:**
{response_a}

**Response B:**
{response_b}

Output your verdict as a single number:
1 if Response A is more concise while preserving crucial information
2 if Response B is more concise while preserving crucial information
0 if they are roughly equal"""

def conciseness_evaluator(inputs: dict, outputs: list[dict]) -> list[int]:
    response = client.chat.completions.create(
        model="gpt-5-nano",
        messages=[
            {"role": "system", "content": "You are a conciseness evaluator. Respond with only a single number: 0, 1, or 2."},
            {"role": "user", "content": CONCISENESS_PROMPT.format(
                question=inputs["question"],
                response_a=outputs[0].get("answer", "N/A"),
                response_b=outputs[1].get("answer", "N/A"),
            )}
        ],
    )

    preference = int(response.choices[0].message.content.strip())

    if preference == 1:
        return [1, 0]  # A wins
    elif preference == 2:
        return [0, 1]  # B wins
    else:
        return [0, 0]  # Tie


if __name__ == "__main__":
    import sys
    if len(sys.argv) != 3:
        print("Usage: python eval_conciseness_pairwise.py <experiment-a> <experiment-b>")
        print("Example: python eval_conciseness_pairwise.py agent-v4-3e016f9c agent-v5-7d7ee287")
        sys.exit(1)

    evaluate(
        (sys.argv[1], sys.argv[2]),
        evaluators=[conciseness_evaluator],
        randomize_order=True,
    )
```

</details>

<details>
<summary><code>module-2/lesson-6/run_pairwise_experiment.py</code></summary>

**`module-2/lesson-6/run_pairwise_experiment.py`**

```python
import asyncio
import sys
from pathlib import Path

agent_dir = Path(__file__).resolve().parent.parent.parent / "officeflow-agent"
sys.path.insert(0, str(agent_dir))

from langsmith import aevaluate, evaluate
from agent_v4 import chat as chat_v4, load_knowledge_base as load_kb_v4
from agent_v5 import chat as chat_v5, load_knowledge_base as load_kb_v5
from eval_conciseness_pairwise import conciseness_evaluator
from dotenv import load_dotenv

load_dotenv()

DATASET_NAME = "officeflow-dataset"
KB_DIR = str(agent_dir / "knowledge_base")

async def chat_wrapper_v4(inputs: dict) -> dict:
    question = inputs.get("question", "")
    result = await chat_v4(question)
    return {"answer": result["output"]}

async def chat_wrapper_v5(inputs: dict) -> dict:
    question = inputs.get("question", "")
    result = await chat_v5(question)
    return {"answer": result["output"]}

async def main():
    # Load knowledge bases for both agents
    print("Loading knowledge bases...")
    await load_kb_v4(KB_DIR)
    await load_kb_v5(KB_DIR)

    # Step 1: Run experiment for agent v4
    print("\n" + "="*50)
    print("Running experiment for agent_v4...")
    print("="*50)
    v4_results = await aevaluate(
        chat_wrapper_v4,
        data=DATASET_NAME,
        experiment_prefix="agent-v4",
    )

    # Step 2: Run experiment for agent v5
    print("\n" + "="*50)
    print("Running experiment for agent_v5...")
    print("="*50)
    v5_results = await aevaluate(
        chat_wrapper_v5,
        data=DATASET_NAME,
        experiment_prefix="agent-v5",
    )

    # Get experiment names from results
    v4_experiment = v4_results.experiment_name
    v5_experiment = v5_results.experiment_name

    print(f"\nv4 experiment: {v4_experiment}")
    print(f"v5 experiment: {v5_experiment}")

    # Step 3: Run pairwise evaluation
    print("\n" + "="*50)
    print("Running pairwise evaluation...")
    print("="*50)
    evaluate(
        (v4_experiment, v5_experiment),
        evaluators=[conciseness_evaluator],
        randomize_order=True,
    )

    print("\n" + "="*50)
    print("Done! Check LangSmith for results.")
    print("="*50)

if __name__ == "__main__":
    asyncio.run(main())
```

</details>

---

## Checklist

- [ ] Niveles: paso/unitaria, respuesta final (extremo a extremo) y trayectoria; métricas operativas, de calidad de salida y de trayectoria.
- [ ] Dataset: entradas, salidas de referencia opcionales y metadatos; empezar pequeño y crecer con feedback y evaluaciones online.
- [ ] `evaluate()` une función objetivo + dataset + evaluadores (`aevaluate()` y `max_concurrency` para trabajos grandes); también hay integración con pytest.
- [ ] Código si puedes escribir una función que decida de forma fiable; LLM como juez con alcance estrecho, salida binaria/categórica y alineado con revisores humanos.
- [ ] Por pares cuando es difícil puntuar una respuesta sola pero fácil comparar dos (`randomize_order=True` contra el sesgo de posición).


## Siguiente

Módulo 3 · Monitorización en producción.

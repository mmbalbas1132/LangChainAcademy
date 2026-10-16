# Bienvenida y preparación · LangGraph Essentials (Python)

> **Curso:** Quickstart: LangGraph Essentials - Python (LangChain Academy)
> **Fuentes:** vídeos del curso, transcripciones oficiales (`Course-Transcripts.txt`), texto "Getting Set Up" y repositorio `langchain-ai/lca-langgraph-essentials` (carpeta `python/`). Página: https://academy.langchain.com/courses/take/langgraph-essentials-python
> **Nota de fidelidad:** el código es el de los notebooks del repositorio, **sin modificar** (se omite solo la celda auxiliar `doublecheck_env`, que únicamente imprime las claves enmascaradas). Los resúmenes salen de los vídeos y notebooks; las transcripciones están traducidas. Nada está inventado.

## Qué es este curso

Curso gratuito de 13 lecciones (~1 hora de vídeo) sobre los conceptos clave de LangGraph: **State, Nodes, Edges, Memory e Interrupts**. Consta de cinco laboratorios básicos y un tutorial acumulativo que construye un flujo de soporte por correo electrónico de estilo producción. Es la versión «Essentials»: para más profundidad, la academia ofrece el curso completo *Introduction to LangGraph* (curso 4 de tu carpeta).

| Elemento | Contenido |
|---|---|
| Bienvenida | Introducción (4 min), Getting Set Up (texto), Getting Set Up: Video (1 min), Foro y Slack, Course Slides (PDF), Course Transcripts |
| Módulo 1 | Introducción + Lecciones 1–6 (Nodes, Edges, Conditional Edges, Memory, Interrupt/HITL, Application) + feedback |

> No hay transcripción del vídeo «Getting Set Up: Video» (1 min) en el archivo oficial; los pasos de preparación salen del texto oficial y del `README.md` del repositorio.

## Preparación (texto oficial "Getting Set Up")

**Requisitos:** Python 3.11–3.13, gestor `uv` (o `pip`) y una clave de OpenAI.

```bash
git clone https://github.com/langchain-ai/lca-langgraph-essentials.git
cd ./lca-langgraph-essentials/python
cp example.env .env
```

Rellena `.env` (OpenAI obligatoria, LangSmith opcional):

```env
# API Keys for LangChain providers
OPENAI_API_KEY=your_openai_api_key_here
ANTHROPIC_API_KEY=your_anthropic_api_key_here

# Optional: LangSmith tracing
LANGSMITH_TRACING_V2=true
LANGSMITH_ENDPOINT=https://api.smith.langchain.com
LANGSMITH_API_KEY=your_langsmith_api_key_here
LANGSMITH_PROJECT=langgraph-py-essentials
```

Entorno y notebooks:

```bash
uv sync
uv run jupyter lab
# o: source .venv/bin/activate   (Windows: .venv\Scripts\activate)  &&  jupyter lab
```

LangSmith Studio (opcional):

```bash
cp .env ./studio/.
cd studio
uv run langgraph dev
```

Notebooks del repo: `L1_nodes.ipynb`, `L2_edges.ipynb`, `L3-L4_cedges_memory.ipynb`, `L5_interrupt.ipynb`, `L6_EmailAgent.ipynb`.

## Adaptación a tu configuración (DeepSeek)

El curso usa `ChatOpenAI(model="gpt-5-mini")` solo en la lección 6. Para usar tu modelo habitual (según tu configuración con `DEEPSEEK_API_KEY` en `.env`) puedes sustituir esa línea por:

```python
from langchain.chat_models import init_chat_model
llm = init_chat_model("deepseek:deepseek-chat", timeout=60, max_retries=2)
```

> Es una sustitución mía, **no** del curso; `with_structured_output(EmailClassification)` debería seguir funcionando con ese modelo, pero no lo he ejecutado: pruébalo y dime si da problemas.

## Vídeo de introducción: ¿por qué LangGraph?

<details>
<summary>📝 Transcripción del vídeo (traducida al español) — pulsa para desplegar</summary>

> Traducción de la transcripción oficial del curso (`Course-Transcripts.txt`). Se han quitado las marcas de tiempo y corregido errores evidentes de reconocimiento automático (p. ej. «SQL Light» = SQLite).

**Narrador:** Te damos la bienvenida a LangGraph Essentials. Gracias por unirte al curso. LangGraph es un framework que proporciona un *runtime* duradero para agentes y aplicaciones de IA. En este curso aprenderás los bloques de construcción de LangGraph y después construirás un agente. Pero primero, ¿por qué usar LangGraph? En una entrada reciente del blog explicamos por qué y cómo construimos LangGraph.

Habíamos observado que era fácil empezar a construir aplicaciones de IA, pero que eran difíciles de personalizar y escalar. Nuestro objetivo principal era hacer de LangGraph el framework que usarías para ejecutar tus agentes en producción. Empezamos identificando los retos únicos de escribir aplicaciones que usan LLM. Identificamos tres: latencia, fiabilidad y la naturaleza no determinista de las respuestas de los LLM. Así los aborda LangGraph.

Primero, la latencia. Los LLM tienen latencias muy largas, a veces de segundos frente a milisegundos; los modelos de razonamiento actuales pueden tardar aún más. LangGraph no puede hacer los modelos más rápidos, pero podemos mejorar las cosas de dos maneras. LangGraph admite la ejecución paralela de tareas: si tienes N tareas y las ejecutas en paralelo, puedes reducir la latencia en un factor de N. La segunda es el *streaming*: en aplicaciones interactivas, la métrica que más importa suele ser el tiempo hasta el primer token devuelto, así que LangGraph admite streaming para entregar tokens al usuario en cuanto estén disponibles.

Un segundo problema es la fiabilidad. Los agentes de larga duración pueden fallar. El fallo de un proceso que ha corrido unos milisegundos no es un gran problema, pero cuando falla un agente que lleva minutos o más ejecutándose, volver a ejecutarlo es caro y lento. Para abordar posibles fallos, LangGraph incluye *checkpointing*: guarda el estado de la aplicación en cada paso, y una aplicación reiniciada puede reanudar exactamente donde lo dejó. Como verás en el curso, el checkpointing y el mantenimiento del estado son temas muy presentes en LangGraph.

El tercer problema es que los LLM dan respuestas variables. Producen resultados distintos cada vez que se les llama; además, distintos modelos producen resultados distintos y los modelos se reemplazan con el tiempo. Para algunas aplicaciones esto exigirá aprobaciones humanas y, en todos los casos, evaluación y pruebas rigurosas. LangGraph implementa una interfaz *human in the loop* que suspende el agente a la espera de una entrada humana, y admite trazado y evaluación con LangSmith.

Estas funcionalidades —operación en paralelo, streaming, checkpointing, human in the loop y soporte de trazado y evaluación— son las razones para aprender LangGraph. Hablemos del ecosistema LangChain y de dónde encaja LangGraph. LangGraph tiene varios componentes: un *runtime* subyacente sobre el que hay dos SDK de usuario. El que veremos es **StateGraph**, la conocida interfaz de grafo, que a menudo se llama simplemente LangGraph. El soporte para LLM, herramientas y muchos otros componentes lo aporta la biblioteca LangChain. Tu aplicación se ejecuta encima de estos, puede alojarse en LangSmith Deployment, y Studio y LangSmith ofrecen capacidades útiles de depuración, evaluación y pruebas.

En el resto del curso empezarás aprendiendo lo básico de LangGraph —estados, nodos y aristas— y construirás ejemplos que ilustran el papel de cada componente. Dominado lo básico, construirás una aplicación en LangGraph. Cabe señalar que este es LangGraph *Essentials*: si quieres explorar los temas con más profundidad, LangChain Academy ofrece un curso completo de LangGraph que entra en más detalle y cubre temas adicionales.

</details>

> Esta misma introducción abre también el módulo 1.

## Siguiente

`01-Modulo-1-LangGraph-Essentials.md`

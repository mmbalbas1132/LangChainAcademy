# 🎓 Quickstart: LangGraph Essentials - Python · Bienvenida y preparación

> Curso: **Quickstart: LangGraph Essentials - Python** (LangChain Academy), un único módulo sobre los conceptos clave de LangGraph: **State, Nodes, Edges, Memory e Interrupts**.
> Esta carpeta es tu **material de estudio y consulta en español de España**: una guía práctica del módulo y un ejemplo final que hace también de ejemplo global.
> Fuentes: página del curso, texto «Getting Set Up», transcripciones oficiales (`Course-Transcripts.txt`) y repositorio público `langchain-ai/lca-langgraph-essentials` (carpeta `python/`). **No hay transcripción** del vídeo «Getting Set Up: Video» (1 min): los pasos de preparación salen del texto oficial y del `README.md` del repositorio.

**Leyenda:** 🎓 concepto · 💻 código · ⚠️ trampa · 📌 resumen · 📁 carpeta/archivo

---

## 1. Mapa de la carpeta

```
5- Quickstart - LangGraph Essentials - Python/
│
├── 00-Bienvenida-y-preparacion.md      ← estás aquí (índice + puesta en marcha)
├── requirements.txt                    ← dependencias (pip install -r requirements.txt)
├── .env.example                        ← plantilla de claves (cópiala como .env)
├── verificar_entorno.py                ← comprueba Python, paquetes, claves y herramientas
│
├── 01-Modulo-1-LangGraph-Essentials/
│   ├── 01-Modulo-1-LangGraph-Essentials-ESTUDIO.md   ← guía práctica del módulo (6 lecciones)
│   └── 01-Modulo-1-Ejemplo-Final.py                  ← ejemplo propio: buzón de soporte por correo
│
└── _archivo/    ← material conservado, fuera del camino
    ├── transcripciones-originales/   ← el documento original del módulo, con las transcripciones completas
    ├── redundantes/                  ← resumen, recopilación de código y bienvenida anterior (ya cubiertos)
    └── hashes-originales-SHA256.txt  ← huellas de los originales (para comprobar que no se tocaron)
```

📌 **Regla de oro:** el ejemplo final no depende de ninguna otra carpeta y se puede lanzar **desde cualquier carpeta**. Los fragmentos sueltos de la guía asumen que ejecutas desde la carpeta raíz del curso. Este curso **no usa** `resources/` ni `img/`.

📌 **Un solo módulo:** no hay `Ejemplo-Global`. El ejemplo final del módulo 1 reúne **todo** el curso, así que hace también de ejemplo global.

---

## 2. Cómo estudiar (orden recomendado)

| Paso | Qué hacer | Archivo |
|---|---|---|
| 1 | Prepara el entorno (sección 4) | este documento |
| 2 | Estudia el módulo: teoría → código → tabla de conceptos, lección a lección | `01-…-ESTUDIO.md` |
| 3 | Ejecuta y modifica el ejemplo final | `01-Modulo-1-Ejemplo-Final.py` |
| Consulta | Dudas puntuales mientras programas | chuleta, tabla de trampas y checklist al final de la guía |
| Fuente | Texto íntegro de las transcripciones | `_archivo/transcripciones-originales/` |

### Mapa del curso

El curso gratuito tiene, según su página, **13 lecciones (~1 hora de vídeo)**: cinco laboratorios básicos y un tutorial acumulativo que construye un flujo de soporte por correo de estilo producción. Es la versión «Essentials»: para más profundidad, el curso completo es *Introduction to LangGraph* (curso 4 de tu carpeta).

| Lección | Tema | Notebook original |
|---|---|---|
| Intro | ¿Por qué LangGraph? (latencia, fiabilidad, respuestas variables) | – (sin notebook) |
| 1 | Nodes: estado y nodos | `L1_nodes.ipynb` |
| 2 | Edges: aristas y ejecución paralela | `L2_edges.ipynb` |
| 3 | Conditional Edges | `L3-L4_cedges_memory.ipynb` |
| 4 | Memory: *checkpointers* | `L3-L4_cedges_memory.ipynb` |
| 5 | Interrupt: *human in the loop* | `L5_interrupt.ipynb` |
| 6 | Application: flujo de soporte por correo | `L6_EmailAgent.ipynb` |

Todo está en una sola guía: [`01-Modulo-1-LangGraph-Essentials/`](01-Modulo-1-LangGraph-Essentials/01-Modulo-1-LangGraph-Essentials-ESTUDIO.md).

<details>
<summary>Orden de contenidos en la plataforma</summary>

- **Bienvenida:** Introducción (4 min) · Getting Set Up (texto) · Getting Set Up: Video (1 min) · Foro y Slack · Course Slides (PDF) · Course Transcripts
- **Módulo 1:** Introducción · Lección 1 (Nodes) · Lección 2 (Edges) · Lección 3 (Conditional Edges) · Lección 4 (Memory) · Lección 5 (Interrupt) · Lección 6 (Application) · encuesta de *feedback*

(Los títulos exactos de las lecciones están en el índice de la guía.)
</details>

---

## 3. Qué necesitas

| Requisito | Detalle |
|---|---|
| **Python** | 3.11, 3.12 o 3.13 según el curso. ⚠️ Tu entorno compartido usa 3.14: ver 4.1 |
| **Gestor de paquetes** | El curso usa `uv` (o `pip`). Aquí basta `pip` con el entorno compartido |
| **Cuenta de OpenAI** | **Solo la Lección 6** (el curso usa `gpt-5-mini`), de pago. Las lecciones 1 a 5 **no usan modelo** |
| Opcional · LangSmith | Trazas y Studio; gratuito. Para ver las trazas, `LANGSMITH_API_KEY` |
| Navegador | Solo si usas Studio (se abre en el navegador) |
| Docker, Node, plan de pago | **No hacen falta** en este curso |

⚠️ Los ejemplos que usan el modelo hacen **llamadas reales** y cuestan algo (poco). El ejemplo final funciona también **sin clave**, con un clasificador de reglas (adaptación nuestra, no es del curso).

---

## 4. Puesta en marcha

### 4.1 Entorno virtual (compartido en la raíz de `LangChainAcademy`)

📁 Esta carpeta cuelga de `LangChainAcademy/`, que ya tiene un **entorno virtual compartido** (`LangChainAcademy/.venv`, Python 3.14 en Windows) y un **`.env` compartido** para todos los cursos. **No hace falta crear otros**: actívalo y completa lo que falte.

```powershell
# Desde la carpeta de este curso, en PowerShell (Windows)
..\.venv\Scripts\Activate.ps1          # en CMD: ..\.venv\Scripts\activate.bat

pip install -r requirements.txt
```
```bash
# Linux / macOS / WSL
source ../.venv/bin/activate
pip install -r requirements.txt
```

⚠️ **Python 3.14 frente a lo que pide el curso.** El curso pide Python 3.11, 3.12 o 3.13, y tu entorno compartido usa 3.14. En este trabajo **las pruebas se hicieron con Python 3.13**; no se ha probado con 3.14.

💻 **Alternativa recomendada si algo no instala o no funciona** (no se ha creado; hazlo tú si la necesitas, **sin tocar el `.venv` compartido**):

```powershell
# Desde LangChainAcademy\ (necesita tener Python 3.13 instalado)
py -3.13 -m venv .venv313
.venv313\Scripts\Activate.ps1
pip install -r "5- Quickstart - LangGraph Essentials - Python\requirements.txt"
```

Con `uv`: `uv venv --python 3.13 .venv313` y `uv pip install -r requirements.txt`.

📁 **Cómo lo hace el curso original** (solo si quieres seguirlo tal cual, con el repositorio oficial; **no hace falta** para esta carpeta):

```bash
git clone https://github.com/langchain-ai/lca-langgraph-essentials.git
cd ./lca-langgraph-essentials/python
cp example.env .env
uv sync
uv run jupyter lab        # o: activar el entorno (source .venv/bin/activate · Windows: .venv\Scripts\activate) y jupyter lab
```

### 4.2 Claves (`.env`)

Las claves viven en **un único `.env`** en la raíz de `LangChainAcademy/` (ya lo tienes; está ignorado por git). Todos los ejemplos llaman a `load_dotenv()`, que busca el `.env` **hacia arriba** desde la ubicación del propio script, así que lo encuentran desde cualquier subcarpeta.

Para este curso necesitas, como mínimo:

```dotenv
OPENAI_API_KEY=...        # Lección 6 (obligatoria para seguir el curso tal cual)

# Opcionales
LANGSMITH_API_KEY=...     # trazas
LANGSMITH_PROJECT=langgraph-py-essentials
LANGSMITH_TRACING=true    # actívalo solo si hay clave válida
```

📁 `.env.example` (en esta carpeta) es solo una **plantilla de referencia**; úsala únicamente si montas el entorno desde cero (cópiala como `.env`).

⚠️ **Nombre de la variable de trazas.** El texto oficial del curso escribe `LANGSMITH_TRACING_V2=true` (con `LANGSMITH_ENDPOINT=https://api.smith.langchain.com`; para la instancia europea, `https://eu.api.smith.langchain.com`). Los demás cursos de esta colección usan `LANGSMITH_TRACING=true`. No se ha comprobado cuál de las dos admite tu versión de LangSmith: `verificar_entorno.py` acepta ambas. El texto del curso lista además `ANTHROPIC_API_KEY`, pero **ninguna lección la usa**.

La configuración general de todos los cursos (claves, regiones de LangSmith, DeepSeek…) está en [`../Configuracion-inicial-de-entornos.md`](../Configuracion-inicial-de-entornos.md).

### 4.3 Verificar el entorno

```bash
python verificar_entorno.py
```

El script (sin gastar tokens) comprueba:

- ✅ Versión de Python (3.11 a 3.13) y entorno virtual activo
- ✅ Paquetes obligatorios y los opcionales (avisa de los que falten)
- ✅ `.env` encontrado y `OPENAI_API_KEY` rellena (nunca imprime su valor)
- ✅ Conflictos entre variables del sistema y las del `.env`
- ✅ Que está en el `PATH` `langgraph` (opcional)

Termina con código 0 si no hay errores. Los ⚠️ son avisos y no impiden trabajar.

### 4.4 Ejecutar los ejemplos

```bash
python 01-Modulo-1-LangGraph-Essentials/01-Modulo-1-Ejemplo-Final.py                  # lecciones 1 a 5 (sin modelo)
python 01-Modulo-1-LangGraph-Essentials/01-Modulo-1-Ejemplo-Final.py aristas memoria   # las que quieras, por nombre
python 01-Modulo-1-LangGraph-Essentials/01-Modulo-1-Ejemplo-Final.py email lote        # flujo de correo
python 01-Modulo-1-LangGraph-Essentials/01-Modulo-1-Ejemplo-Final.py interactivo       # tú escribes las órdenes
```

| Demo | Qué hace | Modelo / claves | Coste y tiempo |
|---|---|---|---|
| `nodos`, `aristas`, `condicionales`, `memoria`, `interrupt` | Lecciones 1 a 5 con entradas simuladas | No | Ninguno; instantáneas |
| `interactivo` | Lección 5 con tu teclado | No | Ninguno |
| `email`, `lote`, `error` | Lección 6: flujo de correo con revisión humana | Opcional (`OPENAI_API_KEY`); sin ella, reglas | Con clave: 2 llamadas por correo; no se ha medido el tiempo con claves reales |
| `estudio` | Imprime el `langgraph.json` propuesto | No | Ninguno |

La guía lleva los mismos pasos en su sección final. Los fragmentos de las lecciones 3 a 5 usan `input()`: **escribe tú** en la terminal.

### 4.5 Studio y el servidor local (opcional)

🎓 LangSmith Studio es el entorno visual para ver, ejecutar y depurar grafos. Funciona levantando un **servidor de desarrollo local** con `langgraph dev` desde la carpeta que contiene un `langgraph.json`.

El curso lo hace así (con su carpeta `studio/` y su `.env` propio):

```bash
cp .env ./studio/.
cd studio
uv run langgraph dev
```

📌 **En esta colección no se hace así:** el ejemplo final deja el grafo de correo listo para servir y la guía propone un `langgraph.json` que apunta al `.env` compartido (`"env": "../../.env"`; es una suposición nuestra para esta estructura de carpetas). Mira el apartado «Archivos de Studio» de la guía y `python 01-Modulo-1-Ejemplo-Final.py estudio`.

⚠️ `langgraph dev` crea una carpeta `.langgraph_api/` allí donde lo ejecutes. Hazlo en una carpeta de pruebas y bórrala al terminar. Studio **no funciona en Google Colab**.

---

## 5. Notas que conviene recordar

- **Idioma:** *prompts*, preguntas y salidas de los ejemplos están en **español de España**. Los *nombres* de funciones, nodos y campos de estado se mantienen en inglés (son identificadores técnicos).
- **Fidelidad al curso:** el código del curso se ha traducido y documentado; se corrigieron dos fallos del notebook de la Lección 6 (`SearchAPIError` sin definir y `str[e]`) y varias erratas. La guía lo explica donde ocurre.
- **Claves del sistema vs. `.env`:** `load_dotenv()` **no sobrescribe** variables que ya existan en el sistema. Si una clave del sistema es distinta, gana la del sistema (el verificador te avisa).
- **Otros proveedores:** el modelo del ejemplo se cambia en **una línea** (`MODELO = "openai:gpt-5-mini"`). El curso solo usa OpenAI. Con DeepSeek (`MODELO = "deepseek:deepseek-chat"`, con `langchain-deepseek` y `DEEPSEEK_API_KEY`) **no está probado** y la salida estructurada depende del proveedor.
- **Nombres antiguos:** el curso habla de LangSmith Studio y LangSmith Deployment; la documentación oficial puede haber renombrado cosas desde que se grabó. La guía conserva el vocabulario del curso y avisa donde importa.
- **Diapositivas:** el PDF de *Course Slides* es material de la plataforma y **no está** en esta carpeta.
- **Soporte:** la comunidad de Slack no es soporte oficial.

---

## 6. Problemas frecuentes

| Síntoma | Causa probable | Solución |
|---|---|---|
| `ModuleNotFoundError` | Entorno no activado o dependencias sin instalar | Activa `.venv` y `pip install -r requirements.txt` |
| `AuthenticationError` / 401 | Clave vacía, con el texto de la plantilla o conflicto con una variable del sistema | `python verificar_entorno.py` |
| Las demos de correo no usan el modelo | No hay `OPENAI_API_KEY` y el ejemplo cae a las reglas | Rellena la clave en el `.env` |
| `ValueError: Checkpointer requires one or more of the following 'configurable' keys…` | Falta el `thread_id` al invocar un grafo con *checkpointer* | Pasa `{"configurable": {"thread_id": "1"}}` |
| El bucle de la Lección 3 no recuerda nada | Sin *checkpointer* (es lo esperado hasta la Lección 4) | Compila con `InMemorySaver` |
| Al reanudar con `Command(resume=…)` no pasa nada | Otro `thread_id` distinto del de la pausa | Usa **el mismo** `config` |
| `AttributeError: 'str' object has no attribute 'get'` | Respondiste a la revisión humana con texto en vez de un diccionario/JSON | `{"approved": true}` |
| `draw_mermaid_png()` falla | Usa el servicio web mermaid.ink (necesita Internet) | `print(graph.get_graph().draw_mermaid())` |
| `langgraph dev` no encuentra el grafo | Falta `langgraph.json` en la carpeta o la ruta `archivo:variable` es incorrecta | Ejecútalo donde esté el `langgraph.json` (ver la guía) |
| El puerto 2024 está ocupado | Otro servidor en marcha | `langgraph dev` elige otro y lo avisa |
| Salen caracteres raros en la consola | Windows sin UTF-8 | El ejemplo ya fuerza UTF-8 en la salida |

---

## 7. Lista de comprobación

- [ ] Entorno virtual activado (`..\.venv`, o `.venv313` con Python 3.13 si algo falla)
- [ ] `pip install -r requirements.txt` sin errores
- [ ] `.env` de la raíz con `OPENAI_API_KEY` (para la Lección 6)
- [ ] `python verificar_entorno.py` sin errores (❌)
- [ ] Vídeos de bienvenida y de preparación vistos en la plataforma
- [ ] (Opcional) `langgraph dev` y Studio funcionando · LangSmith configurado

**Siguiente:** [Módulo 1 · LangGraph Essentials](01-Modulo-1-LangGraph-Essentials/01-Modulo-1-LangGraph-Essentials-ESTUDIO.md).

# 🎓 Project: Ambient Agents with LangGraph · Bienvenida y preparación

> Curso: **Project: Ambient Agents with LangGraph** (LangChain Academy, curso gratuito: 28 elementos, unas 2,5 h de vídeo).
> Esta carpeta es tu **material de estudio y consulta en español de España**: una guía práctica por módulo, un ejemplo final por módulo y un ejemplo global que reúne los seis.
> Fuentes: vídeos y transcripciones oficiales, el texto «Getting Set Up» de la plataforma y el repositorio público `langchain-ai/agents-from-scratch`. Página del curso: <https://academy.langchain.com/courses/take/ambient-agents>. Los vídeos «Course Overview» y las introducciones de cada módulo **no tienen transcripción**: míralos en la plataforma.

**Leyenda:** 🎓 concepto · 💻 código · ⚠️ trampa · 📌 resumen · 📁 carpeta/archivo · 📘 ampliación oficial

---

## 1. Mapa de la carpeta

```
8- Project - Ambient Agents with LangGraph/
│
├── 00-Bienvenida-y-preparacion.md      ← estás aquí (índice + puesta en marcha)
├── requirements.txt                    ← dependencias (pip install -r requirements.txt)
├── .env.example                        ← plantilla de claves (cópiala como .env)
├── verificar_entorno.py                ← comprueba Python, paquetes, claves y programas
│
├── 01-Modulo-1-LangGraph-101/
│   ├── 01-Modulo-1-LangGraph-101-ESTUDIO.md      ← guía práctica del módulo 1
│   └── 01-Modulo-1-Ejemplo-Final.py              ← herramienta, workflow, agente, interrupción
├── 02-Modulo-2-Construyendo-Agentes/
│   ├── 02-Modulo-2-Construyendo-Agentes-ESTUDIO.md
│   └── 02-Modulo-2-Ejemplo-Final.py              ← router de triaje + agente de respuesta
├── 03-Modulo-3-Evaluacion-de-Agentes/
│   ├── 03-Modulo-3-Evaluacion-de-Agentes-ESTUDIO.md
│   └── 03-Modulo-3-Ejemplo-Final.py              ← dataset, evaluadores, juez
├── 04-Modulo-4-Human-in-the-Loop/
│   ├── 04-Modulo-4-Human-in-the-Loop-ESTUDIO.md
│   └── 04-Modulo-4-Ejemplo-Final.py              ← interrupciones tipo Agent Inbox
├── 05-Modulo-5-Memoria/
│   ├── 05-Modulo-5-Memoria-ESTUDIO.md
│   └── 05-Modulo-5-Ejemplo-Final.py              ← perfiles de preferencias en el store
├── 06-Modulo-6-Despliegue/
│   ├── 06-Modulo-6-Despliegue-ESTUDIO.md
│   └── 06-Modulo-6-Ejemplo-Final.py              ← Gmail simulado, ingesta, cron, langgraph.json
├── 07-Ejemplo-Global/
│   ├── Ejemplo-Global-Modulos-1-a-6.md           ← explicación del ejemplo global
│   └── Ejemplo-Global-Modulos-1-a-6.py           ← «la bandeja de Lance» con TODO el curso
│
└── _archivo/    ← material conservado, fuera del camino
    ├── transcripciones-originales/   ← las 6 transcripciones completas, sin tocar
    └── redundantes/                  ← bienvenida anterior, resumen y recopilación de código (ya cubiertos por las guías)
```

📌 **Regla de oro:** este curso **no usa archivos de recursos** (no hay `resources/` ni `img/`): los correos de ejemplo y el Gmail simulado van dentro de los propios ejemplos. Los ejemplos finales calculan sus rutas desde su propia ubicación, así que puedes lanzarlos **desde cualquier carpeta**. Los fragmentos sueltos de las guías asumen que ejecutas desde **esta carpeta raíz** (cargan el ejemplo del módulo con una ruta relativa a ella).

---

## 2. Cómo estudiar (orden recomendado)

| Paso | Qué hacer | Archivo |
|---|---|---|
| 1 | Prepara el entorno (sección 4) | este documento |
| 2 | Estudia el módulo: teoría → código → tabla de conceptos | `0X-…-ESTUDIO.md` |
| 3 | Ejecuta y modifica el ejemplo final del módulo | `0X-…-Ejemplo-Final.py` |
| 4 | Repite con los módulos siguientes (cada uno asume el anterior) | |
| 5 | Cierra con el ejemplo global: es la prueba de que lo has integrado | `07-Ejemplo-Global/` |
| Consulta | Dudas puntuales mientras programas | *cheat sheet*, tabla de trampas y checklist al final de cada guía |
| Fuente | Texto íntegro de las transcripciones | `_archivo/transcripciones-originales/` |

### Mapa del curso

| Módulo | Tema | Qué construyes | Guía |
|---|---|---|---|
| 1 | LangGraph 101 | Herramientas, workflow frente a agente, persistencia e interrupciones | `01-Modulo-1-LangGraph-101/` |
| 2 | Building Agents | Router de triaje (`ignore` / `notify` / `respond`) + agente de respuesta | `02-Modulo-2-Construyendo-Agentes/` |
| 3 | Agent Evaluations | Dataset y evaluadores (triaje, trayectoria, LLM como juez) | `03-Modulo-3-Evaluacion-de-Agentes/` |
| 4 | Human-in-the-Loop | Interrupciones y Agent Inbox: aceptar, editar, responder, ignorar | `04-Modulo-4-Human-in-the-Loop/` |
| 5 | Memory | Memoria a largo plazo: el asistente aprende de tus respuestas | `05-Modulo-5-Memoria/` |
| 6 | Deployment | Gmail, ingesta, despliegue alojado y cron | `06-Modulo-6-Despliegue/` |

<details>
<summary>Orden real de lecciones en la plataforma</summary>

- Course Overview (vídeo, 3 min) · Getting Set Up (texto)
- **Módulos 1 a 6:** cada uno con un vídeo de introducción («Module N Introduction», sin transcripción) y un vídeo de contenido: **LangGraph 101 · Building Agents · Agent Evaluations · Human-in-the-Loop · Memory · Deployment**
- El texto oficial habla de «cinco módulos», pero la página tiene seis (el sexto, de despliegue).
</details>

---

## 3. Qué necesitas

| Requisito | Detalle |
|---|---|
| **Python** | `>=3.11, <3.14` según el curso (tu entorno compartido usa 3.14; ver 4.1) |
| **Cuenta de OpenAI** | De pago, aunque el coste del curso es pequeño. Modelo del curso: **`gpt-4.1`** (y `gpt-4o` para el juez del Módulo 3) → `OPENAI_API_KEY` |
| Opcional · LangSmith | Trazas, evaluación en la nube (Módulo 3) y Studio. Nivel gratuito → `LANGSMITH_API_KEY` |
| Opcional · Google Cloud | Solo para usar **Gmail y Calendar reales** (Módulo 6, **no probado**): proyecto con las APIs activadas y credenciales OAuth de «Desktop app» |
| Opcional · LangSmith Deployment | Solo para el **despliegue alojado** y el cron (Módulo 6, **no probado**): cuenta con acceso a *Deployments* |
| Opcional · `langgraph-cli[inmem]` | Servidor local `langgraph dev` (Módulo 6; ya en `requirements.txt`) |
| Navegador y `git` | Chrome recomendado; `git` solo si quieres clonar el repositorio del curso |

⚠️ Los ejemplos finales y el global **hacen llamadas reales al modelo** (cuestan dinero); en la sección 4.5 tienes el orden de magnitud de cada uno. Ninguno se conecta a Gmail ni a Google Calendar: ambos están simulados.

---

## 4. Puesta en marcha (5 pasos)

### 4.1 Entorno virtual (compartido en la raíz de `LangChainAcademy`)

📁 Esta carpeta cuelga de `LangChainAcademy/`, que ya tiene un **entorno virtual compartido** (`LangChainAcademy/.venv`, Python 3.14 en Windows) y un **`.env` compartido** para todos los cursos. **No hace falta crear otros**: actívalo y completa lo que falte.

```powershell
# Desde la carpeta de este curso, en PowerShell (Windows)
..\.venv\Scripts\Activate.ps1          # en CMD: ..\.venv\Scripts\activate.bat

# Instala/actualiza lo que necesita este curso (añade p. ej. langgraph-sdk y langgraph-cli)
pip install -r requirements.txt
```
```bash
# Linux / macOS / WSL
source ../.venv/bin/activate
pip install -r requirements.txt
```

⚠️ **Versión de Python.** El curso declara `>=3.11, <3.14` y tu entorno usa **3.14**. Los ejemplos se probaron en **Python 3.13** (LangGraph 1.2.18, `langgraph-cli` 0.4.40, `langgraph-sdk` 0.4.10); **no se han probado en 3.14**. Si algún paquete (sobre todo el servidor `langgraph dev` del Módulo 6) diera problemas, crea un entorno con Python 3.13 (`py -3.13 -m venv .venv313`) y repite el `pip install -r requirements.txt`.

💻 Si quisieras un entorno **solo para este curso**: `python -m venv .venv` dentro de esta carpeta y el mismo `pip install -r requirements.txt`. Alternativa con `uv`: `uv venv` y `uv pip install -r requirements.txt`.

### 4.2 Claves (`.env`)

Las claves viven en **un único `.env`** en la raíz de `LangChainAcademy/` (ya lo tienes; está ignorado por git). Todos los ejemplos llaman a `load_dotenv()`, que busca el `.env` **hacia arriba** desde la ubicación del propio script, así que lo encuentran desde cualquier subcarpeta.

Para este curso necesitas, como mínimo:

```dotenv
OPENAI_API_KEY=...        # obligatoria

# Opcionales
LANGSMITH_API_KEY=...     # trazas y demo 'langsmith' del Módulo 3
LANGSMITH_TRACING=true    # actívalo solo si hay clave válida
DEEPSEEK_API_KEY=...      # solo si cambias el modelo a DeepSeek (sección 5)
```

📁 `.env.example` (en esta carpeta) es solo una **plantilla de referencia** con las variables del curso; úsala únicamente si montas el entorno desde cero (cópiala como `.env`). La configuración general de todos los cursos (claves, regiones de LangSmith, DeepSeek…) está en [`../Configuracion-inicial-de-entornos.md`](../Configuracion-inicial-de-entornos.md).

⚠️ Las credenciales de **Gmail** (`secrets.json`, `token.json`, `GMAIL_SECRET`, `GMAIL_TOKEN`) **no van en este `.env` de la raíz ni en ningún repositorio**; el Módulo 6 explica dónde se guardan.

### 4.3 Comprobar los recursos

Este curso **no necesita archivos de recursos**. Lo único que puede hacer falta fuera de los ejemplos es el repositorio oficial si quieres seguir los notebooks originales o probar el Gmail real:

```bash
git clone https://github.com/langchain-ai/agents-from-scratch.git
cd agents-from-scratch
cp .env.example .env
pip install -e .      # instala el paquete editable que expone «email_assistant»
```

⚠️ Los ejemplos de esta carpeta son **autocontenidos** (llevan sus propios prompts, herramientas y utilidades en español): **no necesitan** el paquete `email_assistant` ni clonar nada.

### 4.4 Verificar el entorno

```bash
python verificar_entorno.py
```

El script (sin gastar tokens) comprueba:

- ✅ Versión de Python (3.11 a 3.13) y entorno virtual activo
- ✅ Paquetes obligatorios instalados (y avisa de los de cada módulo y los opcionales que falten)
- ✅ `.env` encontrado y `OPENAI_API_KEY` rellena (nunca imprime su valor)
- ✅ Conflictos entre variables del sistema y las del `.env`
- ✅ El programa opcional `langgraph` en el `PATH` (servidor local del Módulo 6)

Termina con código 0 si no hay errores. Los ⚠️ son avisos y no impiden trabajar.

### 4.5 Ejecutar los ejemplos

```bash
python 01-Modulo-1-LangGraph-101/01-Modulo-1-Ejemplo-Final.py modelo herramientas
python 02-Modulo-2-Construyendo-Agentes/02-Modulo-2-Ejemplo-Final.py triaje
python 03-Modulo-3-Evaluacion-de-Agentes/03-Modulo-3-Ejemplo-Final.py dataset triaje
python 04-Modulo-4-Human-in-the-Loop/04-Modulo-4-Ejemplo-Final.py aceptar
python 05-Modulo-5-Memoria/05-Modulo-5-Ejemplo-Final.py store editar
python 06-Modulo-6-Despliegue/06-Modulo-6-Ejemplo-Final.py estructura buscador   # sin modelo
python 07-Ejemplo-Global/Ejemplo-Global-Modulos-1-a-6.py estructura buscador       # sin modelo
```

Sin argumentos, cada ejemplo ejecuta todas sus demos (el del Módulo 6, solo las baratas; el global, `todo`).

| Ejemplo | Demos | Llamadas al modelo* | Notas |
|---|---|---|---|
| Módulo 1 | `modelo` · `herramientas` · `workflow` · `bucle` · `agente` · `persistencia` · `interrupcion` | ≈ 9 (todas) | Segundos |
| Módulo 2 | `herramientas` · `triaje` · `agente` · `completo` | ≈ 12 (todas) | `completo` usa varias llamadas por correo |
| Módulo 3 | `dataset` · `trayectoria` · `triaje` · `juez` · `langsmith` | ≈ 40 (todas) | `juez` usa además `gpt-4o`; `langsmith` solo corre con `LANGSMITH_API_KEY` y **crea un dataset en tu cuenta** |
| Módulo 4 | `aceptar` · `editar` · `feedback` · `pregunta` · `notificar` | ≈ 25 (todas) | Simula las respuestas del humano |
| Módulo 5 | `store` · `aceptar` · `editar` · `feedback` · `ignorar` · `notificar` | ≈ 34 (todas) | Cada edición añade una llamada de actualización de memoria |
| Módulo 6 | `estructura` · `buscador` (gratis) · `local` · `ingesta` · `cron` | `local` ≈ 8 | `ingesta` necesita `langgraph dev`; `cron` un despliegue **alojado** (no probado) |
| Global | `todo` = `primitivas` · `asistente` · `evaluacion` · `hitl` · `memoria` · `estructura` · `buscador` · `jornada` (+ `juez`, `ingesta`, `cron` aparte) | `todo` ≈ 61 | Ver [`07-Ejemplo-Global/`](07-Ejemplo-Global/Ejemplo-Global-Modulos-1-a-6.md) |

\* Llamadas contadas en el recorrido de un **modelo simulado**; con el modelo real el agente puede dar más o menos pasos, así que es un **orden de magnitud**, no una tarifa. No se han ejecutado con OpenAI real.

---

## 5. Notas que conviene recordar

- **Idioma:** prompts, descripciones de tools, correos de ejemplo y salidas de los ejemplos están en **español de España** (en el curso original están en inglés y se han traducido). Los *nombres* de funciones, tools, campos de estado, claves del protocolo de Agent Inbox y claves de `langgraph.json` se mantienen en inglés (son identificadores técnicos).
- **Claves del sistema vs. `.env`:** `load_dotenv()` **no sobrescribe** variables que ya existan en el sistema. Si una clave del sistema es distinta, gana la del sistema (el verificador te avisa).
- **LangSmith:** si activas `LANGSMITH_TRACING=true`, necesitas un `LANGSMITH_API_KEY` válido. El texto oficial menciona `LANGCHAIN_API_KEY`, pero el `.env` de ejemplo del repositorio usa `LANGSMITH_API_KEY`: usa este. Si tu cuenta está en la UE, descomenta `LANGSMITH_ENDPOINT` en la plantilla.
- **Gmail y Calendar:** todo lo ejecutable usa un **Gmail simulado**. Conectar uno real (OAuth «Desktop app», `setup_gmail.py`, `run_ingest.py`) se explica en el Módulo 6 a partir del `README` del repositorio y **no se ha probado**.
- **Otros proveedores (DeepSeek):** el curso usa `init_chat_model`, así que basta cambiar la línea `MODELO` de cada ejemplo por `"deepseek:deepseek-chat"` (con `pip install langchain-deepseek` y `DEEPSEEK_API_KEY` en el `.env`). Es una **sugerencia, no del curso, y sin probar**: los ejemplos dependen de `with_structured_output` y de `tool_choice` forzado, que pueden comportarse distinto.
- **`langgraph dev`:** crea una carpeta `.langgraph_api` junto al `langgraph.json`; no la subas a git. Escucha en el puerto **2024**; si está ocupado elige otro por su cuenta (mira la línea «🚀 API» de su salida).
- **Slack de la comunidad:** no es soporte oficial (para clientes: support@langchain.dev).

### `langgraph.json` del repositorio (para leerlo; el Módulo 6 lo explica)

```json
{
    "dockerfile_lines": [],
    "graphs": {
      "langgraph101": "./src/email_assistant/langgraph_101.py:app",
      "email_assistant": "./src/email_assistant/email_assistant.py:email_assistant",
      "email_assistant_hitl": "./src/email_assistant/email_assistant_hitl.py:email_assistant",
      "email_assistant_hitl_memory": "./src/email_assistant/email_assistant_hitl_memory.py:email_assistant",
      "email_assistant_hitl_memory_gmail": "./src/email_assistant/email_assistant_hitl_memory_gmail.py:email_assistant",
      "cron": "./src/email_assistant/cron.py:graph"
    },
    "python_version": "3.11",
    "env": ".env",
    "dependencies": ["."]
}
```

### Dependencias principales (versiones mínimas del `pyproject.toml` del curso)

`langchain>=1.0.0`, `langchain-core>=1.0.0`, `langchain-openai>=1.0.0`, `langgraph>=1.0.0`, `langsmith[pytest]>=0.4.37`, `langgraph-cli[inmem]>=0.4.0`, `google-api-python-client>=2.128.0` (solo Gmail real), `python-dotenv`. Solo para los notebooks originales: `jupyter`, `pandas`, `matplotlib`, `pytest`, `pytest-xdist`, `rich`, `html2text`, `pyppeteer`.

---

## 6. Problemas frecuentes

| Síntoma | Causa probable | Solución |
|---|---|---|
| `ModuleNotFoundError` | Entorno no activado o dependencias sin instalar | Activa `.venv` y `pip install -r requirements.txt` |
| `ModuleNotFoundError: email_assistant` | Estás usando código del repositorio original sin instalarlo | Los ejemplos de esta carpeta no lo necesitan; para el repositorio, `pip install -e .` |
| `AuthenticationError` / 401 | Clave vacía, con el texto de la plantilla o conflicto con una variable del sistema | `python verificar_entorno.py` |
| La ingesta falla con `ReadError` o conexión rechazada | El servidor no está en marcha, o `langgraph dev` cambió de puerto porque el 2024 estaba ocupado | Usa la URL de la línea «🚀 API» con `--url` |
| `langgraph dev` no arranca o falla al importar | Python 3.14 (no probado) | Crea un entorno con Python 3.13 (ver 4.1) |
| Un hilo interrumpido no se reanuda | Falta el `thread_id` o el *checkpointer* | Compila con `InMemorySaver()` en los scripts; en el servidor lo pone la plataforma |
| `store.put` con un texto suelto falla | El valor del store debe ser un diccionario | Guarda `{"preferencias": texto}` (Módulo 5) |
| Emojis rotos en la consola de Windows | Codificación de la consola | Los ejemplos fuerzan UTF-8 en la salida |
| La demo `langsmith` del Módulo 3 se omite | Falta `LANGSMITH_API_KEY` | Es opcional; `triaje` y `trayectoria` hacen lo mismo en local |

---

## 7. Lista de comprobación

- [ ] Entorno virtual compartido activado (`..\.venv`)
- [ ] `pip install -r requirements.txt` sin errores
- [ ] `.env` de la raíz con `OPENAI_API_KEY`
- [ ] `python verificar_entorno.py` sin errores (❌)
- [ ] Python 3.11–3.13 (o entorno alternativo con 3.13 si hay problemas)
- [ ] Vídeos de bienvenida y de introducción vistos en la plataforma
- [ ] (Opcional) LangSmith configurado
- [ ] (Opcional, **no probado**) Gmail real y despliegue alojado

**Siguiente:** [Módulo 1 · LangGraph 101](01-Modulo-1-LangGraph-101/01-Modulo-1-LangGraph-101-ESTUDIO.md).

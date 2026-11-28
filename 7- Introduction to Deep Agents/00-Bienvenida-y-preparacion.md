# 🎓 Introduction to Deep Agents · Bienvenida y preparación

> Curso: **Introduction to Deep Agents** (LangChain Academy), seis módulos sobre cómo construir agentes que planifican, usan archivos, delegan en subagentes y se despliegan.
> Esta carpeta es tu **material de estudio y consulta en español de España**: una guía práctica por módulo, un ejemplo final por módulo y un ejemplo global que reúne los seis.
> Fuentes: página del curso, texto «Getting Set Up», lecciones de texto y vídeo, repositorio público `langchain-ai/lca-deepagents` y, donde se indica con 📘, comprobaciones hechas ejecutando los paquetes o leyendo la documentación oficial. Los vídeos de introducción de módulo y las encuestas **no tienen texto**: míralos en la plataforma.

**Leyenda:** 🎓 concepto · 💻 código · ⚠️ trampa · 📌 resumen · 📁 carpeta/archivo · 📘 dato comprobado

---

## 1. Mapa de la carpeta

```
7- Introduction to Deep Agents/
│
├── 00-Bienvenida-y-preparacion.md      ← estás aquí (índice + puesta en marcha)
├── requirements.txt                    ← dependencias (pip install -r requirements.txt)
├── .env.example                        ← plantilla de claves (cópiala como .env)
├── verificar_entorno.py                ← comprueba Python, paquetes, claves, Chinook y herramientas
├── models.py                           ← modelos compartidos de los fragmentos (cambias de proveedor aquí)
│
├── 01-Modulo-1-Construyendo-un-Deep-Agent/
│   ├── 01-Modulo-1-Construyendo-un-Deep-Agent-ESTUDIO.md   ← guía práctica del módulo 1
│   └── 01-Modulo-1-Ejemplo-Final.py                        ← ejemplo propio: analista de Chinook
├── 02-Modulo-2-Entorno-de-Ejecucion/
│   ├── 02-Modulo-2-Entorno-de-Ejecucion-ESTUDIO.md
│   └── 02-Modulo-2-Ejemplo-Final.py                        ← ejemplo propio: permisos, shell, intérprete, sandbox
├── 03-Modulo-3-Gestion-de-Contexto/
│   ├── 03-Modulo-3-Gestion-de-Contexto-ESTUDIO.md
│   └── 03-Modulo-3-Ejemplo-Final.py                        ← ejemplo propio: sumarización, skills, memoria
├── 04-Modulo-4-Subagentes/
│   ├── 04-Modulo-4-Subagentes-ESTUDIO.md
│   └── 04-Modulo-4-Ejemplo-Final.py                        ← ejemplo propio: equipo de subagentes y revisión masiva
├── 05-Modulo-5-Proyecto-Final-Asistente-de-Ventas/
│   ├── 05-Modulo-5-Proyecto-Final-Asistente-de-Ventas-ESTUDIO.md
│   └── 05-Modulo-5-Ejemplo-Final.py                        ← ejemplo propio: asistente de ventas (servidor, MCP, async)
├── 06-Modulo-6-Managed-Deep-Agents/
│   ├── 06-Modulo-6-Managed-Deep-Agents-ESTUDIO.md
│   └── 06-Modulo-6-Ejemplo-Final.py                        ← ejemplo propio: genera y compila el proyecto MDA
├── 07-Ejemplo-Global/
│   ├── Ejemplo-Global-Modulos-1-a-6.md                     ← explicación del ejemplo global
│   └── Ejemplo-Global-Modulos-1-a-6.py                     ← analista jefe con TODO el curso
│
├── mis-ejemplos/
│   └── 07-Ejemplos-propios-en-espanol-con-DeepSeek.md      ← TU material (no se ha tocado)
│
└── _archivo/    ← material conservado, fuera del camino
    ├── transcripciones-originales/   ← los 6 documentos originales con las transcripciones completas
    ├── redundantes/                  ← bienvenida anterior, resumen y recopilación de código (ya cubiertos)
    ├── mis-scripts/                  ← (vacía) para tus scripts sueltos
    └── hashes-originales-SHA256.txt  ← huellas de los originales (para comprobar que no se tocaron)
```

📌 **Regla de oro:** los ejemplos finales no dependen de ninguna otra carpeta y se pueden lanzar **desde cualquier carpeta** (calculan sus rutas desde su propia ubicación). Los fragmentos sueltos de las guías asumen que ejecutas desde la **carpeta raíz del curso** (la que contiene `models.py`).

📁 **`Chinook.db` (la base de datos de música):** este curso **no tiene** carpeta `resources/`. Los ejemplos la buscan primero en `resources/` de esta carpeta y, si no está, en `../1- Introduction to LangChain - Python/resources/Chinook.db`, que ya tienes. No hace falta copiar nada; si no la encuentran, las demos de SQL **se omiten con un aviso**.

---

## 2. Cómo estudiar (orden recomendado)

| Paso | Qué hacer | Archivo |
|---|---|---|
| 1 | Prepara el entorno (sección 4) y ejecuta `verificar_entorno.py` | este documento |
| 2 | Estudia el módulo: teoría → código → tabla de conceptos | `0X-…-ESTUDIO.md` |
| 3 | Ejecuta y modifica el ejemplo final del módulo | `0X-…-Ejemplo-Final.py` |
| 4 | Repite con los módulos siguientes (cada uno asume los anteriores) | |
| 5 | Cierra con el ejemplo global: es la prueba de que lo has integrado | `07-Ejemplo-Global/` |
| Consulta | Dudas puntuales mientras programas | chuleta, tabla de trampas y checklist al final de cada guía |
| Fuente | Texto íntegro de las transcripciones | `_archivo/transcripciones-originales/` |

### Mapa del curso

| Módulo | Tema | Guía |
|---|---|---|
| 0 | Bienvenida y preparación del entorno | este documento |
| 1 | Construir un Deep Agent: modelos, *system prompt*, tools, MCP, hilos y aprobación humana | [`01-Modulo-1-…/`](01-Modulo-1-Construyendo-un-Deep-Agent/01-Modulo-1-Construyendo-un-Deep-Agent-ESTUDIO.md) |
| 2 | Entorno de ejecución: archivos, *backends*, permisos, shell, sandboxes, intérprete | [`02-Modulo-2-…/`](02-Modulo-2-Entorno-de-Ejecucion/02-Modulo-2-Entorno-de-Ejecucion-ESTUDIO.md) |
| 3 | Gestión de contexto: sumarización y *offloading*, skills, memoria | [`03-Modulo-3-…/`](03-Modulo-3-Gestion-de-Contexto/03-Modulo-3-Gestion-de-Contexto-ESTUDIO.md) |
| 4 | Subagentes: delegación, equipo de subagentes, subagentes dinámicos | [`04-Modulo-4-…/`](04-Modulo-4-Subagentes/04-Modulo-4-Subagentes-ESTUDIO.md) |
| 5 | Proyecto final: despliegue local, asistente de ventas, subagentes asíncronos | [`05-Modulo-5-…/`](05-Modulo-5-Proyecto-Final-Asistente-de-Ventas/05-Modulo-5-Proyecto-Final-Asistente-de-Ventas-ESTUDIO.md) |
| 6 | Managed Deep Agents (MDA, beta): despliegue gestionado en LangSmith | [`06-Modulo-6-…/`](06-Modulo-6-Managed-Deep-Agents/06-Modulo-6-Managed-Deep-Agents-ESTUDIO.md) |
| – | Ejemplo global | [`07-Ejemplo-Global/`](07-Ejemplo-Global/Ejemplo-Global-Modulos-1-a-6.md) |

<details>
<summary>Orden de lecciones en cada módulo (como aparecen en la plataforma)</summary>

- **Módulo 1:** Introducción · Deep Agents Overview · Running a Deep Agent · Models · The System Prompt · Tools · MCP · Messages, Threads and Checkpointers · HITL · Test Your Skills · Encuesta
- **Módulo 2:** Introducción · The Deep Agent Environment · The Filesystem Backends · Sandboxes and LocalShell · Interpreter · Encuesta
- **Módulo 3:** Introducción · Overview · Summarization and Offload · Skills · Memory · Encuesta
- **Módulo 4:** Introducción · Delegation · Building a Subagent Team · Dynamic Subagents · Encuesta
- **Módulo 5:** Introducción · Project Overview · Local Deployment · The Sales Assistant · Asynchronous Subagents · The Advanced Sales Assistant · Encuesta
- **Módulo 6:** What is Managed Deep Agents? · Deploying an Agent using MDA · Conclusión · Encuesta final

(Los títulos y el orden exactos de cada guía están en su índice. La sección de bienvenida de la plataforma tiene 6 elementos: Welcome, Getting Set Up en Python y TypeScript —vídeo y texto— y Language Translation; este documento sustituye al texto de preparación y a la traducción con el navegador.)
</details>

> **Recomendación del curso:** hazlo en **Python** (es el lenguaje con todas las funcionalidades; en TypeScript faltan algunas, p. ej. `delete` y `respond` en HITL).

---

## 3. Qué necesitas

| Requisito | Detalle |
|---|---|
| **Python** | 3.11 o superior según el curso (el texto admite 3.11–3.14). Los ejemplos se **probaron con Python 3.13**; ⚠️ ver 4.1 |
| **WSL (Windows)** | El curso se ejecuta con **WSL2** (Ubuntu): haz todo desde la terminal de WSL |
| **Clave de un proveedor de modelos** | El curso usa **Anthropic** por defecto (`ANTHROPIC_API_KEY`). De pago. Puedes usar otro (DeepSeek, OpenAI, Ollama local): ver `models.py` |
| **LangSmith** (opcional) | Trazas gratuitas (`LANGSMITH_API_KEY`). ⚠️ Los **sandboxes** de LangSmith (Módulos 2 y 5) y **Managed Deep Agents** (Módulo 6, beta) son de pago o requieren una cuenta con acceso; las demos correspondientes **solo se ejecutan si las pides** |
| **Tavily** (opcional) | `TAVILY_API_KEY`: búsqueda web de los boletines (Módulos 4 y 5). Sin ella esas demos se omiten |
| **Chinook.db** | Ya la tienes en el curso 1 (ver arriba) |
| `uv`, `git` | Solo si sigues el repositorio oficial del curso (4.6); los ejemplos de esta carpeta funcionan con `pip` |

⚠️ Los ejemplos que usan el modelo hacen **llamadas reales** y cuestan algo. Cada guía indica el coste relativo de cada demo y cuáles no necesitan modelo. Las pruebas de este material se hicieron con un **modelo simulado**: ver cada guía para lo que se probó y lo que no.

---

## 4. Puesta en marcha

### 4.1 Entorno virtual (compartido en la raíz de `LangChainAcademy`)

📁 Esta carpeta cuelga de `LangChainAcademy/`, que tiene un **entorno virtual compartido** (`LangChainAcademy/.venv`) y un **`.env` compartido** para todos los cursos.

⚠️ **Dos avisos sobre ese entorno:**
1. **Es un entorno de Windows** (`.venv\Scripts\…`). Desde **WSL no se puede activar**: necesitas uno de **Linux**.
2. **Usa Python 3.14** y los ejemplos se probaron con **3.13**. El intérprete `langchain-quickjs` (Módulos 2, 4 y 5) y el resto de dependencias **no se han probado en 3.14**.

```powershell
# Windows nativo (PowerShell), desde la carpeta de este curso
..\.venv\Scripts\Activate.ps1          # en CMD: ..\.venv\scripts\activate.bat
pip install -r requirements.txt
```

💻 **Sugerencia (no del curso, sin probar tu configuración): un entorno de Linux para WSL.** No se ha creado; hazlo tú sin tocar el `.venv` compartido:

```bash
# En WSL, desde la carpeta del curso (la ruta de Windows C:\Users\… se ve en /mnt/c/Users/…)
cd "/mnt/c/Users/mmbal/OneDrive/Desktop/LangChainAcademy/7- Introduction to Deep Agents"

python3 --version                       # idealmente 3.13 (con 3.14 ver el aviso de arriba)
python3 -m venv ~/venvs/lca-deepagents  # en tu carpeta de WSL: es más rápido que dentro de /mnt/c
source ~/venvs/lca-deepagents/bin/activate
pip install -r requirements.txt
```

Con `uv`: `uv venv --python 3.13 ~/venvs/lca-deepagents` y `uv pip install -r requirements.txt`.

### 4.2 Claves (`.env`)

Las claves viven en **un único `.env`** en la raíz de `LangChainAcademy/` (ignorado por git). Todos los ejemplos llaman a `load_dotenv()`, que busca el `.env` **hacia arriba** desde la ubicación del propio script, así que lo encuentran desde cualquier subcarpeta.

Para este curso necesitas, como mínimo:

```dotenv
ANTHROPIC_API_KEY=...        # obligatoria con el modelo por defecto (¡sin «#» delante!)

# Opcionales
TAVILY_API_KEY=...           # Módulos 4 y 5 (boletín con búsqueda web)
LANGSMITH_API_KEY=...        # trazas, sandboxes (Módulo 2) y MDA (Módulo 6)
LANGSMITH_PROJECT=lca-deepagents
LANGSMITH_TRACING=true       # actívalo solo si hay clave válida
# LANGSMITH_ENDPOINT=https://eu.api.smith.langchain.com   # instancia europea (estás en España)
```

📁 `.env.example` (en esta carpeta) es solo una **plantilla de referencia**; úsala únicamente si montas el entorno desde cero (cópiala como `.env`). La configuración general de todos los cursos (claves, regiones de LangSmith, DeepSeek…) está en [`../Configuracion-inicial-de-entornos.md`](../Configuracion-inicial-de-entornos.md).

⚠️ **Si una clave aparece con `#` delante en tu `.env`, está comentada y no vale.** `verificar_entorno.py` lo detecta.
⚠️ El curso original usa `load_dotenv(override=True)` (el `.env` manda sobre el sistema); los ejemplos de esta carpeta usan `load_dotenv()` normal: **no pisa** una variable que ya exista en el sistema.

### 4.3 Otro proveedor de modelos

Los fragmentos de las guías hacen `from models import model, strong_model`: se cambia de proveedor **en `models.py`** (UNA sola línea activa). Los ejemplos finales no usan `models.py`: tienen sus propias constantes `MODELO` / `MODELO_FUERTE` al principio.

| Proveedor | Clave / requisito |
|---|---|
| Anthropic (curso) | `ANTHROPIC_API_KEY` |
| DeepSeek (tu configuración) | `DEEPSEEK_API_KEY` + `pip install langchain-deepseek` |
| OpenAI | `OPENAI_API_KEY` |
| Ollama (local) | sin clave; `ollama pull qwen2.5:7b` antes |

⚠️ Los deep agents necesitan llamadas a herramientas **fiables**. Con modelos pequeños (7B) es normal que ignoren el prompt o entren en bucle: es una limitación del modelo. El identificador `anthropic:claude-sonnet-5` que escribe el curso **no figura** en la lista oficial de modelos de Anthropic; en `models.py` y en los ejemplos se usa `claude-sonnet-5-5`.

### 4.4 Verificar el entorno

```bash
python verificar_entorno.py
```

El script (sin gastar tokens) comprueba:

- ✅ Versión de Python (≥ 3.11; avisa con 3.14), WSL y entorno virtual (avisa si es uno de Windows visto desde Linux)
- ✅ Paquetes obligatorios, los de cada módulo y los opcionales (avisa de los que falten)
- ✅ `.env` encontrado y al menos **una clave de modelo** rellena (nunca imprime su valor)
- ✅ Conflictos entre variables del sistema y las del `.env`
- ✅ `Chinook.db` (aquí o en el curso 1)
- ✅ `langgraph` y `mda` (opcionales)

Termina con código 0 si no hay errores. Los ⚠️ son avisos y no impiden trabajar.

### 4.5 Ejecutar los ejemplos

```bash
python 01-Modulo-1-Construyendo-un-Deep-Agent/01-Modulo-1-Ejemplo-Final.py
python 02-Modulo-2-Entorno-de-Ejecucion/02-Modulo-2-Ejemplo-Final.py permisos eval
python 03-Modulo-3-Gestion-de-Contexto/03-Modulo-3-Ejemplo-Final.py skills memoria
python 04-Modulo-4-Subagentes/04-Modulo-4-Ejemplo-Final.py planificacion fork
python 05-Modulo-5-Proyecto-Final-Asistente-de-Ventas/05-Modulo-5-Ejemplo-Final.py servidor
python 06-Modulo-6-Managed-Deep-Agents/06-Modulo-6-Ejemplo-Final.py       # sin modelo ni claves
python 07-Ejemplo-Global/Ejemplo-Global-Modulos-1-a-6.py                  # local + mda
```

| Ejemplo | Demos | Coste / requisitos |
|---|---|---|
| Módulo 1 | `basico` · `dominio` · `sql` · `mcp-local` · `hilos` · `hitl` · `hitl-respond` (por defecto); `mcp` (con `todo`, necesita internet) | Bajo; clave del modelo |
| Módulo 2 | `permisos` · `orden-reglas` · `shell` · `eval` · `ptc` (por defecto); `sandbox`, `sandbox-ventas` solo por nombre | Bajo–medio; los sandboxes **se facturan** (`LANGSMITH_API_KEY`) |
| Módulo 3 | `sumarizacion` · `offloading` · `skills` · `memoria` · `aislamiento` · `equipo` | Bajo–medio; no necesita `Chinook.db` |
| Módulo 4 | `planificacion` · `delegacion` · `fork` · `equipo` · `equipo-web` · `dinamicos` | Medio (varios subagentes); `equipo-web` necesita Tavily |
| Módulo 5 | `servidor` · `asistente` · `asistente-boletin` · `asistente-http` · `asincrono` (por defecto); `avanzado`, `sandbox` solo por nombre | Medio–alto (arrancan servidores locales; puertos 2024 y 2025 libres) |
| Módulo 6 | `crear` · `comparar` · `compilar` · `local` (por defecto); `desplegar`, `borrar` solo con `--confirmar` | **Ninguno** en las por defecto (sin modelo); `mda` instalado |
| Global | `local` · `mda` (por defecto); `servidor` | Medio; `mda` no usa modelo |

Cada guía tiene al final la tabla completa de demos, su coste y el estado de la prueba. Los programas **se omiten solos con un mensaje** cuando falta una clave, un recurso o un servidor.

### 4.6 Si quieres seguir el repositorio oficial del curso

Todo esto es del curso original (no hace falta para los ejemplos de esta carpeta):

```bash
# uv: gestor de paquetes y entornos de Python  (https://docs.astral.sh/uv/)
curl -LsSf https://astral.sh/uv/install.sh | sh        # macOS / Linux / WSL
brew install uv                                        # macOS con Homebrew
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"   # Windows (si no usas WSL)

git clone --depth 1 https://github.com/langchain-ai/lca-deepagents.git
cd lca-deepagents/python
cp .env.example .env          # rellena ANTHROPIC_API_KEY, LANGSMITH_API_KEY, LANGSMITH_TRACING, LANGSMITH_PROJECT…
uv sync
uv run python env_utils.py    # muestra cada clave enmascarada; «<not set>» = falta
```

- Si estás **fuera de EE. UU.**, descomenta el *endpoint* regional de LangSmith del `.env.example` (estás en España → el de **UE**).
- El curso incluye un **tutor para agentes de código**: `npx skills add langchain-ai/lca-tutors/lca-deepagents` (desde `lca-deepagents/`) y se invoca con `/lca-deepagents`.
- **TypeScript (opcional):** mismo repositorio, carpeta `typescript/`; se usa `pnpm install` y `pnpm tsx ./ruta/script.ts`; los imports relativos llevan extensión `.js`. Esta carpeta es solo Python.

| Síntoma (repositorio oficial) | Solución |
|---|---|
| `ModuleNotFoundError: No module named 'dotenv'` | Ejecuta con `uv run python …` o activa el entorno |
| `Failed to spawn` / `Project directory does not exist` | Ejecuta desde `lca-deepagents/python` |
| Errores de trazado de LangSmith | Revisa `LANGSMITH_TRACING` y la clave, o pon `LANGSMITH_TRACING=false` |

---

## 5. Notas que conviene recordar

- **Idioma:** prompts, preguntas y salidas de los ejemplos están en **español de España**. Los *nombres* de funciones, tools, subagentes y archivos se mantienen en inglés (son identificadores técnicos).
- **Qué se probó y qué no:** los ejemplos se ejecutaron con un **modelo simulado** y, donde aplica, con servidores locales reales (`langgraph dev`, MCP por stdio, `mda build` / `mda dev`). **No** se probaron con claves reales, ni los sandboxes de LangSmith, ni `mda deploy`, Slack o Context Hub. Cada guía lo detalla.
- **Betas:** el intérprete `langchain-quickjs`, el modo `fork`, los subagentes asíncronos y **Managed Deep Agents** están en beta: la API puede cambiar entre versiones. Versiones probadas: `deepagents 0.7.32`, `langgraph 1.2.18`, `langgraph-cli 0.4.40`, `managed-deepagents 0.8.3`.
- **Orden recomendado de los cursos:** esta colección sugiere ver el curso 7 después de otros; consulta [`../ORDEN-Y-RESUMEN-DE-CURSOS.md`](../ORDEN-Y-RESUMEN-DE-CURSOS.md).
- **Tus ejemplos:** [`mis-ejemplos/07-Ejemplos-propios-en-espanol-con-DeepSeek.md`](mis-ejemplos/07-Ejemplos-propios-en-espanol-con-DeepSeek.md) se conserva tal cual. Parece escrito por un asistente con tu configuración de DeepSeek y **no está probado**; cubre temas parecidos a los ejemplos finales, así que decide tú si lo conservas, lo actualizas o lo descartas.

---

## 6. Problemas frecuentes

| Síntoma | Causa probable | Solución |
|---|---|---|
| `ModuleNotFoundError` | Entorno no activado o dependencias sin instalar | Activa el entorno y `pip install -r requirements.txt` |
| No puedo activar el `.venv` desde WSL | Es un entorno de Windows | Crea uno de Linux (4.1) |
| `AuthenticationError` / 401 o «no API key» | Clave vacía, comentada con `#`, con el texto de la plantilla o conflicto con el sistema | `python verificar_entorno.py` |
| Una demo «se omite» | Falta la clave, `Chinook.db`, Tavily o el servidor | Rellena el `.env` o revisa el aviso que imprime |
| `eval` / intérprete falla | `langchain-quickjs` sin instalar o sin probar en tu Python | `pip install langchain-quickjs`; usa Python 3.13 |
| El puerto 2024 está ocupado (Módulo 5) | Otro `langgraph dev` en marcha | Ciérralo o define `M5_PUERTO_PRINCIPAL` / `GLOBAL_PUERTO` |
| `mda` no se encuentra (Módulo 6) | `managed-deepagents` sin instalar en el entorno activo | `pip install managed-deepagents==0.8.3` |
| Un sandbox queda activo y se factura | Una demo se interrumpió | Revisa tu cuenta de LangSmith; el Módulo 5 trae el comando `detener-sandboxes` |
| Salen caracteres raros en la consola | Windows sin UTF-8 | Los ejemplos ya fuerzan UTF-8 en la salida |
| El modelo ignora tools o da vueltas | Modelo pequeño o local | Usa un modelo más capaz (4.3) |

---

## 7. Lista de comprobación

- [ ] WSL con un entorno virtual de **Linux** activado (4.1) y `pip install -r requirements.txt` sin errores
- [ ] `.env` de la raíz con `ANTHROPIC_API_KEY` sin comentar (u otro proveedor y `models.py` cambiado)
- [ ] `python verificar_entorno.py` sin errores (❌)
- [ ] Vídeos de bienvenida y de preparación vistos en la plataforma
- [ ] (Opcional) `TAVILY_API_KEY` para los boletines · LangSmith para trazas · cuenta con acceso a sandboxes y MDA

**Siguiente:** [Módulo 1 · Construyendo un Deep Agent](01-Modulo-1-Construyendo-un-Deep-Agent/01-Modulo-1-Construyendo-un-Deep-Agent-ESTUDIO.md).

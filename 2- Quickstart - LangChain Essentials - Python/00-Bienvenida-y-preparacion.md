# 🎓 Quickstart - LangChain Essentials (Python) · Bienvenida y preparación

> Curso: **Quickstart - LangChain Essentials - Python** (LangChain Academy, LangChain v1). Un único módulo con **9 laboratorios (L1–L9)** sobre una base de datos de ejemplo: agente SQL, mensajes, *streaming*, herramientas, MCP, memoria, salida estructurada, *prompt* dinámico y *human-in-the-loop*.
> Esta carpeta es tu **material de estudio y consulta en español de España**: una guía práctica del módulo y un ejemplo final ejecutable (que, al ser un solo módulo, hace también de «ejemplo global»).
> Fuentes: páginas «Getting Set Up», «Local Models» y «Forum & Slack» del curso, repositorio público `langchain-ai/lca-langchainV1-essentials` (README, `pyproject.toml`, `example.env`, `sql_db.py`, `studio/`) y transcripciones oficiales de los vídeos. El vídeo «Getting Started» **no tiene transcripción**: míralo en la plataforma.

**Leyenda:** 🎓 concepto · 💻 código · ⚠️ trampa · 📌 resumen · 📁 carpeta/archivo

---

## 1. Mapa de la carpeta

```
2- Quickstart - LangChain Essentials - Python/
│
├── 00-Bienvenida-y-preparacion.md      ← estás aquí (índice + puesta en marcha)
├── requirements.txt                    ← dependencias (pip install -r requirements.txt)
├── .env.example                        ← plantilla de claves (referencia; tu .env real está en la raíz)
├── verificar_entorno.py                ← comprueba Python, paquetes, claves y recursos
├── sql_db.py                           ← módulo auxiliar OFICIAL del curso (SQLDatabase mínima)
│
├── 01-Modulo-1-LangChain-Essentials/
│   ├── 01-Modulo-1-LangChain-Essentials-ESTUDIO.md   ← guía práctica de L1–L9
│   └── 01-Modulo-1-Ejemplo-Final.py                  ← ejemplo propio: analista SQL de Chinook
│                                                       (hace también de ejemplo global: N = 1)
│
├── resources/   ← Chinook.db (copia de la del curso 1)
│
└── _archivo/    ← material conservado, fuera del camino
    ├── transcripciones-originales/   ← el documento original del módulo, con las transcripciones completas
    ├── redundantes/                  ← resumen (90), código recopilado (91) y la bienvenida anterior
    └── hashes-originales-SHA256.txt  ← huellas de los originales, para comprobar que están intactos
```

📌 **Regla de oro:** las rutas de `resources/` y de `sql_db.py` cuelgan de la **carpeta raíz del curso**. El ejemplo final las calcula desde su propia ubicación, así que puedes lanzarlo **desde cualquier carpeta**. Los fragmentos sueltos de la guía (`sqlite:///resources/Chinook.db`, `from sql_db import SQLDatabase`) asumen que ejecutas desde la raíz.

---

## 2. Cómo estudiar (orden recomendado)

| Paso | Qué hacer | Archivo |
|---|---|---|
| 1 | Prepara el entorno (sección 4) | este documento |
| 2 | Ve los vídeos «Getting Started» e «Introducción» en la plataforma | plataforma |
| 3 | Estudia las lecciones: teoría → código → lectura del resultado → tabla de conceptos | `01-Modulo-1-LangChain-Essentials-ESTUDIO.md` |
| 4 | Ejecuta y modifica el ejemplo final (demo a demo) | `01-Modulo-1-Ejemplo-Final.py` |
| Consulta | Dudas puntuales mientras programas | chuleta, tabla de trampas y checklist al final de la guía |
| Fuente | Texto íntegro de las transcripciones | `_archivo/transcripciones-originales/` |

### Mapa del curso

| Lección | Notebook | Tema | Idea central |
|---|---|---|---|
| L1 | `L1_fast_agent.ipynb` | Fast Agent | `create_agent` + herramienta SQL + Studio |
| L2 | `L2_messages.ipynb` | Modelos y mensajes | Sistema / Humano / IA / Herramienta |
| L3 | `L3_streaming.ipynb` | Streaming | `values`, `messages`, `custom` |
| L4 | `L4_tools.ipynb` | Herramientas | La descripción decide si se usa |
| L5 | `L5_tools_with_mcp.ipynb` | Herramientas con MCP | Servidor MCP de hora; `ainvoke` |
| L6 | `L6_memory.ipynb` | Memoria | `InMemorySaver` + `thread_id` |
| L7 | `L7_structuredOutput.ipynb` | Salida estructurada | `response_format` |
| L8 | `L8_dynamic.ipynb` | Prompt dinámico | `@dynamic_prompt` |
| L9 | `L9_HITL.ipynb` | Human-in-the-loop | `HumanInTheLoopMiddleware` |

Las lecciones 2–7 son los bloques básicos; la 8 y la 9 son la **personalización con middleware**.

<details>
<summary>Orden real de lecciones en la plataforma</summary>

- Páginas de preparación: Getting Set Up · Local Models · Forum & Slack · vídeo Getting Started
- Introducción del curso (vídeo)
- L1 Fast Agent · L2 Modelos y mensajes · L3 Streaming · L4 Herramientas · L5 Herramientas con MCP · L6 Memoria · L7 Salida estructurada · L8 Prompt dinámico · L9 Human-in-the-loop
- Conclusión (vídeo)
</details>

---

## 3. Qué necesitas

| Requisito | Detalle |
|---|---|
| **Python** | `>=3.11, <3.14` (`pyproject.toml` del curso). ⚠️ Tu entorno compartido usa **3.14**: ver 4.1 |
| **Cuenta de OpenAI** | Obligatoria: todos los laboratorios usan modelos de OpenAI (`gpt-5-nano`, `gpt-5-mini`, `gpt-5`). El curso avisa: con otro modelo puedes obtener resultados inesperados |
| **`uv`** (incluye `uvx`) | Solo la Lección 5: lanza el servidor MCP de hora con `uvx mcp-server-time`. Si no lo tienes, el ejemplo final usa un servidor MCP propio |
| Opcional · LangSmith | Trazas y Studio (L1 y L4). Nivel gratuito suficiente |
| Opcional · Anthropic | El curso cita `ANTHROPIC_API_KEY` como alternativa a OpenAI |
| Opcional · DeepSeek | Tu configuración preferida: ver sección 5 |
| Navegador y `git` | Chrome recomendado; `git` solo si quieres clonar el repositorio del curso |

⚠️ **No hace falta Node.js.** La guía de preparación anterior decía «Node.js + `npx`» para la Lección 5, pero el notebook actual lanza el servidor de hora con `uvx` (el README del repositorio lo confirma: «uv (incluye `uvx`, requerido por el notebook 5)»).

---

## 4. Puesta en marcha

### 4.1 Entorno virtual (compartido en la raíz de `LangChainAcademy`)

📁 Esta carpeta cuelga de `LangChainAcademy/`, que ya tiene un **entorno virtual compartido** (`LangChainAcademy/.venv`, Python 3.14 en Windows) y un **`.env` compartido** para todos los cursos. **No hace falta crear otros**: actívalo y completa lo que falte.

```powershell
# Desde la carpeta de este curso, en PowerShell (Windows)
..\.venv\Scripts\Activate.ps1          # en CMD: ..\.venv\Scripts\activate.bat

# Instala/actualiza lo que necesita este curso
pip install -r requirements.txt
```
```bash
# Linux / macOS / WSL
source ../.venv/bin/activate
pip install -r requirements.txt
```

⚠️ **Versión de Python.** El curso declara `>=3.11, <3.14`; tu entorno usa **3.14**. Los paquetes principales instalan en 3.14 (en tu `.venv` están `langchain 1.4.7`, `langgraph 1.2.16`, `langchain-mcp-adapters 0.3.2` y `mcp 1.30.0`), pero **este curso no lo he probado en 3.14**: mis pruebas se hicieron con Python 3.13 (`langchain 1.4.7`, `langchain-core 1.7.0`, `langgraph 1.2.17`, `mcp 1.30.0`). Si algún paquete diera problemas de compatibilidad, crea un entorno aparte con Python 3.13 (`py -3.13 -m venv .venv313`), sin tocar el compartido.

💻 Si quisieras un entorno **solo para este curso**: `python -m venv .venv` dentro de esta carpeta y el mismo `pip install -r requirements.txt`.

💻 **Flujo original del curso (solo referencia)**: el repositorio oficial se usa con `uv`, que además instala la versión de Python correcta. Tú no lo necesitas si trabajas con esta carpeta y el entorno compartido, pero es lo que explica la página «Getting Set Up»:

```bash
# Descargar el repositorio del curso y entrar en su carpeta python/
git clone https://github.com/langchain-ai/lca-langchainV1-essentials.git
cd ./lca-langchainV1-essentials/python

cp example.env .env      # crea el .env y edítalo con tus claves
uv sync                  # crea el entorno virtual e instala las dependencias
uv run jupyter lab       # o activa el entorno: source .venv/bin/activate (Windows: .venv\Scripts\activate)
```

### 4.2 Claves (`.env`)

Las claves viven en **un único `.env`** en la raíz de `LangChainAcademy/` (ya lo tienes; está ignorado por git). El ejemplo final llama a `load_dotenv()`, que busca el `.env` **hacia arriba** desde la ubicación del propio script, así que lo encuentra desde cualquier subcarpeta.

Para este curso necesitas, como mínimo:

```dotenv
OPENAI_API_KEY=...        # obligatoria

# Opcionales
LANGSMITH_API_KEY=...     # trazas y Studio
LANGSMITH_TRACING=true    # actívalo solo si hay clave válida
LANGSMITH_PROJECT=lc-essentials
```

📁 `.env.example` (en esta carpeta) es solo una **plantilla de referencia** con las variables del curso; úsala únicamente si montas el entorno desde cero. La configuración general de todos los cursos (claves, regiones de LangSmith, DeepSeek…) está en [`../Configuracion-inicial-de-entornos.md`](../Configuracion-inicial-de-entornos.md).

### 4.3 Comprobar los recursos

Deben existir (el verificador lo comprueba):

| Archivo | Lo usan |
|---|---|
| `sql_db.py` | Todas las demos de SQL (L1, L6, L8, L9) |
| `resources/Chinook.db` | La base de datos de esas mismas demos. Es una copia de la del curso 1, **idéntica byte a byte** (mismo SHA-256) a la del repositorio (`python/Chinook.db`) y a la de la URL oficial |

Si falta `Chinook.db`, las demos que la necesitan **se omiten solas** (no fallan). Si necesitas descargarla de nuevo, el propio código del curso la enlaza: <https://storage.googleapis.com/benchmarks-artifacts/chinook/Chinook.db>.

### 4.4 Verificar el entorno

```bash
python verificar_entorno.py
```

El script (sin gastar tokens) comprueba:

- ✅ Versión de Python (`>=3.11, <3.14`) y entorno virtual activo
- ✅ Paquetes obligatorios instalados (y avisa de los opcionales que falten)
- ✅ `.env` encontrado y clave obligatoria rellena (nunca imprime su valor)
- ✅ Conflictos entre variables del sistema y las del `.env`
- ✅ `sql_db.py`, `Chinook.db` y, para la Lección 5, `uvx`

Termina con código 0 si no hay errores. Los ⚠️ son avisos y no impiden trabajar.

### 4.5 Ejecutar el ejemplo final

```bash
python 01-Modulo-1-LangChain-Essentials/01-Modulo-1-Ejemplo-Final.py lista          # muestra las demos
python 01-Modulo-1-LangChain-Essentials/01-Modulo-1-Ejemplo-Final.py sql            # Lección 1
python 01-Modulo-1-LangChain-Essentials/01-Modulo-1-Ejemplo-Final.py mcp-local      # Lección 5 sin uvx
python 01-Modulo-1-LangChain-Essentials/01-Modulo-1-Ejemplo-Final.py                # todas las demos
```

| Demo | Lección | Coste / tiempo (estimación cualitativa, no medida) | Notas |
|---|---|---|---|
| `sql` | 1 | Bajo | 2 preguntas, o la tuya con `--pregunta` |
| `mensajes` | 2 | Bajo | 4 invocaciones |
| `streaming` | 3 | Bajo | `values`, `messages` y `custom` |
| `herramientas` | 4 | Bajo | 3 preguntas a la calculadora |
| `mcp` / `mcp-local` | 5 | Bajo | `mcp` usa `uvx` (descarga el servidor la primera vez); `mcp-local` usa el servidor propio |
| `memoria` | 6 | Medio | 4 preguntas con consultas SQL |
| `estructurada` | 7 | Bajo | `TypedDict` y Pydantic |
| `dinamico` | 8 | Bajo-medio | `is_employee` falso y verdadero |
| `hitl` | 9 | Bajo-medio | Rechazo y aprobación automáticos |

---

## 5. Notas que conviene recordar

- **Idioma:** *prompts*, descripciones de *tools*, preguntas y salidas de los ejemplos están en **español de España**. Los *nombres* de funciones, tools y campos se mantienen en inglés (son identificadores técnicos). Los datos de `Chinook.db` (géneros, artistas, canciones) están en inglés; el agente los traduce al responder.
- **`sql_db.py`, no `langchain-community`:** los vídeos hablan de la «abstracción de base de datos SQL de LangChain Community», pero `langchain-community` está en retirada (importarlo ya da un `DeprecationWarning`). Los notebooks actuales usan `sql_db.py`, un módulo auxiliar del repositorio que depende solo de SQLAlchemy. Aquí tienes ese mismo módulo (licencia MIT), con la misma lógica y comentarios en español.
- **Claves del sistema vs. `.env`:** `load_dotenv()` **no sobrescribe** variables que ya existan en el sistema. Si una clave del sistema es distinta, gana la del sistema (el verificador te avisa).
- **LangSmith:** si activas `LANGSMITH_TRACING=true`, necesitas un `LANGSMITH_API_KEY` válido. Si tu cuenta está en la instancia europea, añade `LANGSMITH_ENDPOINT=https://eu.api.smith.langchain.com`. No es obligatorio para el curso.
- **Otros proveedores / DeepSeek:** el curso está escrito con OpenAI, pero puedes cambiar de modelo (README: «asegúrate de añadir la clave y modificar el código»). Para tu configuración habitual, en la constante `MODELO` del ejemplo final: `init_chat_model("deepseek:deepseek-chat", timeout=60, max_retries=2)` (requiere `pip install langchain-deepseek` y `DEEPSEEK_API_KEY`). Sugerencia **(no del curso, sin probar con claves reales)**: la salida estructurada (L7) y las llamadas a herramientas forzadas pueden comportarse distinto con DeepSeek, y los evaluadores de LangSmith no cambian con tu `.env`.
- **Variante con modelos locales (Ollama):** el repositorio incluye también una carpeta `python_local` cuyos notebooks usan el modelo `gpt-oss` con Ollama (requiere GPU Nvidia/AMD o Apple silicon). Si solo usas Ollama, `OPENAI_API_KEY` no es necesaria. **No está adaptada en esta carpeta.**

  ```bash
  ollama pull gpt-oss        # descarga el modelo
  ollama run gpt-oss         # lo prueba en la terminal
  ollama ps                  # comprueba que está cargado
  cd ./lca-langchainV1-essentials/python_local
  ```
- **Studio (opcional):** en el repositorio, `studio/` contiene `langgraph.json` y `sql_agent2.py`; se lanza así:

  ```bash
  cp .env ./studio/.         # copia el .env a la carpeta studio
  cd studio
  uv run langgraph dev       # o, con el entorno activado: langgraph dev
  ```

  Requiere `langgraph-cli[inmem]` (ya en `requirements.txt`) y una clave de LangSmith. En esta carpeta no se ha creado `studio/`: ver la Lección 1.7 de la guía.
- **Foro y soporte:** la comunidad de Slack no es soporte oficial; los clientes pueden escribir a `support@langchain.dev`.
- **Windows y MCP por stdio:** el ejemplo final ya fija el `ProactorEventLoop` de asyncio. En Jupyter, además, los notebooks redirigen `sys.stderr`; en un script no hace falta.

### Dependencias principales (versiones mínimas del `pyproject.toml` del curso)

`langgraph>=1.0.0`, `langchain>=1.3.10`, `langchain-core>=1.4.0`, `langchain-openai>=1.1.14`, `langchain-anthropic>=1.4.6` (opcional), `sqlalchemy>=2.0`, `langgraph-cli[inmem]>=0.4.0` y `langchain-mcp-adapters`. Solo para los notebooks originales: `jupyter`. El ejemplo final añade `python-dotenv` y `mcp<2` (el curso fija `mcp<2` para `mcp-server-time`).

---

## 6. Problemas frecuentes

| Síntoma | Causa probable | Solución |
|---|---|---|
| `ModuleNotFoundError` | Entorno no activado o dependencias sin instalar | Activa `.venv` y `pip install -r requirements.txt` |
| `ModuleNotFoundError: sql_db` | Ejecutas un fragmento desde otra carpeta | Hazlo desde la raíz del curso, donde está `sql_db.py` |
| `AuthenticationError` / 401 | Clave vacía, con el texto de la plantilla o conflicto con una variable del sistema | `python verificar_entorno.py` |
| Una demo «se omite» | Falta `resources/Chinook.db` | Cópiala a `resources/` (ver 4.3) |
| `uvx` no encontrado (L5) | `uv` no instalado | Instala `uv` (<https://docs.astral.sh/uv/>) o usa `mcp-local` |
| Solo 2 herramientas MCP (el vídeo dice 5) | El notebook actual usa el servidor de Python, el vídeo el de npm | Es normal: ver Lección 5 de la guía |
| `NotImplementedError` con una tool MCP | Usaste `invoke` en vez de `ainvoke` | Las tools MCP son asíncronas |
| El seguimiento no se entiende (L6) | Falta `checkpointer` o cambió el `thread_id` | Mismo `thread_id` en todas las llamadas |
| Falla al reanudar una aprobación humana (L9) | Falta `context=` (o `thread_id`) en `Command(resume=…)` | Pásalos en cada invocación |
| `DeprecationWarning` de `langchain_community` | Importas `SQLDatabase` de `langchain_community` | Usa `from sql_db import SQLDatabase` |

---

## 7. Lista de comprobación

- [ ] Entorno virtual compartido activado (`..\.venv`)
- [ ] `pip install -r requirements.txt` sin errores
- [ ] `.env` de la raíz con `OPENAI_API_KEY`
- [ ] `python verificar_entorno.py` sin errores (❌)
- [ ] `sql_db.py` y `resources/Chinook.db` presentes
- [ ] Vídeos de bienvenida vistos en la plataforma
- [ ] (Opcional) `uv`/`uvx` instalado para la Lección 5
- [ ] (Opcional) LangSmith configurado

**Siguiente:** [Módulo 1 · LangChain Essentials](01-Modulo-1-LangChain-Essentials/01-Modulo-1-LangChain-Essentials-ESTUDIO.md).

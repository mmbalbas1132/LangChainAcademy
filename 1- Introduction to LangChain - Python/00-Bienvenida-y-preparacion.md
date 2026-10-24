# 🎓 Introduction to LangChain - Python · Bienvenida y preparación

> Curso: **Introduction to LangChain - Python** (LangChain Academy, curso «foundation», LangChain v1).
> Esta carpeta es tu **material de estudio y consulta en español de España**: guías prácticas por módulo, un ejemplo final por módulo y un ejemplo global que reúne los tres.
> Fuentes: página «Getting Set Up (Text)» de la plataforma, repositorio público `langchain-ai/lca-lc-foundations` y transcripciones oficiales de los vídeos. Los vídeos «Course Overview», «Getting Set Up (Video)», las introducciones de módulo y la «Conclusion» **no tienen transcripción**: míralos en la plataforma.

**Leyenda:** 🎓 concepto · 💻 código · ⚠️ trampa · 📌 resumen · 📁 carpeta/archivo

---

## 1. Mapa de la carpeta

```
1- Introduction to LangChain - Python/
│
├── 00-Bienvenida-y-preparacion.md      ← estás aquí (índice + puesta en marcha)
├── requirements.txt                    ← dependencias (pip install -r requirements.txt)
├── .env.example                        ← plantilla de claves (cópiala como .env)
├── verificar_entorno.py                ← comprueba Python, paquetes, claves y recursos
│
├── 01-Modulo-1-Create-Agent/
│   ├── 01-Modulo-1-Create-Agent-ESTUDIO.md     ← guía práctica del módulo 1
│   └── 01-Modulo-1-Ejemplo-Final.py            ← ejemplo propio: Chef personal
├── 02-Modulo-2-Agente-Avanzado/
│   ├── 02-Modulo-2-Agente-Avanzado-ESTUDIO.md  ← guía práctica del módulo 2
│   └── 02-Modulo-2-Ejemplo-Final.py            ← ejemplo propio: coordinador de bodas
├── 03-Modulo-3-Agente-para-Produccion/
│   ├── 03-Modulo-3-Agente-para-Produccion-ESTUDIO.md
│   └── 03-Modulo-3-Ejemplo-Final.py            ← ejemplo propio: asistente de correo
├── 04-Ejemplo-Global/
│   ├── Ejemplo-Global-Modulos-1-2-3.md         ← explicación del ejemplo global
│   └── Ejemplo-Global-Modulos-1-2-3.py         ← concierge de bodas con TODO el curso
│
├── resources/   ← Chinook.db · acmecorp-employee-handbook.pdf · 2.1_mcp_server.py · moon.png
├── img/         ← tu foto de ingredientes para la demo multimodal
│
└── _archivo/    ← material conservado, fuera del camino
    ├── transcripciones-originales/   ← los 3 documentos originales con las transcripciones completas
    ├── mis-scripts/                  ← tus scripts: personal_chef.py y Servidor_viajes_Kiwi.py
    └── redundantes/                  ← resumen y recopilación de código (ya cubiertos por las guías)
```

📌 **Regla de oro:** las rutas de `resources/` e `img/` cuelgan de la **carpeta raíz**. Los ejemplos finales las calculan desde su propia ubicación, así que puedes lanzarlos **desde cualquier carpeta**. Los fragmentos sueltos de las guías (`resources/moon.png`…) asumen que ejecutas desde la raíz.

---

## 2. Cómo estudiar (orden recomendado)

| Paso | Qué hacer | Archivo |
|---|---|---|
| 1 | Prepara el entorno (sección 4) | este documento |
| 2 | Estudia el módulo: teoría → código → tabla de conceptos | `0X-…-ESTUDIO.md` |
| 3 | Ejecuta y modifica el ejemplo final del módulo | `0X-…-Ejemplo-Final.py` |
| 4 | Repite con los módulos 2 y 3 (cada uno asume el anterior) | |
| 5 | Cierra con el ejemplo global: es la prueba de que lo has integrado | `04-Ejemplo-Global/` |
| Consulta | Dudas puntuales mientras programas | *cheat sheet*, tabla de trampas y checklist al final de cada guía |
| Fuente | Texto íntegro de las transcripciones | `_archivo/transcripciones-originales/` |

### Mapa del curso

| Módulo | Tema | Proyecto del curso | Guía |
|---|---|---|---|
| 1 | Create Agent: modelos, herramientas, memoria a corto plazo, mensajes multimodales | Personal Chef | `01-Modulo-1-Create-Agent/` |
| 2 | Agente avanzado: MCP, contexto y estado, sistemas multiagente (+ bonus RAG y SQL) | Wedding Planner | `02-Modulo-2-Agente-Avanzado/` |
| 3 | Producción: middleware, conversaciones largas, Human-in-the-Loop, agentes dinámicos | Email Assistant (+ bonus Agent Chat UI) | `03-Modulo-3-Agente-para-Produccion/` |

<details>
<summary>Orden real de lecciones en la plataforma</summary>

- Course Overview (vídeo, 3 min) · Getting Set Up (Text) · Getting Set Up (Video, 4 min) · Module 0 Resources · Course Transcripts (descarga)
- **Módulo 1:** Introduction · Resources · L1 Foundational Models · L2 Tools · L3 Short-Term Memory · L4 Multimodal Messages · L5 Personal Chef (Project) · Feedback Survey
- **Módulo 2:** Introduction · Resources · L1 Model Context Protocol (MCP) · L2 Context and State · L3 Multi-Agent Systems · L4 Wedding Planner (Project) · Feedback Survey
- **Módulo 3:** Introduction · Resources · L1 What is Middleware? · L2 Managing Long Conversations · L3 Human In The Loop · L4 Dynamic Agents · L5 Email Assistant (Project) · L6 Agent Chat UI (Bonus) · Feedback Survey
- Conclusion (vídeo)
</details>

---

## 3. Qué necesitas

| Requisito | Detalle |
|---|---|
| **Python** | `>=3.12, <3.14` según el curso (tu entorno compartido usa 3.14; ver 4.1) |
| **Cuenta de OpenAI** | De pago, aunque el coste del curso es pequeño. Modelo principal: **`gpt-5-nano`** (muy barato) |
| **Cuenta de Tavily** | Búsqueda web, con nivel gratuito → `TAVILY_API_KEY` |
| Opcional · Anthropic / Google | Solo se usan una vez en el Módulo 1 (L1) y como «modelo grande» opcional del ejemplo global |
| Opcional · LangSmith | Trazas y Studio. Nivel gratuito (hasta 5.000 trazas al mes, según el vídeo del Módulo 1) |
| `uv` (opcional) | Gestor alternativo a `pip`. El curso lo usa también en el Módulo 2 (L1) para lanzar el servidor MCP de hora con `uvx` |
| Navegador y `git` | Chrome recomendado; `git` solo si quieres clonar el repositorio del curso |

⚠️ Tienes claves de todos los proveedores, pero recuerda que el **ejemplo global y el coordinador del Módulo 2 hacen llamadas reales** (OpenAI, Tavily y el servidor MCP público de Kiwi) y pueden tardar varios minutos.

---

## 4. Puesta en marcha (5 pasos)

### 4.1 Entorno virtual (compartido en la raíz de `LangChainAcademy`)

📁 Esta carpeta cuelga de `LangChainAcademy/`, que ya tiene un **entorno virtual compartido** (`LangChainAcademy/.venv`, Python 3.14 en Windows) y un **`.env` compartido** para todos los cursos. **No hace falta crear otros**: actívalo y completa lo que falte.

```powershell
# Desde la carpeta de este curso, en PowerShell (Windows)
..\.venv\Scripts\Activate.ps1          # en CMD: ..\.venv\Scripts\activate.bat

# Instala/actualiza lo que necesita este curso (añade p. ej. langchain-community, pypdf…)
pip install -r requirements.txt
```
```bash
# Linux / macOS / WSL
source ../.venv/bin/activate
pip install -r requirements.txt
```

⚠️ El curso declara Python `>=3.12, <3.14`. Tu entorno usa 3.14: `langchain 1.4.x` y el resto de paquetes principales instalan en él, pero si algún paquete diera problemas de compatibilidad, crea un entorno con Python 3.13 (`py -3.13 -m venv .venv313`).

💻 Si quisieras un entorno **solo para este curso**: `python -m venv .venv` dentro de esta carpeta y el mismo `pip install -r requirements.txt`. Alternativa con `uv`: `uv venv` y `uv pip install -r requirements.txt`.

### 4.2 Claves (`.env`)

Las claves viven en **un único `.env`** en la raíz de `LangChainAcademy/` (ya lo tienes; está ignorado por git). Todos los ejemplos llaman a `load_dotenv()`, que busca el `.env` **hacia arriba** desde la ubicación del propio script, así que lo encuentran desde cualquier subcarpeta.

Para este curso necesitas, como mínimo:

```dotenv
OPENAI_API_KEY=...        # obligatoria
TAVILY_API_KEY=...        # obligatoria (búsqueda web)

# Opcionales
ANTHROPIC_API_KEY=...     # modelo «grande» del ejemplo global (si falta, se usa el estándar)
GOOGLE_API_KEY=...        # solo Módulo 1, Lección 1
LANGSMITH_API_KEY=...     # trazas
LANGSMITH_TRACING=true    # actívalo solo si hay clave válida
```

📁 `.env.example` (en esta carpeta) es solo una **plantilla de referencia** con las variables del curso; úsala únicamente si montas el entorno desde cero (cópiala como `.env`). La configuración general de todos los cursos (claves, regiones de LangSmith, DeepSeek…) está en [`../Configuracion-inicial-de-entornos.md`](../Configuracion-inicial-de-entornos.md).

### 4.3 Comprobar los recursos

Deben existir (el verificador lo comprueba):

| Archivo | Lo usan |
|---|---|
| `resources/Chinook.db` | SQL del Módulo 2 y 3, playlist del ejemplo global |
| `resources/acmecorp-employee-handbook.pdf` | Bonus RAG del Módulo 2 y del ejemplo global |
| `resources/2.1_mcp_server.py` | Servidor MCP del curso (Módulo 2, L1) |
| `resources/moon.png` | Ejemplos multimodales del Módulo 1 |
| `img/IMG_20261022_121441.jpg` | Demo con imagen del ejemplo final del Módulo 1 |

Si falta alguno, la demo correspondiente **se omite sola** (no falla). Los recursos oficiales están en el repositorio `langchain-ai/lca-lc-foundations`.

### 4.4 Verificar el entorno

```bash
python verificar_entorno.py
```

El script (sin gastar tokens) comprueba:

- ✅ Versión de Python (`>=3.12, <3.14`) y entorno virtual activo
- ✅ Paquetes obligatorios instalados (y avisa de los opcionales que falten)
- ✅ `.env` encontrado y claves obligatorias rellenas (nunca imprime su valor)
- ✅ Conflictos entre variables del sistema y las del `.env`
- ✅ Recursos de `resources/` e `img/`

Termina con código 0 si no hay errores. Los ⚠️ son avisos y no impiden trabajar.

### 4.5 Ejecutar los ejemplos

```bash
python 01-Modulo-1-Create-Agent/01-Modulo-1-Ejemplo-Final.py
python 02-Modulo-2-Agente-Avanzado/02-Modulo-2-Ejemplo-Final.py --solo-local   # rápido y barato
python 03-Modulo-3-Agente-para-Produccion/03-Modulo-3-Ejemplo-Final.py asistente
python 04-Ejemplo-Global/Ejemplo-Global-Modulos-1-2-3.py                         # lista las demos
python 04-Ejemplo-Global/Ejemplo-Global-Modulos-1-2-3.py concierge               # la pieza central
```

| Ejemplo | Coste / tiempo aproximado | Notas |
|---|---|---|
| Módulo 1 | Bajo, segundos | La demo con imagen usa `img/…jpg` o la ruta que pases como argumento |
| Módulo 2 `--solo-local` | Bajo | Servidor MCP propio por stdio, sin internet de terceros |
| Módulo 2 completo | Medio, **varios minutos** | Kiwi (MCP público) + Tavily + SQL + RAG |
| Módulo 3 | Bajo | `asistente`, `resumen`, `recorte`, `hitl` |
| Global `concierge` | Medio, **varios minutos** | Todo a la vez, con aprobación humana |

---

## 5. Notas que conviene recordar

- **Idioma:** prompts, descripciones de tools, preguntas y salidas de los ejemplos están en **español de España**. Los *nombres* de funciones, tools y campos de estado se mantienen en inglés (son identificadores técnicos). El PDF del manual y los géneros de `Chinook.db` están en inglés; el agente traduce al responder.
- **Claves del sistema vs. `.env`:** `load_dotenv()` **no sobrescribe** variables que ya existan en el sistema. Si una clave del sistema es distinta, gana la del sistema (el verificador te avisa).
- **LangSmith:** si activas `LANGSMITH_TRACING=true`, necesitas un `LANGSMITH_API_KEY` válido. No es obligatorio para el curso.
- **Otros proveedores:** puedes cambiar de modelo con `init_chat_model`, poniendo su clave en el `.env`; según el curso, algunos ejemplos exigirán pequeños cambios de código.
- **Windows y MCP por stdio:** los ejemplos ya incluyen el arreglo del `ProactorEventLoop`.
- **Studio (opcional):** `langgraph dev` desde la carpeta que contenga el `langgraph.json` (Módulo 1 y 3). Requiere `langgraph-cli[inmem]` (ya en `requirements.txt`). Studio exige `wrap_model_call` **asíncronos**: ver Módulo 3, lección 5.5.

### Dependencias principales (versiones mínimas del `pyproject.toml` del curso)

`langchain>=1.3.10`, `langchain-openai>=1.1.14`, `langchain-anthropic>=1.4.6`, `langchain-google-genai>=3.1.0`, `langchain-community>=0.4.1`, `langchain-mcp-adapters>=0.1.13`, `langgraph>=1.0.3`, `langgraph-cli>=0.4.9`, `langsmith>=0.8.18`, `tavily-python>=0.7.13`, `pypdf>=6.13.3`, `langchain-text-splitters>=1.1.2`, `mcp>=1.21.1,<2`, `python-dotenv>=1.2.0`. Solo para los notebooks originales: `jupyterlab`, `ipywidgets`, `sounddevice`, `scipy`.

---

## 6. Problemas frecuentes

| Síntoma | Causa probable | Solución |
|---|---|---|
| `ModuleNotFoundError` | Entorno no activado o dependencias sin instalar | Activa `.venv` y `pip install -r requirements.txt` |
| `AuthenticationError` / 401 | Clave vacía, con el texto de la plantilla o conflicto con una variable del sistema | `python verificar_entorno.py` |
| Una demo «se omite» | Falta un archivo de `resources/` o `img/` | Colócalo en la carpeta raíz indicada |
| `NotImplementedError` con middleware | `wrap_model_call` síncrono con `ainvoke` (o asíncrono con `invoke`) | Usa el mismo modo en ambos |
| Falla al reanudar una aprobación humana | Falta `context=` en `Command(resume=…)` | Pásalo en cada invocación |
| Kiwi tarda o falla | Servicio externo | El interceptor reintenta; si persiste, repite más tarde |

---

## 7. Lista de comprobación

- [ ] Entorno virtual compartido activado (`..\.venv`)
- [ ] `pip install -r requirements.txt` sin errores
- [ ] `.env` de la raíz con `OPENAI_API_KEY` y `TAVILY_API_KEY`
- [ ] `python verificar_entorno.py` sin errores (❌)
- [ ] `Chinook.db` y el PDF en `resources/`
- [ ] Vídeos de bienvenida y de setup vistos en la plataforma
- [ ] (Opcional) LangSmith configurado

**Siguiente:** [Módulo 1 · Create Agent](01-Modulo-1-Create-Agent/01-Modulo-1-Create-Agent-ESTUDIO.md).

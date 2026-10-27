# 🎓 Introduction to LangGraph - Python · Bienvenida y preparación

> Curso: **Introduction to LangGraph - Python** (LangChain Academy), seis módulos sobre cómo construir agentes controlables con LangGraph.
> Esta carpeta es tu **material de estudio y consulta en español de España**: guías prácticas por módulo, un ejemplo final por módulo y un ejemplo global que reúne los seis.
> Fuentes: página del curso, texto «Getting Set Up», vídeo guía de preparación (transcripción oficial traducida) y repositorio público `langchain-ai/langchain-academy`. El vídeo «Course Overview», las introducciones de módulo y algunas lecciones **no tienen transcripción**: míralos en la plataforma.

**Leyenda:** 🎓 concepto · 💻 código · ⚠️ trampa · 📌 resumen · 📁 carpeta/archivo

---

## 1. Mapa de la carpeta

```
4- Introduction to LangGraph - Python/
│
├── 00-Bienvenida-y-preparacion.md      ← estás aquí (índice + puesta en marcha)
├── requirements.txt                    ← dependencias (pip install -r requirements.txt)
├── .env.example                        ← plantilla de claves (cópiala como .env)
├── verificar_entorno.py                ← comprueba Python, paquetes, claves y herramientas
│
├── 01-Modulo-1-Introduccion/
│   ├── 01-Modulo-1-Introduccion-ESTUDIO.md          ← guía práctica del módulo 1
│   └── 01-Modulo-1-Ejemplo-Final.py                 ← ejemplo propio: asistente de presupuestos
├── 02-Modulo-2-Estado-y-Memoria/
│   ├── 02-Modulo-2-Estado-y-Memoria-ESTUDIO.md
│   └── 02-Modulo-2-Ejemplo-Final.py                 ← ejemplo propio: tutor de estudio
├── 03-Modulo-3-UX-y-Human-in-the-Loop/
│   ├── 03-Modulo-3-UX-y-Human-in-the-Loop-ESTUDIO.md
│   └── 03-Modulo-3-Ejemplo-Final.py                 ← ejemplo propio: agente aritmético con aprobación
├── 04-Modulo-4-Construyendo-tu-Asistente/
│   ├── 04-Modulo-4-Construyendo-tu-Asistente-ESTUDIO.md
│   └── 04-Modulo-4-Ejemplo-Final.py                 ← ejemplo propio: asistente de investigación multiagente
├── 05-Modulo-5-Memoria-a-Largo-Plazo/
│   ├── 05-Modulo-5-Memoria-a-Largo-Plazo-ESTUDIO.md
│   └── 05-Modulo-5-Ejemplo-Final.py                 ← ejemplo propio: task_mAIstro
├── 06-Modulo-6-Despliegue/
│   ├── 06-Modulo-6-Despliegue-ESTUDIO.md
│   └── 06-Modulo-6-Ejemplo-Final.py                 ← ejemplo propio: despliegue de task_mAIstro
├── 07-Ejemplo-Global/
│   ├── Ejemplo-Global-Modulos-1-a-6.md              ← explicación del ejemplo global
│   └── Ejemplo-Global-Modulos-1-a-6.py              ← asistente con TODO el curso
│
└── _archivo/    ← material conservado, fuera del camino
    ├── transcripciones-originales/   ← los 6 documentos originales con las transcripciones completas
    ├── redundantes/                  ← resumen, recopilación de código y bienvenida anterior (ya cubiertos)
    └── hashes-originales-SHA256.txt  ← huellas de los originales (para comprobar que no se tocaron)
```

📌 **Regla de oro:** los ejemplos finales no dependen de ninguna otra carpeta y se pueden lanzar **desde cualquier carpeta**. Los fragmentos sueltos de las guías asumen que ejecutas desde la carpeta raíz del curso. Este curso **no usa** `resources/` ni `img/`.

---

## 2. Cómo estudiar (orden recomendado)

| Paso | Qué hacer | Archivo |
|---|---|---|
| 1 | Prepara el entorno (sección 4) | este documento |
| 2 | Estudia el módulo: teoría → código → tabla de conceptos | `0X-…-ESTUDIO.md` |
| 3 | Ejecuta y modifica el ejemplo final del módulo | `0X-…-Ejemplo-Final.py` |
| 4 | Repite con los módulos siguientes (cada uno asume los anteriores) | |
| 5 | Cierra con el ejemplo global: es la prueba de que lo has integrado | `07-Ejemplo-Global/` |
| Consulta | Dudas puntuales mientras programas | chuleta, tabla de trampas y checklist al final de cada guía |
| Fuente | Texto íntegro de las transcripciones | `_archivo/transcripciones-originales/` |

### Mapa del curso

| Módulo | Tema | Guía |
|---|---|---|
| 0 | Bienvenida y lo básico (modelos de chat, mensajes, búsqueda) | este documento, sección 4.6 |
| 1 | Introducción: motivación, grafos simples, Studio, cadena, router, agente ReAct, memoria | [`01-Modulo-1-Introduccion/`](01-Modulo-1-Introduccion/01-Modulo-1-Introduccion-ESTUDIO.md) |
| 2 | Estado y memoria: esquemas, reductores, filtrar mensajes, resumen, memoria externa | [`02-Modulo-2-Estado-y-Memoria/`](02-Modulo-2-Estado-y-Memoria/02-Modulo-2-Estado-y-Memoria-ESTUDIO.md) |
| 3 | UX y *human-in-the-loop*: *streaming*, *breakpoints*, editar el estado, *time travel* | [`03-Modulo-3-UX-y-Human-in-the-Loop/`](03-Modulo-3-UX-y-Human-in-the-Loop/03-Modulo-3-UX-y-Human-in-the-Loop-ESTUDIO.md) |
| 4 | Construyendo tu asistente: paralelización, subgrafos, *map-reduce* | [`04-Modulo-4-Construyendo-tu-Asistente/`](04-Modulo-4-Construyendo-tu-Asistente/04-Modulo-4-Construyendo-tu-Asistente-ESTUDIO.md) |
| 5 | Memoria a largo plazo: *Store*, perfil y colección, Trustcall, task_mAIstro | [`05-Modulo-5-Memoria-a-Largo-Plazo/`](05-Modulo-5-Memoria-a-Largo-Plazo/05-Modulo-5-Memoria-a-Largo-Plazo-ESTUDIO.md) |
| 6 | Despliegue: servidor, SDK, *double texting*, *assistants* | [`06-Modulo-6-Despliegue/`](06-Modulo-6-Despliegue/06-Modulo-6-Despliegue-ESTUDIO.md) |

<details>
<summary>Orden de lecciones en cada módulo</summary>

- **Módulo 1:** Motivación · Simple Graph · LangSmith Studio · Chain · Router · Agent · Agent with Memory · Introducción al despliegue (opcional)
- **Módulo 2:** State Schema · State Reducers · Multiple Schemas · Trim and Filter Messages · Chatbot con resumen · Chatbot con memoria externa
- **Módulo 3:** Streaming · Breakpoints · Editar el estado y feedback humano · Dynamic Breakpoints · Time Travel
- **Módulo 4:** Parallelization · Sub-graphs · Map-reduce · Research Assistant
- **Módulo 5:** Memoria a corto vs. largo plazo · LangGraph Store · Memory Schema + Profile · Memory Schema + Collection · Agente con memoria
- **Módulo 6:** Conceptos de despliegue · Creación de un despliegue · Conexión a un despliegue · Double texting · Assistants

(Los títulos exactos de las lecciones están en el índice de cada guía.)
</details>

---

## 3. Qué necesitas

| Requisito | Detalle |
|---|---|
| **Python** | 3.11, 3.12 o 3.13 según el curso («>3.11 y <3.14»). ⚠️ Tu entorno compartido usa 3.14: ver 4.1 |
| **Cuenta de OpenAI** | De pago (el curso no tiene capa gratuita; se pueden usar otros modelos). Modelo del curso: **`gpt-4o`** |
| **Cuenta de Tavily** | Solo **Módulo 4** (búsqueda web), con nivel gratuito → `TAVILY_API_KEY`. Wikipedia no necesita clave |
| Opcional · LangSmith | Trazas y Studio; gratuito. Para ver las trazas, `LANGSMITH_API_KEY` |
| **Docker** | Solo **Módulo 6**, para `langgraph build` y `docker compose` (Docker Desktop en Windows). Sin Docker se pueden seguir las lecciones 3 a 5 con `langgraph dev` (la Lección 2 es la que construye la imagen) |
| Navegador y `git` | Studio se abre en el navegador; `git` solo si quieres clonar el repositorio del curso |

⚠️ Los ejemplos que usan el modelo hacen **llamadas reales** y cuestan algo (poco). Las guías indican qué demos no necesitan modelo.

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

⚠️ **Python 3.14 frente a lo que pide el curso.** El curso pide Python 3.11, 3.12 o 3.13, y tu entorno compartido usa 3.14. En este trabajo **las pruebas se hicieron con Python 3.13**; `trustcall` (Módulo 5) y los paquetes del Módulo 4 (`langchain-tavily`, `wikipedia`) **no se han probado en 3.14**. Además, 📘 la documentación de la CLI de LangGraph indica que `python_version` en `langgraph.json` admite 3.11, 3.12 o 3.13, así que **la imagen de despliegue del Módulo 6 no puede usar 3.14**.

💻 **Alternativa recomendada si algo no instala o no funciona** (no se ha creado; hazlo tú si la necesitas, **sin tocar el `.venv` compartido**):

```powershell
# Desde LangChainAcademy\ (necesita tener Python 3.13 instalado)
py -3.13 -m venv .venv313
.venv313\Scripts\Activate.ps1
pip install -r "4- Introduction to LangGraph - Python\requirements.txt"
```

Con `uv`: `uv venv --python 3.13 .venv313` y `uv pip install -r requirements.txt`. Si prefieres un entorno solo para este curso: `python -m venv .venv` dentro de esta carpeta (con un Python 3.13).

### 4.2 Claves (`.env`)

Las claves viven en **un único `.env`** en la raíz de `LangChainAcademy/` (ya lo tienes; está ignorado por git). Todos los ejemplos llaman a `load_dotenv()`, que busca el `.env` **hacia arriba** desde la ubicación del propio script, así que lo encuentran desde cualquier subcarpeta.

Para este curso necesitas, como mínimo:

```dotenv
OPENAI_API_KEY=...        # obligatoria

# Solo Módulo 4
TAVILY_API_KEY=...

# Opcionales
LANGSMITH_API_KEY=...     # trazas
LANGSMITH_PROJECT=langchain-academy
LANGSMITH_TRACING=true    # actívalo solo si hay clave válida
```

📁 `.env.example` (en esta carpeta) es solo una **plantilla de referencia**; úsala únicamente si montas el entorno desde cero (cópiala como `.env`).

⚠️ **Nombre de la variable de trazas.** El texto oficial del curso escribe `LANGSMITH_TRACING_V2=true` (y `LANGSMITH_PROJECT="langchain-academy"`; para la instancia europea, `LANGSMITH_ENDPOINT=https://eu.api.smith.langchain.com`). Los demás cursos de esta colección usan `LANGSMITH_TRACING=true`. No se ha comprobado cuál de las dos admite tu versión de LangSmith: `verificar_entorno.py` acepta ambas.

La configuración general de todos los cursos (claves, regiones de LangSmith, DeepSeek…) está en [`../Configuracion-inicial-de-entornos.md`](../Configuracion-inicial-de-entornos.md).

### 4.3 Verificar el entorno

```bash
python verificar_entorno.py
```

El script (sin gastar tokens) comprueba:

- ✅ Versión de Python (3.11 a 3.13) y entorno virtual activo
- ✅ Paquetes obligatorios, los de cada módulo y los opcionales (avisa de los que falten)
- ✅ `.env` encontrado y `OPENAI_API_KEY` rellena (nunca imprime su valor)
- ✅ Conflictos entre variables del sistema y las del `.env`
- ✅ Que están en el `PATH` `langgraph` y `docker` (opcionales)

Termina con código 0 si no hay errores. Los ⚠️ son avisos y no impiden trabajar.

### 4.4 Ejecutar los ejemplos

```bash
python 01-Modulo-1-Introduccion/01-Modulo-1-Ejemplo-Final.py                # demos baratas
python 02-Modulo-2-Estado-y-Memoria/02-Modulo-2-Ejemplo-Final.py esquemas reductores   # sin modelo
python 03-Modulo-3-UX-y-Human-in-the-Loop/03-Modulo-3-Ejemplo-Final.py streaming dinamico
python 04-Modulo-4-Construyendo-tu-Asistente/04-Modulo-4-Ejemplo-Final.py paralelo subgrafos
python 05-Modulo-5-Memoria-a-Largo-Plazo/05-Modulo-5-Ejemplo-Final.py      # solo la demo «store» (sin modelo)
python 06-Modulo-6-Despliegue/06-Modulo-6-Ejemplo-Final.py                 # imprime los ficheros del despliegue
python 07-Ejemplo-Global/Ejemplo-Global-Modulos-1-a-6.py mapa              # dibuja los grafos (sin clave)
```

Cada guía tiene al final la tabla completa de demos y su uso. Los programas **se omiten solos con un mensaje** cuando falta una clave o un servidor.

### 4.5 Studio y el servidor local (opcional)

🎓 LangGraph Studio es el entorno visual para ver, ejecutar y depurar grafos. Funciona levantando un **servidor de desarrollo local** con `langgraph dev` desde la carpeta que contiene un `langgraph.json`. Desde que se grabaron los vídeos, Studio se puede ejecutar en Mac, Windows o Linux **sin Docker**.

| Qué | Dónde |
|---|---|
| Servidor local | `http://127.0.0.1:2024` (documentación de la API en `/docs`) |
| Interfaz de Studio | `https://smith.langchain.com/studio/?baseUrl=http://127.0.0.1:2024` |

El curso trae una carpeta `studio` por módulo, cada una con su `.env`. Para el OpenAI del curso hacía:

```bash
for i in {1..5}; do
  cp module-$i/studio/.env.example module-$i/studio/.env
  echo "OPENAI_API_KEY=\"$OPENAI_API_KEY\"" > module-$i/studio/.env
done
echo "TAVILY_API_KEY=\"$TAVILY_API_KEY\"" >> module-4/studio/.env
```

📌 **En esta colección no se hace así:** los ejemplos finales dejan los grafos listos para servir y cada guía propone un `langgraph.json` que apunta al `.env` compartido (`"env": "../../.env"`; es una suposición nuestra para esta estructura de carpetas). Mira la Lección 3 del módulo 1, «Archivos de Studio» al final de las guías de los módulos 3, 4 y 5, y «Archivos del despliegue» en la del módulo 6.

⚠️ `langgraph dev` crea una carpeta `.langgraph_api/` allí donde lo ejecutes. Hazlo en una carpeta de pruebas y bórrala al terminar. Studio **no funciona en Google Colab**.

### 4.6 Módulo 0: lo básico (el notebook `basics`)

🎓 El módulo 0 repasa los componentes de los que depende todo el curso (el vídeo de preparación lo explica así):

- **Modelos de chat:** reciben una secuencia de mensajes y devuelven mensajes. LangChain no aloja modelos: usa integraciones de terceros. El curso usa `ChatOpenAI` por defecto. Parámetros estándar: `model` (nombre) y `temperature` (más baja = más determinista; el ponente suele usar 0).
- **Interfaz común:** `invoke` (respuesta completa) y `stream` (fragmentos), iguales para todos los modelos de chat. Con otros proveedores el código suele valer, pero puede haber diferencias en llamada a herramientas, salidas estructuradas u orden de mensajes: **si quieres que todo funcione sin más, usa OpenAI**.
- **Mensajes:** tienen un rol (quién habla) y `content`. Pasar una cadena al modelo equivale a un `HumanMessage` (atajo).
- **Búsqueda:** el curso usa **Tavily** (optimizado para LLM, con nivel gratuito) en dos lecciones del módulo 4, y Wikipedia (gratuita). Puedes sustituirlas por otras herramientas.

💻 **El notebook como script** (sin `%pip` ni `getpass`: las claves vienen del `.env`; el curso también crea un segundo modelo, `gpt-3.5-turbo-0125`, solo para mostrar que la interfaz es la misma, y aquí se omite):

```python
from dotenv import load_dotenv
from langchain_core.messages import HumanMessage
from langchain_openai import ChatOpenAI
from langchain_tavily import TavilySearch  # actualizado en la v1 de LangChain

load_dotenv()  # lee OPENAI_API_KEY (y TAVILY_API_KEY) del .env

gpt4o_chat = ChatOpenAI(model="gpt-4o", temperature=0)

# Un mensaje, una lista de mensajes e invocar el modelo con ella
msg = HumanMessage(content="Hola, mundo", name="Lance")
messages = [msg]
print(gpt4o_chat.invoke(messages))

# Atajo: una cadena (LangChain crea el HumanMessage)
print(gpt4o_chat.invoke("hola, mundo"))

# Búsqueda con Tavily (necesita TAVILY_API_KEY)
tavily_search = TavilySearch(max_results=3)
data = tavily_search.invoke({"query": "¿Qué es LangGraph?"})
search_docs = data.get("results", data)
print(search_docs)
```

> **Probado:** solo la sintaxis (el fragmento se analiza sin errores). No se ha ejecutado con claves reales de OpenAI ni de Tavily.

---

## 5. Notas que conviene recordar

- **Idioma:** prompts, preguntas y salidas de los ejemplos están en **español de España**. Los *nombres* de funciones, nodos, herramientas y campos de estado se mantienen en inglés (son identificadores técnicos).
- **Claves del sistema vs. `.env`:** `load_dotenv()` **no sobrescribe** variables que ya existan en el sistema. Si una clave del sistema es distinta, gana la del sistema (el verificador te avisa).
- **Otros proveedores:** el modelo de cada ejemplo se cambia en **una línea** (`MODELO = "openai:gpt-4o"`). DeepSeek aparece solo como comentario y **no está probado**.
- **Nombres antiguos:** el curso habla de *LangGraph Platform/Cloud*; hoy la documentación usa *LangSmith Deployment*. Las guías conservan el vocabulario del curso y avisan donde importa.
- **Soporte:** la comunidad de Slack no es soporte oficial; para clientes, `support@langchain.dev` (según el texto del curso).
- **Cuatro módulos, seis módulos:** el vídeo de preparación habla de «cuatro módulos» porque se grabó antes de que el curso creciera; el curso actual tiene seis.

---

## 6. Problemas frecuentes

| Síntoma | Causa probable | Solución |
|---|---|---|
| `ModuleNotFoundError` | Entorno no activado o dependencias sin instalar | Activa `.venv` y `pip install -r requirements.txt` |
| `AuthenticationError` / 401 | Clave vacía, con el texto de la plantilla o conflicto con una variable del sistema | `python verificar_entorno.py` |
| Una demo «se omite» | Falta la clave del modelo o el servidor no está en marcha | Rellena el `.env` o lanza `langgraph dev` |
| No instala `trustcall` o falla en 3.14 | Paquete no probado en 3.14 | Usa el entorno con Python 3.13 (4.1) |
| `langgraph dev` no encuentra el grafo | Falta `langgraph.json` en la carpeta o la ruta `archivo:variable` es incorrecta | Ejecútalo donde esté el `langgraph.json` (ver la guía del módulo) |
| El puerto 2024 está ocupado | Otro servidor en marcha | `langgraph dev` elige otro y lo avisa: pásalo a las demos como URL |
| `docker` no se encuentra (Módulo 6) | Docker sin instalar o sin abrir | Instala/abre Docker Desktop, o sigue con `langgraph dev` |
| Salen caracteres raros en la consola | Windows sin UTF-8 | Los ejemplos ya fuerzan UTF-8 en la salida |

---

## 7. Lista de comprobación

- [ ] Entorno virtual activado (`..\.venv`, o `.venv313` con Python 3.13 si algo falla)
- [ ] `pip install -r requirements.txt` sin errores
- [ ] `.env` de la raíz con `OPENAI_API_KEY` (y `TAVILY_API_KEY` para el módulo 4)
- [ ] `python verificar_entorno.py` sin errores (❌)
- [ ] Vídeos de bienvenida y de preparación vistos en la plataforma
- [ ] (Opcional) `langgraph dev` y Studio funcionando · Docker para el módulo 6 · LangSmith configurado

**Siguiente:** [Módulo 1 · Introducción](01-Modulo-1-Introduccion/01-Modulo-1-Introduccion-ESTUDIO.md).

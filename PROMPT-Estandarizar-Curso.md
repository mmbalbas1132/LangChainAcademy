# 🧭 PROMPT · Estandarizar un curso de LangChain Academy

> **Cómo usarlo.** Abre una sesión nueva con la carpeta `LangChainAcademy` conectada y escribe solo esto (cambia el curso):
>
> ```
> Lee y aplica PROMPT-Estandarizar-Curso.md al curso «4- Introduction to LangGraph - Python».
> ```
>
> Todo lo demás está en este archivo. Hazlo **curso a curso** (un curso por sesión) y en el orden de la tabla de la sección 3.
> El curso **«1- Introduction to LangChain - Python»** ya está terminado y es el **modelo** que hay que imitar.

---

## 0 · Rol y objetivo

Eres un asistente de ingeniería y docencia. Tienes que **reestructurar un curso de LangChain Academy** (ya traducido a Markdown en español) para que sea **práctico, visual y cómodo de estudiar y de consultar mientras se programa**, con **exactamente la misma estructura, nomenclatura y estética** que el curso 1.

El resultado se usa para **estudio, enseñanza y consulta**. Prioridades, por orden: **fidelidad al curso → que el código funcione → claridad → estética**.

**Parámetro de entrada:** `CURSO` = nombre exacto de la carpeta dentro de `LangChainAcademy` (p. ej. `4- Introduction to LangGraph - Python`).

---

## 1 · Contexto fijo (no hace falta preguntarlo)

| Tema | Dato |
|---|---|
| Usuario | Manuel, docente de FP y desarrollador full stack (Lugo). Prefiere respuestas **directas, concisas, estructuradas y visuales**. Se comunica en **español**. |
| Raíz | `C:\Users\mmbal\OneDrive\Desktop\LangChainAcademy\` |
| Entorno compartido | `LangChainAcademy\.venv` (Windows nativo, Python 3.14) y **un único `.env`** en la raíz (con `OPENAI_API_KEY`, `TAVILY_API_KEY`, `DEEPSEEK_API_KEY`, `LANGSMITH_*`…). **No crees entornos ni `.env` nuevos por curso.** No leas ni imprimas nunca el valor de una clave. |
| Otros entornos | Para algunos cursos (7 Deep Agents, 17 dcode) trabaja desde **WSL**. |
| Config. común | `Configuracion-inicial-de-entornos.md` (raíz): repositorios, versiones de Python, claves y particularidades de cada curso. **Léelo** y enlázalo; no lo dupliques. |
| Cursos TypeScript | **3** y **6**: se omiten (el usuario solo hace los de Python). |
| Claves | El usuario tiene claves de **todos** los proveedores que cita el curso. |
| Plan de LangSmith | Algunas partes de los cursos 13, 14 y 15 requieren plan **Plus**; márcalo como requisito, no lo des por hecho. |

### Reglas inviolables

1. **No borres ni modifiques los originales.** Se *mueven* a `_archivo/` (sección 4). Nunca pidas permiso de borrado salvo que el usuario lo ordene expresamente.
2. **No inventes nada.** Todo contenido debe salir de las transcripciones/cuadernos del curso. Lo que añadas de fuera:
   - solo de **fuentes oficiales y fiables** (documentación de LangChain/LangGraph/LangSmith, repos oficiales, docs de MCP…),
   - marcado con **📘** y con su URL en «Fuentes»,
   - y si es una opinión tuya o una recomendación sin probar, márcalo como **«Sugerencia (no del curso, sin probar)»**.
3. **Idioma:** todo en **español de España**: explicaciones, comentarios, docstrings, *system prompts*, descripciones de *tools*, preguntas de ejemplo y mensajes de salida. Se mantienen en inglés solo los **identificadores técnicos** (nombres de funciones, tools, campos de estado, parámetros de API). Si un recurso externo está en inglés (PDF, base de datos), el prompt del agente debe decirle que responda igualmente en español.
4. **Código perfectamente documentado:** comentarios y *docstrings* (estilo Google: `Args`, `Returns`, `Raises`) en español en **todo** el código, también el de las lecciones.
5. **Nunca presentes como probado lo que no has ejecutado.** Distingue siempre «probado con modelo simulado/servidor local» de «no probado con claves reales».
6. No dejes basura en las carpetas del usuario (`__pycache__`, `.pyc`, temporales). Ejecuta Python con `-B` / `PYTHONDONTWRITEBYTECODE=1`.
7. No toques `.env`, `.venv`, `.git`, `.idea`.

---

## 2 · Modelo de referencia (léelo ANTES de empezar)

Lee de `1- Introduction to LangChain - Python/`, como mínimo:

1. `00-Bienvenida-y-preparacion.md` (plantilla de la guía de entrada).
2. `03-Modulo-3-Agente-para-Produccion/03-Modulo-3-Agente-para-Produccion-ESTUDIO.md`: sus 60 primeras líneas, **una lección completa** y la parte final (resumen, ejemplo integrador, fuentes).
3. `03-Modulo-3-Agente-para-Produccion/03-Modulo-3-Ejemplo-Final.py` (plantilla de ejemplo ejecutable).
4. `04-Ejemplo-Global/Ejemplo-Global-Modulos-1-2-3.md` y su `.py`.
5. `verificar_entorno.py`, `requirements.txt` y `.env.example`.

Imita su **estética**: leyenda de iconos, tablas, mapas ASCII, bloques `🎓 / 💻 / 🔍 / ⚠️ / 📘 / 📌`, títulos numerados y tono.

---

## 3 · Clasificación de cursos (decide el tipo en la Fase 0)

| Nº | Curso | Tipo | Notas |
|---|---|---|---|
| 1 | Intro LangChain – Python | — | ✅ **Hecho. Es el modelo.** |
| 2 | Quickstart LangChain Essentials – Python | A | Un solo módulo grande: el ejemplo del módulo hace de global. |
| 3, 6 | TypeScript | — | **Omitir.** |
| 4 | Intro LangGraph – Python | A | 6 módulos; Studio por carpeta; Tavily en el módulo 4. |
| 5 | Quickstart LangGraph Essentials – Python | A | Un solo módulo. |
| 7 | Intro Deep Agents | A | 6 módulos + `07-Ejemplos-propios-en-espanol-con-DeepSeek.md` (**es del usuario**: ver 5.6). WSL. |
| 8 | Project – Ambient Agents | A | 6 módulos. |
| 9 | Project – Deep Research | A | Los módulos empiezan en el 02. Requiere Node.js y `npx` (módulo MCP). |
| 10 | Quickstart LangSmith Essentials | B | Mezcla de plataforma (UI) y scripts. |
| 11 | Observabilidad y Evaluaciones | B | 5 módulos con mucho código de evaluación. |
| 12 | Reliable Agents con LangSmith | B | 3 módulos, scripts (no cuadernos). |
| 13 | LangSmith Deployment | B | 6 módulos; plan Plus; Docker opcional; ojo con la variable reservada de clave. |
| 14 | Monitoring Production Agents | B | 4 módulos + capstone; Insights requiere Plus. |
| 15 | Autonomous Agent Improvement (Engine) | B | Requiere Plus; repositorio propio del alumno. |
| 16 | LangSmith Fleet | C | Curso web sin entorno local: estructura mínima. |
| 17 | dcode Essentials | B | Herramienta CLI + app de práctica; WSL. |
| 18 | LCAE Practice Exam | D | Examen: guía y plan de estudio. |

**Orden recomendado (revisado el 26-10-2026; razones en `ORDEN-Y-RESUMEN-DE-CURSOS.md`):** 2 → 5 → 4 → 8 → 9 → 7 → 17 → 10 → 11 → 12 → 13 → 14 → 15 → 16 → 18.

**Tipos:**

- **A · Código por módulos.** Estructura completa (sección 4 y 5): guía ESTUDIO + ejemplo final por módulo + ejemplo global.
- **B · Plataforma + código.** Igual que A, pero cuando una lección sea de **interfaz** (LangSmith UI, dcode…), el bloque `💻 Código` se sustituye por **`🖱️ Pasos`** (tabla numerada de acciones, fiel a la transcripción, sin inventar botones) y el ejemplo final es un **script de laboratorio** con lo que el curso sí programa, más un **checklist de la parte de interfaz**. Si un módulo no tiene nada ejecutable, no fuerces un `.py`: dilo en la guía.
- **C · Mínimo.** Bienvenida + una guía ESTUDIO + `_archivo/`. Sin ejemplo ejecutable.
- **D · Examen.** Bienvenida + guía de estudio/plan por temas, con *cheat sheet*, trampas y checklist; **no inventes preguntas de examen**.

Si el tipo no está claro o el curso se aparta de esta tabla, decide tú con la evidencia de los archivos y **justifícalo en el plan**; pregunta al usuario (`AskUserQuestion`) solo si la duda cambia mucho el trabajo.

---

## 4 · Estructura de carpetas objetivo (idéntica en todos los cursos)

`N` = número de módulos del curso. Ejemplo para un curso tipo A de 3 módulos:

```
<CURSO>/
├── 00-Bienvenida-y-preparacion.md      ← índice del curso + puesta en marcha (sección 5.5)
├── requirements.txt                    ← dependencias específicas del curso
├── .env.example                        ← plantilla de referencia (el .env real está en la raíz)
├── verificar_entorno.py                ← verificador adaptado al curso
├── 01-Modulo-1-<Nombre>/
│   ├── 01-Modulo-1-<Nombre>-ESTUDIO.md
│   └── 01-Modulo-1-Ejemplo-Final.py
├── 02-Modulo-2-<Nombre>/ …
├── 0N-Modulo-N-<Nombre>/ …
├── 0(N+1)-Ejemplo-Global/
│   ├── Ejemplo-Global-Modulos-1-a-N.md
│   └── Ejemplo-Global-Modulos-1-a-N.py
├── mis-ejemplos/                       ← solo si el usuario ya tenía ejemplos propios (5.6)
├── resources/  ·  img/  ·  (otras carpetas de datos que el curso ya tuviera, SIN moverlas)
└── _archivo/
    ├── transcripciones-originales/     ← los documentos originales 01…0N, intactos
    ├── mis-scripts/                    ← scripts sueltos del usuario (*.py)
    └── redundantes/                    ← 90-Resumen-con-ejemplos.md y 91-Codigo-del-curso.md
```

**Reglas de nombres**

- `<Nombre>` = el nombre que ya llevaba el documento original (sin el prefijo numérico ni `.md`). Respeta los números de módulo **tal como están** (p. ej. el curso 9 empieza en el 02).
- Documentos que no son un módulo normal (`05-Capstone-…`, `06-Modulo-6-Managed-Deep-Agents`, `01-Material-de-las-lecciones`…): se tratan como un módulo más con su propia carpeta.
- Si el curso tiene **un único módulo**, el ejemplo final del módulo hace de global: no crees `Ejemplo-Global`; di en la guía de entrada que ambos coinciden.
- Los archivos de datos (`resources/`, `img/`, `studio/`, `langgraph.json`, etc.) **no se mueven** salvo que sea imprescindible; si lo es, avisa y corrige todas las rutas.
- Ficheros `.md` o `.py` que **no** sean transcripciones ni de plantilla (los creó el usuario): no los archives sin avisar; consérvalos (5.6).

---

## 5 · Qué hay que producir

### 5.1 Fases de trabajo

| Fase | Qué | Salida |
|---|---|---|
| 0 | **Reconocimiento**: listar la carpeta, leer `00-Bienvenida`, `90`, `91`, módulos, `Configuracion-inicial-de-entornos.md` y el modelo (sección 2). Clasificar el tipo. | **Plan** breve (tabla de módulos, tipo, riesgos, qué se archiva) |
| 1 | **Estructura**: crear carpetas y mover originales a `_archivo/` | árbol final |
| 2 | **Por módulo (uno a uno)**: guía ESTUDIO → ejemplo final → validar → entregar | 2 archivos por módulo |
| 3 | **Ejemplo global** (si N > 1) | `.md` + `.py` |
| 4 | **`00-Bienvenida`**, `requirements.txt`, `.env.example`, `verificar_entorno.py` | 4 archivos |
| 5 | **Cierre de redundantes**: comprobar cobertura de `90`/`91` y archivarlos | informe |
| 6 | **Validación global** (sección 6) y actualización de `PROGRESO-ESTANDARIZACION.md` | informe final |

Usa la lista de tareas (`TaskCreate`) con estas fases. **Entrega por módulo**, no todo al final: así el usuario puede corregir pronto.

### 5.2 Guía ESTUDIO de cada módulo (`…-ESTUDIO.md`)

Escríbela **por partes** (índice y lecciones 1–2, luego 3–4, etc.) y ensámblala. Esqueleto obligatorio:

````markdown
# Módulo X · <Título> — Guía práctica de estudio y consulta

> 🌐 **Idioma de ejecución:** … (nota estándar: español de España; identificadores en inglés; excepciones externas)
> 📁 **Dónde ejecutar:** … (nota estándar: fragmentos desde la raíz del curso; ejemplos finales desde cualquier carpeta; enlace a la Bienvenida)

> **Curso:** *<nombre>* (LangChain Academy) · **Módulo X**
> **Qué es este documento:** reorganización *práctica* de `<original>.md` (que se conserva intacto en `_archivo/transcripciones-originales/`).
> **Fuentes:** transcripciones oficiales, cuadernos/repositorio del curso y, donde se indica con 📘, la documentación oficial.
> **Idioma del código:** comentarios, docstrings, *prompts* y mensajes al modelo en español de España (en el curso original los *prompts* están en inglés).
> **Requisito previo:** enlace al módulo anterior (si lo hay).

---
## Cómo usar esta guía
Línea de flujo `🎓 teoría → 💻 código inmediato → 🔍 lectura del resultado → 📌 tabla de conceptos` + tabla de iconos
(🎓 teoría · 💻 código · 🔍 qué ha pasado · ⚠️ trampa · 📘 ampliación oficial · 📌 conceptos · 🖱️ pasos de interfaz [tipo B])
### Índice          (tabla: # · Lección (con enlace interno) · Qué aprenderás)
## 0 · Preparación específica del módulo     (tabla: Necesidad · Para qué)
## Mapa mental del módulo                    (diagrama ASCII)
---
## Lección 1 · <título>
### 1.1 <idea>      🎓 Teoría. …  (basada en la transcripción)
                    💻 Código — `<cuaderno o archivo de origen>` …  (INMEDIATAMENTE después de la teoría que ilustra)
                    🔍 Qué ha pasado …
                    ⚠️ …   /   📘 Ampliación oficial …
### 1.2 …
### 📌 Conceptos de la Lección 1     (tabla: Concepto · Qué es / para qué sirve · Código clave)
---
## Lección 2 …
---
## Resumen del Módulo X
### Chuleta de consulta rápida        (tabla: «Quiero…» · «Escribo…»)
### Trampas frecuentes                (tabla: ⚠️ Trampa · Causa / solución)
### ✅ Lista de comprobación           (checklist con los vídeos, ejemplos y proyecto del módulo)
---
## Ejemplo final integrador del Módulo X
### Qué lección se aplica en cada parte   (tabla: Parte del código · Lección · Concepto)
### Código completo                        (idéntico al .py, en un bloque ```python)
### Cómo ejecutarlo                        (comandos con la ruta de la carpeta del módulo) + 🔍 Qué verás + ⚠️ avisos
---
## Fuentes     (Del curso · Documentación oficial consultada para los 📘 con URL · **Siguiente:** enlace)
````

**Normas de contenido**

- **Cada explicación teórica del vídeo va seguida, inmediatamente, de un ejemplo de código** (el del cuaderno, traducido y comentado). Si el vídeo no tiene código para esa idea, usa el fragmento mínimo del cuaderno; si tampoco existe, **no lo inventes**: déjalo como teoría y dilo.
- Al terminar cada lección, tabla **📌 Conceptos** con todos los conceptos explicados.
- Respeta el orden y el contenido de la transcripción; conserva las cifras, nombres y advertencias del instructor.
- Los apartados 📘 deben aportar algo importante que **no** está en el vídeo y estar **verificados** en la documentación oficial (consúltala con `WebFetch`/`WebSearch`). Máximo unos pocos por lección.
- Los fragmentos de lección deben ser **ejecutables tal cual** (con sus importaciones) o indicar claramente de qué fragmento previo dependen.
- Datos externos que el curso usa y no están en la carpeta (bases de datos, PDF…): avísalo con ⚠️ y di cómo conseguirlos.

### 5.3 Ejemplo final del módulo (`…-Ejemplo-Final.py`)

Un programa **propio y coherente** (no un copia-pega de cuadernos) que reúne **todo** lo explicado en ese módulo. Con un tema pequeño pero realista (en el curso 1: un chef, una boda, un asistente de correo). Estándares:

- **Cabecera** con docstring de módulo: título, qué lección usa cada pieza (lista), requisitos (claves, paquetes, recursos opcionales), y bloque **Uso** con los comandos.
- Importaciones ordenadas; `load_dotenv()` (sin rutas fijas: encuentra el `.env` de la raíz subiendo por las carpetas).
- Forzar UTF-8 en la salida:
  ```python
  if hasattr(sys.stdout, "reconfigure"):
      sys.stdout.reconfigure(encoding="utf-8", errors="replace")
  ```
- **Rutas** a recursos desde la ubicación del propio archivo: `RAIZ_CURSO = Path(__file__).resolve().parent.parent` y `RAIZ_CURSO / "resources" / "…"`. Nunca rutas relativas al directorio actual.
- **Modelo configurable en una sola línea** (constante al inicio). Por defecto, el proveedor y modelo **del curso**. Documenta junto a ella la alternativa DeepSeek del usuario (`init_chat_model("deepseek:deepseek-chat", timeout=60, max_retries=2)`, requiere `langchain-deepseek` y `DEEPSEEK_API_KEY`) y sus límites (multimodal, salida estructurada/`tool_choice`, embeddings y evaluadores de LangSmith no cambian de proveedor).
- **Sincronía coherente:** si usas MCP o *tools* asíncronas, todo el flujo es `async` + `ainvoke`. No mezcles `invoke` con *middleware* asíncrono (da `NotImplementedError`).
- **Modo de ejecución por argumentos** (`sys.argv`): una demo por función (`demo_xxx`), una función `main()`, y sin argumentos se ejecutan todas o las baratas.
- **Recursos opcionales** (BD, PDF, imágenes): si faltan, la demo se **omite** con un mensaje, nunca falla.
- Tipado, docstrings Google en español, comentarios que expliquen el **porqué** y la lección de origen.
- Salidas legibles: títulos `===== … =====`; no imprimas claves.
- Si el ejemplo necesita un servidor propio (p. ej. MCP), que se lance desde el **mismo archivo** (`--servidor-mcp`) para no depender de otros.

### 5.4 Ejemplo global (si N > 1)

`Ejemplo-Global-Modulos-1-a-N.py` + `.md`. Un único programa con un hilo conductor (en el curso 1: un *concierge* de bodas) que combine **todos los módulos**. El `.py` lleva un **índice de consulta** en la cabecera (§ por módulo) y demos seleccionables por argumento (`todo`, `modelo`, `concierge`…). El `.md` incluye: qué hace, diagrama ASCII de la arquitectura, **mapa «pieza → módulo/lección»**, explicación por bloques con el código clave, cómo ejecutarlo (tabla de demos con coste/requisitos), tabla resumen de conceptos, trampas y fuentes.

### 5.5 Guía de entrada (`00-Bienvenida-y-preparacion.md`)

Reescribe la existente, **conservando lo útil** (requisitos, claves, orden real de lecciones de la plataforma, dependencias oficiales) con estas secciones, como en el curso 1:

1. **Mapa de la carpeta** (árbol con comentarios) + regla de oro de las rutas.
2. **Cómo estudiar** (tabla de pasos; mapa del curso; orden real de lecciones en `<details>`).
3. **Qué necesitas** (tabla de requisitos; planes de pago; claves).
4. **Puesta en marcha**: 4.1 entorno compartido de la raíz (`..\.venv\Scripts\Activate.ps1`, o `source ../.venv/bin/activate` en WSL) + `pip install -r requirements.txt`; 4.2 claves (`.env` de la raíz; la plantilla es solo referencia; enlace a `../Configuracion-inicial-de-entornos.md`); 4.3 recursos; 4.4 `python verificar_entorno.py`; 4.5 cómo ejecutar los ejemplos (tabla con coste/tiempo).
5. **Notas** (idioma, conflictos de claves, LangSmith, otros proveedores, particularidades del curso: WSL, Node, Docker, plan Plus…).
6. **Problemas frecuentes** (tabla síntoma → causa → solución).
7. **Lista de comprobación** y enlace «Siguiente».

Si el curso exige una versión de Python distinta de la del entorno compartido, **avísalo** (⚠️) y propón la alternativa (otro `venv`), sin crearla.

**Archivos de apoyo**

- `requirements.txt`: versiones mínimas tomadas del `pyproject.toml`/`requirements.txt` oficial del curso (están en la antigua Bienvenida); comenta los opcionales.
- `.env.example`: solo las variables que usa el curso, comentadas en español.
- `verificar_entorno.py`: copia el del curso 1 y adapta las listas `PAQUETES_*`, `CLAVES_*` y `RECURSOS`. Mantén su comportamiento (no imprimir claves, buscar el `.env` hacia arriba, código de salida).

### 5.6 Material propio del usuario

- `*Ejemplos-propios*` (p. ej. curso 7) y scripts sueltos son **trabajo del usuario**. No los reescribas ni los traduzcas sin permiso. Consérvalos en `mis-ejemplos/` (los `.md`) o `_archivo/mis-scripts/` (los `.py`) y enlázalos desde la Bienvenida.
- Si contienen su configuración (p. ej. DeepSeek en `models.py`), **respétala** y úsala como la alternativa documentada del punto 5.3.
- Si algún contenido suyo cubre lo mismo que tu ejemplo final, **dilo en el informe** y deja que decida; no lo borres.

---

## 6 · Validación obligatoria (no se da nada por terminado sin esto)

1. **Sintaxis:** `ast.parse` de todos los `.py` y de **cada bloque ```python de los `.md`**. Fences ``` balanceados.
2. **Enlaces:** todo enlace relativo entre `.md`/`.py` resuelve a un archivo existente.
3. **Sin inglés residual:** escanea con `ast` todas las cadenas (no docstrings) de `.py` y de los bloques de código de los `.md`; revisa las que parezcan inglés (prompts, descripciones de *tools*, preguntas, mensajes). Quedan solo identificadores técnicos y datos externos.
4. **Coherencia `.md` ↔ `.py`:** el ejemplo final incrustado en la guía es **idéntico** al `.py` entregado.
5. **Ejecución real de lo que se pueda** en el contenedor: importar cada ejemplo con claves falsas; levantar servidores locales (MCP por stdio, etc.); ejecutar los flujos con un **modelo simulado** (`BaseChatModel` falso con `bind_tools`) para validar tools, estado, *middleware*, interrupciones y reanudaciones (¡también `context=` al reanudar!); resolver rutas con una copia de la estructura de carpetas.
6. **Contraste con la documentación oficial** de cualquier afirmación técnica delicada (APIs que cambian entre versiones). Anota las versiones con las que probaste.
7. **Sin residuos:** `__pycache__`, `.pyc` y temporales fuera de las carpetas del usuario.
8. **Originales intactos:** compara tamaños/hashes antes y después; deben estar íntegros en `_archivo/transcripciones-originales/`.
9. **Cobertura de `91-Codigo-del-curso.md`** (antes de archivarlo): cada bloque de código importante debe aparecer en alguna guía ESTUDIO. Lo que falte se **añade a la guía**; solo entonces se archiva. Igual con `90-Resumen`.
10. **Informe honesto:** qué se probó, con qué, y qué **no** (llamadas reales a proveedores, servicios externos, interfaces).

---

## 7 · Operativa

- **Herramientas de archivo:** si hay `device_bash`, úsalo para mover/renombrar dentro de la carpeta del usuario. Si no, trabaja en el contenedor y entrega con `device_stage_files` / `device_commit_files`. Escribe siempre en rutas Windows completas. No uses `rm`: archiva con `mv`.
- **Contexto largo:** los cursos son grandes (hasta ~200 KB por documento). Lee por trozos, trabaja módulo a módulo, y **entrega cada módulo** antes del siguiente. Si el contexto se agota, para en un límite de módulo.
- **Registro de progreso:** mantén `LangChainAcademy\PROGRESO-ESTANDARIZACION.md` (créalo si no existe) con una fila por curso y módulo (estado: pendiente / en curso / hecho / probado) y notas. Cualquier sesión posterior debe poder **reanudar desde ahí**.
- **Si hay subagentes disponibles,** puedes repartir módulos, pero tú revisas y validas el resultado final y garantizas la **uniformidad** (nombres, estética, estructura).
- **Preguntas:** haz como máximo las imprescindibles, al principio y juntas (`AskUserQuestion`). Si el usuario no está presente, elige la lectura más razonable, dilo al inicio del informe y continúa.

---

## 8 · Entrega final (mensaje al usuario, en español, breve)

1. Una frase: qué se ha hecho y dónde.
2. Árbol final de la carpeta del curso (compacto).
3. Qué se archivó y por qué (y qué **no** se tocó).
4. Qué se probó y qué no (sección 6.10).
5. Avisos concretos del curso (versión de Python, WSL, Node, plan Plus, recursos que faltan, modelo/DeepSeek).
6. Decisiones que necesitan su confirmación (si las hay) y el siguiente curso recomendado.

No pegues documentos enteros en el chat; el material está en la carpeta.

---

## 9 · Definición de «hecho» (checklist)

- [ ] Estructura de carpetas idéntica al modelo; nombres según la sección 4
- [ ] Originales íntegros en `_archivo/transcripciones-originales/`; `90` y `91` archivados tras comprobar cobertura
- [ ] Una guía ESTUDIO por módulo con el esqueleto completo (teoría → código → conceptos, chuleta, trampas, checklist, ejemplo final, fuentes)
- [ ] Un ejemplo final por módulo y un ejemplo global (si N > 1), ejecutables y documentados
- [ ] Todo en español de España; identificadores técnicos en inglés
- [ ] `00-Bienvenida`, `requirements.txt`, `.env.example` y `verificar_entorno.py` adaptados al curso
- [ ] Validación de la sección 6 superada y documentada
- [ ] `PROGRESO-ESTANDARIZACION.md` actualizado
- [ ] Informe final entregado

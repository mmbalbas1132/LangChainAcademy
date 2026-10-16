# Módulo 4 · Subagentes (Delegación, equipos de subagentes y subagentes dinámicos)

> Curso: **Introduction to Deep Agents** (LangChain Academy)
> Requisitos: Módulos 1–3 completados. Comandos desde `lca-deepagents/python` con `uv run`.
> Necesitas `TAVILY_API_KEY` (búsqueda web) para el laboratorio de la Lección 2 y el intérprete (`deepagents[quickjs]`, Python 3.11+) para la Lección 3.

## Índice y ruta de estudio

| # | Lección en la plataforma | Tipo | Laboratorios / entregables |
|---|---|---|---|
| 0 | Module 4: Introduction | Vídeo | — (solo vídeo) |
| 1 | Lesson 1: Delegation | Texto + vídeo | Quiz (4 preguntas) |
| 2 | Lesson 2: Building a Subagent Team | Texto + vídeo | Lab del boletín musical, quiz |
| 3 | Lesson 3: Dynamic Subagents | Texto + vídeo | Lab «Manuscrito corrupto», quiz, homework |
| 4 | Module 4 Feedback Survey | Encuesta | — |

> Los **subagentes asíncronos** (Lección 4) se ven en el **Módulo 5**.

---

## Lección 1 · Delegación

### Idea general
Los agentes de larga duración necesitan coordinación: sin un plan visible y trabajo aislado, el agente principal se desvía o satura su contexto.

| Capacidad | Herramienta | Problema que resuelve | Activación |
|---|---|---|---|
| **Planificación** | `write_todos` (lista de tareas) | Mantener al agente principal organizado | Opt-in: `TodoListMiddleware` |
| **Delegación** | Subagentes, vía la tool integrada `task` | Sacar trabajo especializado/pesado del contexto principal | Viene con Deep Agents |

**Clave:** la planificación **organiza** al agente principal; la delegación **mueve trabajo fuera de su contexto**.

### Planificación: la lista de tareas
- Un modelo capaz puede redactar un buen plan, pero le cuesta **cumplirlo** cuando la conversación crece. `write_todos` escribe el plan como lista estructurada y actualiza el estado de cada ítem.
- Sin `TodoListMiddleware` el modelo **no tiene** `write_todos` (si en una traza nunca aparece, suele faltar el middleware).

```python
from langchain.agents.middleware import TodoListMiddleware
from deepagents import create_deep_agent

agent = create_deep_agent(
    tools=[...],
    middleware=[TodoListMiddleware()],
)
```
| Estado | Significado |
|---|---|
| `pending` | No iniciada |
| `in_progress` | En curso |
| `completed` | Terminada |

La lista vive en el estado del agente; entre turnos persiste con el mismo *thread* y un *checkpointer*.

### Delegación: la analogía del equipo
Un supervisor divide y recombina; cada integrante aporta su experiencia y herramientas; se trabaja **en paralelo**; cada uno se centra en **su parte**.

### Qué es un subagente
Un **agente completo** que el principal llama para una tarea concreta y que devuelve un resultado. Puede tener: system prompt propio, tools propias, skills propias, **modelo propio** (incluso distinto) y **contexto aislado**.

Ejemplo: para un boletín de noticias semanal, el principal asigna cada subtema a un subagente; cada uno busca, resume y devuelve **solo el resumen**; el principal ensambla.

Se exponen mediante la tool integrada **`task`**: para el principal, delegar es igual que llamar a cualquier otra tool (elige subagente por su **descripción**). Varios `task` pueden lanzarse a la vez.

### Aislamiento de contexto (concepto central)
1. El subagente recibe **un solo mensaje** con su tarea.
2. **No hereda** el historial del principal.
3. Trabaja de forma autónoma y devuelve **un solo mensaje**: su resultado final.
4. Cada `task` es una ejecución **nueva**, sin memoria de llamadas anteriores y sin conversación de ida y vuelta (sí puede compartir estado, p. ej. el sistema de archivos).
5. Tiene **su propio conjunto de tools** (las descripciones de decenas de tools de un experto en BD quedan fuera del contexto del principal).

**Beneficio:** una subtarea grande y desordenada se comprime en un resultado limpio (si le pides un resumen conciso). Analogía del texto: *El diablo viste de Prada*: Miranda (principal) quiere el resultado, no cómo lo consiguió Andy (subagente).

### Modo `fork` (experimental, deepagents 0.7.12+)
Por defecto el subagente solo ve la descripción de su tarea. Con `mode: "fork"` ve la conversación del padre hasta ese momento y usa el system prompt del padre.
```python
reviewer = {
    "name": "reviewer",
    "description": "Review the plan we just discussed.",
    "mode": "fork",
}
```
- **Cuándo:** si el subagente necesita contexto difícil de escribir en una descripción.
- **Coste:** contexto más grande. **Limitación:** en fork no puede definir sus propias `skills` (usa las del padre). Los labs del curso no lo usan.

### Síncrono vs asíncrono
La pregunta que decide el modo: **¿el principal necesita el resultado para seguir?**

| Aspecto | Síncrono | Asíncrono |
|---|---|---|
| Ejecución | Termina dentro del paso | En segundo plano |
| Principal | Se bloquea hasta el subagente más lento | Lanza, sigue respondiendo y recoge después |
| Complejidad | Más simple | Más piezas |
| Uso típico | Resultado necesario de inmediato | Producción / trabajos largos |
En este módulo se usan **síncronos**.

### Cuándo usar (y no) un subagente
- **Sí:** tarea multipaso que ensuciaría el contexto; dominio especializado; subtarea mejor con otro modelo; que el principal se centre en coordinar.
- **No:** tarea simple de un paso; necesitas conservar el contexto intermedio y no solo el resultado final.

### Quiz (respuestas)
1. Agente sin `middleware`, tarea de 12 pasos y nunca aparece `write_todos` → **C**: es opt-in y requiere `TodoListMiddleware`.
2. Cuatro investigaciones independientes con subagentes síncronos → **A**: cuatro llamadas `task` en un mismo mensaje; el principal continúa cuando todas terminan.
3. Un subagente lee 30 páginas y hace 40 llamadas; ¿qué se añade al historial del principal? → **C**: un único `ToolMessage` con la respuesta final.
4. Usuario que quiere seguir chateando durante 20 min de investigación → **D**: subagente asíncrono (el principal recibe un ID de tarea y queda libre).

### Problemas frecuentes (inferidos)
| Síntoma | Causa probable |
|---|---|
| No aparece `write_todos` | Falta `TodoListMiddleware` |
| El subagente «no sabe» lo hablado antes | No está en `fork` y la descripción no incluye ese contexto |
| El principal se congela | Subagente síncrono con tarea larga → valorar asíncrono |
| Respuestas del subagente demasiado largas | No se le pidió un resumen conciso |

**Docs:** [Delegation](https://docs.langchain.com/oss/python/deepagents/harness#delegation) · [Subagents](https://docs.langchain.com/oss/python/deepagents/subagents) · [Async subagents](https://docs.langchain.com/oss/python/deepagents/async-subagents) · Blog: [Running subagents in the background](https://www.langchain.com/blog/running-subagents-in-the-background)

---

## Lección 2 · Construyendo un equipo de subagentes

> ⚠️ El código de esta lección está **reconstruido** (equivalente) a partir de las descripciones de la página, que no incluye imports, `internet_search`, `TOP_GENRES`, `_HTML_TEMPLATE` ni el script de ejecución. Si difiere del repo, **manda el repo**.

### Objetivos
- Entender la **delegación**: dividir, asignar a subagentes y unir resultados.
- Definir un subagente como diccionario y saber qué hereda y qué sobrescribe.
- Usar **permisos de archivos** para acotar dónde escribe cada agente.
- Aislar material voluminoso en archivos (*context quarantine*).
- Recuperar archivos de un `StateBackend` desde el código host.

### Caso de uso
Un agente **editor** genera un **boletín musical semanal** para un distribuidor online con cuatro géneros: **Rock, Latin, Metal y Alternative & Punk**.

**Flujo:**
1. El usuario pide el boletín.
2. El editor llama a `task` una vez por género (en paralelo).
3. Cada investigador busca en la web, guarda notas crudas en `/research/<genero>/sources.md` y devuelve **un único segmento pulido**.
4. El editor ensambla los segmentos en Markdown.
5. Llama a `markdown_to_html`.
6. Escribe `/output/newsletter.html`.

**Un solo tipo de subagente:** no hay cuatro distintos; se define `genre-researcher` y el editor lo delega cuatro veces (el género es solo la tarea).

### Anatomía de un subagente
| Campo | Función | ¿Hereda o sobrescribe? |
|---|---|---|
| `name` | Identificador que usa el principal | Obligatorio |
| `description` | Cómo decide el principal delegarle | Obligatorio |
| `system_prompt` | Su «cerebro» | **Nunca se hereda**; siempre hay que darlo |
| `tools` | Herramientas disponibles | **Sobrescribe** (reemplaza el conjunto heredado) |
| `model` | Modelo | **Sobrescribe** (aquí Haiku 4.5, más barato) |
| `permissions` | Permisos de archivos | **Sobrescribe** (escritura acotada a `/research/**`) |

- Como `tools` *reemplaza*, el investigador solo tiene `internet_search`; aun así **puede escribir archivos**, porque las tools de archivos (`write_file`, `read_file`…) las provee siempre el harness.
- **Permisos:** primera coincidencia gana → el `allow` específico de `/research/**` vence al `deny` general `/**`.
- **Subagente `general-purpose`:** todo Deep Agent lo trae; mismas tools y modelo que el principal, prompt genérico, **respaldo** cuando nada encaja y el **único que también hereda las skills** del principal.

### Código (reconstrucción equivalente) · `python/m4/m4_2_newsletter_agent.py`
```python
# Investigadores: leer/escribir en /research/**; escritura denegada en el resto
research_permissions = [
    FilesystemPermission(operations=["read", "write"], paths=["/research/**"], mode="allow"),
    FilesystemPermission(operations=["write"], paths=["/**"], mode="deny"),
]

# Editor: puede leer la zona de investigación pero no escribir en ella
editor_permissions = [
    FilesystemPermission(operations=["write"], paths=["/research/**"], mode="deny"),
]
```
```python
GENRE_PROMPT = """Eres un periodista musical que investiga un género para el
boletín semanal de un distribuidor musical en línea.
1. Usa internet_search para buscar novedades del género (varias búsquedas).
2. Guarda la salida COMPLETA y literal de todas las búsquedas con
   write_file("/research/<genero>/sources.md", ...). No resumas ni recortes.
3. Solo después, escribe un segmento breve (## <Género>, ~120-180 palabras).
Devuelve SOLO el segmento terminado, sin resultados crudos."""

genre_researcher = {
    "name": "genre-researcher",
    "description": (
        "Investiga un género musical y escribe un segmento corto sobre sus novedades. "
        "Delega un género por llamada."
    ),
    "system_prompt": GENRE_PROMPT,        # propio; nunca se hereda
    "tools": [internet_search],           # sobrescribe el conjunto heredado
    "model": model,                       # sobrescribe: Haiku 4.5 (más barato)
    "permissions": research_permissions,  # sobrescribe: escritura acotada
}
```
```python
EDITOR_PROMPT = f"""Eres el editor del boletín semanal de un distribuidor musical.
Géneros de esta semana: {", ".join(TOP_GENRES)}.
1. Para CADA género, delega en genre-researcher con la herramienta task,
   en paralelo, indicando la carpeta /research/<genero>/.
2. Reúne los cuatro segmentos. NO investigues tú.
3. Ensambla un Markdown: título "# This Week in Music", una frase de
   introducción y las cuatro secciones "## <Género>".
4. Llama a markdown_to_html y luego escribe el HTML en /output/newsletter.html."""

agent = create_deep_agent(
    model=strong_model,              # modelo más potente
    tools=[markdown_to_html],        # tool que el investigador NO tiene
    system_prompt=EDITOR_PROMPT,
    subagents=[genre_researcher],
    permissions=editor_permissions,
)
```
Las llamadas tienen la forma `task(subagent_type="genre-researcher", description="Investiga Rock usando /research/Rock/ ...")`.

**Tool `markdown_to_html`:**
```python
@tool
def markdown_to_html(markdown_text: str, title: str = "This Week in Music") -> str:
    """Convierte un boletín en Markdown en una página HTML completa y con estilo."""
    body = md.markdown(markdown_text, extensions=["tables", "fenced_code"])
    body = nh3.clean(body)  # sanitiza: el texto viene de búsquedas web no confiables
    return _HTML_TEMPLATE.format(title=title, body=body)
```
Solo se sanea el cuerpo; la plantilla se considera confiable.

**Script de ejecución** (equivalente; volcar los archivos del estado a disco):
```python
from pathlib import Path

result = agent.invoke({"messages": [{"role": "user", "content": "Genera el boletín de esta semana."}]})
out_root = Path("python/m4/output")
for virtual_path, content in result["files"].items():
    target = out_root / virtual_path.lstrip("/")
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(content, encoding="utf-8")
```
> El formato real de `result["files"]` puede diferir (p. ej. el contenido en un objeto con campos): revisa la documentación.

### Laboratorio paso a paso
**Requisitos:** clave del modelo y `TAVILY_API_KEY` en el entorno.
```bash
cd python
uv run python m4/m4.2_run_newsletter.py
```
1. Observa cómo el editor lanza cuatro investigadores en paralelo y ensambla los segmentos.
2. Abre `python/m4/output/newsletter.html` en el navegador.
3. Revisa los archivos crudos en `python/m4/output/research/<genero>/sources.md`.
4. (Opcional) Revisa la traza en LangSmith: `write_todos` y llamadas paralelas a subagentes.

**Salida esperada:** cinco archivos copiados del estado a disco: `newsletter.html` (~6 400 caracteres) y un `sources.md` por género (~19 000–29 000 caracteres cada uno). Los crudos son voluminosos, pero el editor solo recibe segmentos de ~150 palabras: esa es la **cuarentena de contexto**.

### Quiz (respuestas)
1. ¿Por qué un solo tipo `genre-researcher`? → **B**: los cuatro hacen el mismo trabajo; el género es la tarea asignada.
2. `tools=[internet_search]` en el investigador → **C**: solo `internet_search` (+ tools de archivos integradas); el conjunto heredado se reemplaza.
3. ¿Por qué devolver solo el segmento y no el crudo? → **B**: mantiene el material crudo fuera del contexto del editor; el archivo es solo espacio de trabajo.
4. ¿Cómo llega `/output/newsletter.html` a tu disco con `StateBackend`? → **D**: el código host lee el archivo del estado tras `invoke` y lo guarda.

### Problemas frecuentes
- Faltan claves (`TAVILY_API_KEY` o del modelo) → fallan búsqueda o modelo.
- Las búsquedas web cambian: el boletín no será idéntico entre ejecuciones.
- Coste: cuatro investigadores en paralelo = varias llamadas a Tavily y al modelo.
- `tools`, `model` y `permissions` **reemplazan**, no amplían.
- Permisos: gana la primera coincidencia; el orden importa.
- En `StateBackend` los archivos viven en el estado: si el script no los copia, no existen en disco.
- Los nombres de archivo de la fuente son inconsistentes (`m4_2_newsletter_agent.py` / `m4.2_run_newsletter.py`): verifica las rutas reales en tu repo.

### Ejercicios opcionales (derivados)
Añade un quinto género a `TOP_GENRES`; cambia el `model` del investigador y compara coste/calidad; revisa un `sources.md` y confirma que el segmento final no copia material crudo.

**Docs:** [Subagents](https://docs.langchain.com/oss/python/deepagents/subagents) · [Context engineering](https://docs.langchain.com/oss/python/deepagents/context-engineering) · [Backends](https://docs.langchain.com/oss/python/deepagents/backends) · [Tavily](https://docs.tavily.com/) · Blog: [Cómo usar RLMs en Deep Agents](https://www.langchain.com/blog/how-to-use-rlms-in-deep-agents)

---

## Lección 3 · Subagentes dinámicos

> ⚠️ Los archivos de laboratorio y homework (`m4_3_manuscript_agent.py`, `m4.3_homework.py`, `m4.3_run_manuscript.py`) **no aparecen en la página**: aquí van sus nombres e instrucciones; el código está en el repo.

### Objetivos
- Entender por qué delegar 1 000 elementos turno a turno falla, y cómo lo resuelve la **orquestación programática**.
- Saber que `task()` dentro del intérprete es la misma tool `task` del agente principal.
- Configurar `CodeInterpreterMiddleware` para habilitar subagentes dinámicos.
- Reconocer los patrones de orquestación y cuándo usar dinámicos vs un equipo normal.

### De un subagente a muchos
- **Delegación clásica:** el modelo llama a `task` una vez por subagente. Funciona con listas cortas (4 géneros).
- **Problema a escala:** con 1 000 transcripciones el modelo debe llevar la cuenta → vuelve el *context rot*. Sin ayuda, se niega, trocea confiando en su memoria o lanza lotes de ~20: nada garantiza cobertura total.

### Orquestación programática
El modelo **escribe un script** que llama a los subagentes (bucles, condiciones, concurrencia) y corre en un **intérprete ligero**.
```python
# el modelo enumera cada elemento y tiene que recordar dónde va
task(description="summarize transcript 1 of 1,000")
task(description="summarize transcript 2 of 1,000")
# ...nada garantiza que llegue a la transcripción 1,000...
```
```python
# escrito una vez, ejecutado por código: el bucle es la garantía, no la memoria del modelo
for transcript in transcripts:
    task(description=f"summarize {transcript}")
```
`task()` es el mismo; **cambia dónde vive la decisión de seguir** (modelo vs código). **Dynamic subagents** = subagentes despachados por código.

**Garantías:**
| Propiedad | Significado |
|---|---|
| **Cobertura determinista a escala** | `for batch in batches` toca todos los lotes; un modelo turno a turno puede parar en 75 de 500 |
| **Orquestación compleja fiable** | Ramas, paralelismo o secuencia según la tarea |

### `task()` dentro del intérprete
- Con subagentes configurados, el intérprete expone una función global `task()`; cada llamada crea una **invocación nueva y aislada** (equivalente de PTC para subagentes).
- ⚠️ **Gobernanza:** `interrupt_on` solo pausa las tool calls que el modelo hace **directamente**. Las `task()` dentro de un `eval` **no pasan por ese filtro**. Para exigir aprobación antes de orquestar, aplícala a la **tool `eval`**. El `interrupt_on` dentro de la especificación de un subagente sí aplica.

### Activación: la palabra «workflow»
- Activados **por defecto** (`CodeInterpreterMiddleware(subagents=True)`); se desactivan con `subagents=False`.
- La palabra **«workflow»** en el prompt es el disparador: el middleware inyecta la instrucción de escribir código que despache subagentes con `task()`. Para delegación directa, redacta **sin** «workflow».
- La **forma** (rama, fan-out, bucle…) la decide el modelo en cada ejecución → puede variar entre runs. Para resultados consistentes, descríbela en el system prompt o empaqueta ejemplos en un **skill** (Módulo 3).

### Equipo normal vs dinámicos
| Aspecto | Equipo de subagentes (N pequeño y fijo) | Subagentes dinámicos (N grande o variable) |
|---|---|---|
| Ejemplo | 4 géneros, un revisor, un analista | 1 000 transcripciones |
| Quién enumera | El modelo (cabe en el contexto) | El código |
| Riesgo | Ninguno relevante | Perder la cuenta |
| Cuándo | Delegación **por rol** | Fan-out sobre colecciones **grandes y uniformes** |

### Seis patrones de orquestación
| Patrón | Forma | Cuándo | Ejemplo |
|---|---|---|---|
| **Clasificar y actuar** | Enrutar cada ítem a un especialista según su tipo | Entradas mixtas | Tickets, logs, feedback |
| **Fan-out y síntesis** | Misma tarea en paralelo y luego combinar | Trabajo uniforme e independiente | Revisión de código en un directorio |
| **Verificación adversarial** | Encontrar y verificar de forma independiente antes de conservar | Los falsos positivos son caros | Auditorías de seguridad |
| **Generar y filtrar** | Producir varias opciones, puntuar, quedarse con las mejores | Conviene generar varias y puntuar | Títulos, propuestas de corrección |
| **Torneo** | Comparaciones de dos en dos; avanzan los ganadores | Criterios subjetivos/relativos | Reescrituras de estilo |
| **Bucle hasta agotar** | Repetir hasta que una pasada no encuentre nada nuevo | Alcance desconocido | Todos los bugs de un repo |

Configuración de subagentes por patrón (`create_deep_agent(..., subagents=subagents)`):
```python
# Clasificar y actuar
subagents = [
    {"name": "bug-fixer", "description": "Fixes reported bugs."},
    {"name": "feature-analyst", "description": "Analyzes feature requests."},
    {"name": "support-agent", "description": "Answers general support questions."},
]

# Fan-out y síntesis
subagents = [{"name": "reviewer", "description": "Reviews one file for authentication issues."}]

# Verificación adversarial
subagents = [
    {"name": "reviewer", "description": "Audits code and reports findings."},
    {"name": "verifier", "description": "Independently confirms or refutes one finding."},
]

# Generar y filtrar
subagents = [
    {"name": "generator", "description": "Drafts one candidate option."},
    {"name": "scorer", "description": "Scores a candidate from 0-10."},
]

# Torneo
subagents = [
    {"name": "writer", "description": "Writes one candidate rewrite."},
    {"name": "judge", "description": "Compares two candidates and picks the better one."},
]

# Bucle hasta agotar
subagents = [{"name": "finder", "description": "Searches for findings not already collected."}]
```
Ilustración del fan-out (mía, no de la página; el agente real lo escribe dentro del intérprete):
```python
files = glob("src/routes/**/*.ts")
reviews = [
    task(description=f"Review {file} for authentication issues. Cite line numbers.",
         subagent_type="reviewer")
    for file in files
]
```

### Recursive Language Models (RLM)
- Idea: dividir un contexto largo en trozos, llamar a cada uno y combinar, recursando en los que sigan siendo grandes.
- Deep Agents despacha **agentes completos** en vez de recursar sobre la misma llamada → el término de LangChain es **recursive agents (RA)**. El paper (Zhang, Kraska, Khattab, MIT CSAIL) reporta entradas «hasta dos órdenes de magnitud» por encima de la ventana de contexto.
- Prueba de humo del curso en **OOLONG** (preliminar, sin ajustar):

| Contexto | Sin intérprete | Con intérprete |
|---|---|---|
| 64k tokens | 0.58 | 0.67 |
| 128k tokens | 0.44 | 0.79 |

### Instalación y configuración
Requisitos: Python **3.11+** (intérprete en beta).
```bash
pip install -U "deepagents[quickjs]"
```
```python
import os

from deepagents import create_deep_agent
from langchain_quickjs import CodeInterpreterMiddleware
from langchain_openai import ChatOpenAI

model = ChatOpenAI(
    model="nvidia/nemotron-3-ultra-550b-a55b:free",
    base_url="https://openrouter.ai/api/v1",
    api_key=os.environ["OPENROUTER_API_KEY"],
)

agent = create_deep_agent(
    model=model,
    middleware=[CodeInterpreterMiddleware()],
)
```
```python
result = await agent.ainvoke({
    "messages": [{
        "role": "user",
        "content": "Run a workflow that reviews every file in src/routes/ and summarizes the top risks."
    }]
})
```
Herramienta sin configuración: **`dcode`** (agente de código open source de terminal sobre Deep Agents, con intérprete activado):
```bash
curl -LsSf https://langch.in/dcode | bash
dcode
```

### Laboratorio – «The Corrupted Trojan War Manuscript»
**Enunciado:** un editor insertó **14 oraciones anacrónicas** en una traducción de dominio público de la *Ilíada*, la *Odisea* y la *Eneida*. Corpus de **60 libros** (~2 MB), demasiado grande para el contexto. Objetivo: encontrarlas todas.
- Archivos: `python/m4/data/epic_corpus.txt` (corpus) y `epic_corpus_key.json` (clave de autoevaluación). Libros separados por `=== EPIC BOOK N ===`.
- **`python/m4/m4_3_manuscript_agent.py`:** agente principal con `CodeInterpreterMiddleware` y **un** subagente `book-scanner`; `FilesystemBackend` de **solo lectura** limitado a ese archivo; el prompt pide escribir un workflow que lea el manuscrito, lo divida en 60 libros y despache **un `book-scanner` por libro**. El corpus completo **nunca** entra en el contexto del principal; solo listas cortas de hallazgos.
- **Coste:** usa un modelo barato (Haiku o Nemotron); con Sonnet como principal, una ejecución completa cuesta **≈ 2–3 $**.

```bash
cd python
uv sync
uv run python m4/m4.3_run_manuscript.py
```
**Duración: 5–10 min** (60 llamadas reales a subagentes; no está colgado). El script imprime el informe agrupado por libro y se **autoevalúa** contra `epic_corpus_key.json`: **la línea de autoevaluación es la que indica si salió bien**, no el total del informe.

**Salida esperada:** 14 oraciones en 11 libros (5 Ilíada, 5 Odisea, 4 Eneida) y última línea **`self-check 14/14`**. Ejemplos de anacronismos: máquina expendedora, reloj inteligente, busca, camión de comida, feed de podcast, estado en redes sociales, teléfono sin señal, canción con anuncios, cafetera de espresso, mapas online, semáforo, pronóstico del tiempo.

**Interpretación:**
- **>14:** normal (frases extrañas pero reales de las traducciones, p. ej. «picnic» en Odisea 11 o «station hand» en el libro 17).
- **<14:** un subagente no encontró la oración de su libro: límite normal de recuerdo del modelo, no un libro omitido (la cobertura de 60 llamadas está garantizada).

### Quiz (respuestas — todas **B**)
1. ¿Por qué importa más la orquestación en código al crecer las unidades de trabajo? → **B**: ventanas finitas y resumir pierde información; un bucle garantiza procesar todos.
2. ¿Qué hace `task()` en el intérprete? → **B**: llama al mismo tool `task`, creando un subagente completo con tools y estado aislados.
3. ¿Qué hace que el agente escriba código de orquestación? → **B**: la palabra «workflow» activa una instrucción del sistema.
4. ¿Qué describe mejor a un subagente despachado por `task()`? → **B**: un agente completo con tools y estado propios (*recursive agent*).
5. ¿Dos beneficios de orquestar en código? → **B**: cobertura determinista + orquestación compleja fiable.

### Homework – «Write Your Own Dynamic Subagent Workflow»
**Archivo:** `python/m4/m4.3_homework.py` (solución: `m4.3_homework_filled.py`, registro de tickets de soporte buscando quejas de facturación).
Repite la forma del lab con un escenario propio: un corpus sintético en secciones etiquetadas y un subagente que busca algo distinto a anacronismos. Ideas: un cuento de Sherlock Holmes por capítulos (pistas que menciona y nunca explica), un guion por escenas (líneas que no cuadran con el personaje), un clásico corrupto con otro tipo de error (unidades, nombres cambiados, incoherencias).
- **TODO 1:** escribe un corpus propio (una sola cadena) con **≥ 5 secciones** y un formato de encabezado consistente (como `=== EPIC BOOK N ===`).
- **TODO 2:** escribe (a) el prompt del escáner de secciones y (b) el prompt del principal, que ejecute un workflow dividiendo el corpus y despachando **un escáner por sección**.
```bash
cd python
uv run ./m4/m4.3_homework.py
```
Requiere `uv sync` desde `python/` (usa `langchain_quickjs`).

**Extensión opcional – verificación adversarial:** añade un segundo subagente **`finding-verifier`** junto a `section-scanner`; recibe **un hallazgo a la vez** y lo confirma o refuta. Reescribe `MAIN_PROMPT` en dos etapas: (1) un `section-scanner` por sección con `response_schema` estructurado, (2) un `finding-verifier` por hallazgo con su propio `response_schema`; reporta solo los **confirmados**. Comprueba en la traza que se despacharon ambas etapas; si el modelo se saltó la verificación, afina `MAIN_PROMPT`.

### Problemas frecuentes
| Síntoma | Causa / solución |
|---|---|
| Delega uno a uno en vez de escribir código | Falta «workflow» en el prompt, o `subagents=False` |
| Orquesta cuando solo querías delegar | El prompt contiene «workflow»: redáctalo sin esa palabra |
| No se aplica aprobación a los `task()` del script | `interrupt_on` solo cubre llamadas directas; ponlo en la tool `eval` |
| Error de versión | Intérprete en beta: Python 3.11+ |
| La forma del patrón cambia entre ejecuciones | Esperable; descríbela en el prompt o usa un skill |
| El modelo dice que no puede con tantos elementos | Activa `CodeInterpreterMiddleware()` |
| Coste alto | Modelo barato; con Sonnet ≈ 2–3 $ |
| Lab «colgado» | Son 5–10 min con 60 llamadas reales |
| Solo se reportan hallazgos del escáner | Falta la etapa de verificación en el prompt |

**Referencias:** Paper [Recursive Language Models](https://arxiv.org/abs/2512.24601) · Blog: [Introducing Dynamic Subagents](https://www.langchain.com/blog/introducing-dynamic-subagents-in-deep-agents) · [Cómo usar RLMs](https://www.langchain.com/blog/how-to-use-rlms-in-deep-agents) · Docs: [Subagents](https://docs.langchain.com/oss/python/deepagents/subagents) · [dcode](https://docs.langchain.com/oss/python/deepagents/code/overview) · Lecciones relacionadas: Intérprete (Módulo 2), HITL (Módulo 1), Skills (Módulo 3).

---

## Resumen del Módulo 4 (chuleta)

| Concepto | Idea clave | Código / dato |
|---|---|---|
| Planificación | Lista visible de tareas; opt-in | `TodoListMiddleware()` → `write_todos` |
| Delegación | Subagente = agente completo con contexto aislado; recibe 1 mensaje, devuelve 1 | tool `task` |
| Historial del principal | Solo entra el resultado final (un `ToolMessage`) | — |
| `fork` | El subagente ve la conversación del padre (experimental) | `"mode": "fork"` |
| Definir subagente | `tools`/`model`/`permissions` **reemplazan**; `system_prompt` nunca se hereda | `{"name", "description", "system_prompt", ...}` |
| `general-purpose` | Subagente de respaldo; único que hereda skills | — |
| Cuarentena de contexto | Crudo a archivos; solo el resumen vuelve al principal | `/research/<género>/sources.md` |
| `StateBackend` | Los archivos no llegan a disco: el código host los exporta | `result["files"]` |
| Subagentes dinámicos | Un script (intérprete) despacha `task()` en bucle → cobertura determinista | palabra «workflow» |
| Gobernanza | `interrupt_on` no cubre `task()` dentro de `eval` → protege `eval` | — |

## Lista de comprobación del módulo
- [ ] Vídeo «Module 4: Introduction» visto
- [ ] Lección 1: quiz de delegación (4/4)
- [ ] Lección 2: boletín generado (`newsletter.html` + 4 `sources.md`) y quiz
- [ ] Lección 3: lab del manuscrito (`self-check 14/14`), quiz y homework
- [ ] Encuesta de feedback del Módulo 4

**Siguiente:** Módulo 5 · Proyecto final (visión general, despliegue local, asistente de ventas, subagentes asíncronos y asistente avanzado).

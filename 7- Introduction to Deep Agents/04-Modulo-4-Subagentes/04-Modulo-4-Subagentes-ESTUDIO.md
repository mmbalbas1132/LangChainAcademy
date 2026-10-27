# Módulo 4 · Subagentes — Guía práctica de estudio y consulta

> 🌐 **Idioma de ejecución:** todos los *system prompts*, descripciones de *tools*, preguntas de ejemplo y mensajes de salida de este documento y de su ejemplo final están en **español de España**, y los prompts piden al modelo que responda en ese idioma. Los **nombres** de funciones, tools, campos y subagentes (`create_deep_agent`, `task`, `write_todos`, `genre-researcher`, `subagentType`…) se mantienen en inglés porque son identificadores técnicos. Excepciones inevitables: los textos internos que genera la librería (descripción de la tool `task`, instrucciones del intérprete, avisos) están en inglés, y las tablas de `Chinook.db` también.

> 📁 **Dónde ejecutar:** los fragmentos de las lecciones asumen que los ejecutas desde la **carpeta raíz del curso** (la que contiene `models.py`) con el entorno activado y las claves en el `.env`. El ejemplo final (`04-Modulo-4-Ejemplo-Final.py`) calcula sus rutas desde su propia ubicación y **funciona lanzado desde cualquier carpeta**. Guía de preparación (incluye WSL): [`00-Bienvenida-y-preparacion.md`](../00-Bienvenida-y-preparacion.md).

> **Curso:** *Introduction to Deep Agents* (LangChain Academy) · **Módulo 4**
> **Qué es este documento:** reorganización *práctica* de `04-Modulo-4-Subagentes.md` (que se conserva intacto en `_archivo/transcripciones-originales/`).
> **Fuentes:** lecciones de texto y vídeo de la plataforma, repositorio `langchain-ai/lca-deepagents` (`python/m4/`) y, donde se indica con 📘, comprobaciones hechas ejecutando `deepagents 0.7.32`.
> **Idioma del código:** comentarios, docstrings, *prompts* y mensajes al modelo en español de España (en el curso original los *prompts* están en inglés).
> **Requisito previo:** [`00-Bienvenida-y-preparacion.md`](../00-Bienvenida-y-preparacion.md) (entorno funcionando) y los Módulos [1](../01-Modulo-1-Construyendo-un-Deep-Agent/01-Modulo-1-Construyendo-un-Deep-Agent-ESTUDIO.md), [2](../02-Modulo-2-Entorno-de-Ejecucion/02-Modulo-2-Entorno-de-Ejecucion-ESTUDIO.md) (intérprete y permisos) y [3](../03-Modulo-3-Gestion-de-Contexto/03-Modulo-3-Gestion-de-Contexto-ESTUDIO.md) (skills).

> ⚠️ **Sobre el código de este módulo.** El material de origen avisa de que el código de la Lección 2 está **reconstruido** a partir de las descripciones de la página (no incluye imports, `internet_search`, `TOP_GENRES`, la plantilla HTML ni el script de ejecución) y de que los archivos del laboratorio y del *homework* de la Lección 3 **no aparecen en la página**. Aquí se marcan como «reconstrucción»; si difieren del fichero real del repositorio, manda el del repositorio. Los datos del laboratorio del manuscrito (`epic_corpus.txt`) **no forman parte del material**: el ejemplo final usa un manuscrito sintético propio, más pequeño. Los fragmentos y el ejemplo final se han **ejecutado con un modelo simulado** (no con claves reales): eso demuestra que el código es correcto y que las piezas (`task`, `fork`, `write_todos`, `task()` dentro de `eval`) se comportan como se explica, pero **no** demuestra que un modelo real tome las mismas decisiones.

---

## Cómo usar esta guía

🎓 teoría (lección) → 💻 código inmediato → 🔍 lectura del resultado → 📌 tabla de conceptos al terminar cada lección.

| Icono | Significado |
|---|---|
| 🎓 | Teoría basada en la lección (texto/vídeo) |
| 💻 | Código listo para copiar, comentado y con docstrings |
| 🔍 | Qué ha pasado / cómo leer el resultado |
| ⚠️ | Trampa frecuente o precaución |
| 📘 | **Ampliación oficial**: dato verificado en la documentación oficial (o comprobado ejecutándolo con `deepagents 0.7.32`) que **no** aparece en la lección |
| 📝 | Autoevaluación (quiz) y ejercicio (*homework*) de la plataforma |
| 📌 | Tabla de conceptos de la lección |

> **Cómo estudiar cada lección (según el curso):** (1) ver el vídeo, (2) leer el resumen de aquí, (3) ejecutar el laboratorio, (4) hacer el quiz, (5) hacer el *homework* **antes** de mirar los ficheros `*_filled.py` de solución.

### Índice

| # | Lección | Qué aprenderás |
|---|---|---|
| 0 | Introducción del módulo | Solo vídeo, sin texto |
| 1 | [Delegación](#lección-1--delegación) | `write_todos`, subagentes, tool `task`, aislamiento de contexto, `fork` |
| 2 | [Construyendo un equipo de subagentes](#lección-2--construyendo-un-equipo-de-subagentes) | Anatomía de un subagente, permisos, cuarentena de contexto, boletín |
| 3 | [Subagentes dinámicos](#lección-3--subagentes-dinámicos) | `task()` dentro de `eval`, «workflow», seis patrones, RLM |
| – | [Resumen](#resumen-del-módulo-4) | Chuleta, trampas y checklist |
| – | [Ejemplo final integrador](#ejemplo-final-integrador-del-módulo-4) | Un programa con todo lo visto |

> Los **subagentes asíncronos** (Lección 4 de la plataforma original) se ven en el [Módulo 5](../05-Modulo-5-Proyecto-Final-Asistente-de-Ventas/05-Modulo-5-Proyecto-Final-Asistente-de-Ventas-ESTUDIO.md).

---

## 0 · Preparación específica del Módulo 4

| Necesidad | Para qué |
|---|---|
| Entorno de la Bienvenida (`pip install -r requirements.txt`) | `deepagents`, `langchain`, `langgraph`, `langchain-quickjs`, `markdown`, `nh3`… |
| Clave del modelo en el `.env` (`ANTHROPIC_API_KEY` por defecto) | Todas las lecciones; si usas otro proveedor, cambia `models.py` (Módulo 1, Lección 3) |
| `models.py` en la raíz del curso | Los fragmentos hacen `from models import model, strong_model` |
| `TAVILY_API_KEY` | Solo la versión **web** del boletín (Lección 2 del curso). El ejemplo final ofrece además una versión **sin web** con datos de Chinook |
| `resources/Chinook.db` (o la del curso 1) | Demos `delegacion` y `equipo` del ejemplo final. Si falta, se omiten |
| Python 3.11 o superior y `langchain-quickjs` | Lección 3 (el intérprete está en beta) |
| Cuenta de LangSmith (`LANGSMITH_TRACING=true`) | Ver las llamadas paralelas a `task`, `write_todos` y los `eval`. Opcional pero muy recomendable |

> 💰 **Coste:** el boletín lanza varios subagentes en paralelo (varias llamadas al modelo y, en la versión web, a Tavily). El laboratorio del manuscrito del curso hace **60 llamadas reales a subagentes** y con un modelo principal tipo Sonnet cuesta del orden de **2–3 $** (cifra del curso). El ejemplo final usa 8 capítulos para que sea barato.

---

## Mapa mental del módulo

```
                     Agentes de larga duración: el contexto se satura y el plan se pierde
                                              │
              ┌───────────────────────────────┴───────────────────────────────┐
              │                                                               │
        PLANIFICAR (organiza)                                        DELEGAR (saca trabajo del contexto)
        write_todos · opt-in                                         subagentes · tool `task`
        TodoListMiddleware                                                   │
                                           ┌─────────────────────────────────┼──────────────────────────────┐
                                           │                                 │                              │
                                  EQUIPO FIJO (Lección 2)         DINÁMICOS (Lección 3)            ASÍNCRONOS (Módulo 5)
                                  N pequeño: el modelo            N grande o variable: un          en segundo plano; el
                                  enumera y llama a `task`        script (eval) llama a task()     principal sigue libre
                                  genre-researcher × 4            en bucle → cobertura garantizada
                                           │
                                  contexto AISLADO: recibe 1 mensaje, devuelve 1 mensaje
                                  tools/model/permissions REEMPLAZAN · system_prompt NO se hereda
                                  notas crudas → archivos (cuarentena) · al principal solo el resumen
```

**Hilo conductor:** el principal coordina; los subagentes trabajan en su propio contexto y solo devuelven lo esencial.

---

## Lección 1 · Delegación

### 1.1 🎓 Idea general

Los agentes de larga duración necesitan coordinación: sin un plan visible y trabajo aislado, el agente principal se desvía o satura su contexto.

| Capacidad | Herramienta | Problema que resuelve | Activación |
|---|---|---|---|
| **Planificación** | `write_todos` (lista de tareas) | Mantener al agente principal organizado | Opt-in: `TodoListMiddleware` |
| **Delegación** | Subagentes, vía la tool integrada `task` | Sacar trabajo especializado/pesado del contexto principal | Viene con Deep Agents |

**Clave:** la planificación **organiza** al agente principal; la delegación **mueve trabajo fuera de su contexto**.

### 1.2 🎓 Planificación: la lista de tareas

- Un modelo capaz puede redactar un buen plan, pero le cuesta **cumplirlo** cuando la conversación crece. `write_todos` escribe el plan como lista estructurada y actualiza el estado de cada ítem.
- Sin `TodoListMiddleware` el modelo **no tiene** `write_todos` (si en una traza nunca aparece, suele faltar el middleware).

| Estado | Significado |
|---|---|
| `pending` | No iniciada |
| `in_progress` | En curso |
| `completed` | Terminada |

La lista vive en el estado del agente; entre turnos persiste con el mismo *thread* y un *checkpointer*.

### 1.3 💻 Activar `write_todos`

```python
from langchain.agents.middleware import TodoListMiddleware

from deepagents import create_deep_agent

from models import model

agent = create_deep_agent(
    model=model,
    middleware=[TodoListMiddleware()],  # sin esto, el modelo NO tiene write_todos
    system_prompt="Eres un coordinador. Para tareas de varios pasos, planifica con write_todos y ve marcando el progreso. Responde en español.",
)

result = agent.invoke(
    {"messages": [{"role": "user", "content": "Prepara un plan en cuatro pasos para lanzar un boletín musical semanal y ve marcando cada paso."}]},
    config={"configurable": {"thread_id": "m4-todos"}},
)

iconos = {"pending": "⬜", "in_progress": "🔄", "completed": "✅"}
for tarea in result.get("todos", []):  # la lista vive en el estado, bajo la clave "todos"
    print(iconos.get(tarea["status"], "•"), tarea["content"])
print(result["messages"][-1].text)
```

> 📘 **Ampliación (comprobada con `deepagents 0.7.32`).** Las herramientas que ve el modelo sin el middleware son `ls`, `read_file`, `write_file`, `edit_file`, `delete`, `glob`, `grep` y `task`; con `TodoListMiddleware()` se añade `write_todos`. La lista queda en `result["todos"]` como una lista de diccionarios `{"content": …, "status": …}`. Que un **modelo real** decida usar `write_todos` y cuándo depende del modelo y del prompt.

### 1.4 🎓 Delegación: la analogía del equipo

Un supervisor divide y recombina; cada integrante aporta su experiencia y herramientas; se trabaja **en paralelo**; cada uno se centra en **su parte**.

### 1.5 🎓 Qué es un subagente

Un **agente completo** que el principal llama para una tarea concreta y que devuelve un resultado. Puede tener: system prompt propio, tools propias, skills propias, **modelo propio** (incluso distinto) y **contexto aislado**.

Ejemplo: para un boletín de noticias semanal, el principal asigna cada subtema a un subagente; cada uno busca, resume y devuelve **solo el resumen**; el principal ensambla.

Se exponen mediante la tool integrada **`task`**: para el principal, delegar es igual que llamar a cualquier otra tool (elige subagente por su **descripción**). Varios `task` pueden lanzarse a la vez.

> 📘 **Ampliación (comprobada con `deepagents 0.7.32`).** La tool `task` tiene dos parámetros: `description` (la tarea completa, con todo el contexto necesario y el formato esperado) y `subagent_type` (el nombre del subagente). Su descripción lista los tipos disponibles: siempre aparece `general-purpose` («tiene acceso a todas las tools del agente principal») además de los tuyos.

### 1.6 🎓 Aislamiento de contexto (concepto central)

1. El subagente recibe **un solo mensaje** con su tarea.
2. **No hereda** el historial del principal.
3. Trabaja de forma autónoma y devuelve **un solo mensaje**: su resultado final.
4. Cada `task` es una ejecución **nueva**, sin memoria de llamadas anteriores y sin conversación de ida y vuelta (sí puede compartir estado, p. ej. el sistema de archivos).
5. Tiene **su propio conjunto de tools** (las descripciones de decenas de tools de un experto en BD quedan fuera del contexto del principal).

**Beneficio:** una subtarea grande y desordenada se comprime en un resultado limpio (si le pides un resumen conciso). Analogía del texto: *El diablo viste de Prada*: Miranda (principal) quiere el resultado, no cómo lo consiguió Andy (subagente).

### 1.7 💻 Laboratorio · Comprobar el aislamiento (ejemplo propio)

Este fragmento **no es de la plataforma**: comprueba con código lo que la lección afirma (el principal solo recibe el resultado final del subagente).

```python
import json
import sqlite3
import tempfile
from pathlib import Path

from langchain_core.tools import tool

from deepagents import create_deep_agent

from models import strong_model

DB = Path("resources") / "Chinook.db"  # relativa a la raíz del curso


@tool
def ventas_por_genero(genero: str) -> str:
    """Devuelve las pistas más rentables de un género de Chinook (JSON, solo lectura).

    Args:
        genero: Nombre exacto del género (por ejemplo, "Rock").

    Returns:
        Lista JSON con pista, artista e ingresos (máximo 40) o un error.
    """
    if not DB.exists():
        return json.dumps({"error": "No se encuentra Chinook.db"})
    consulta = (
        "SELECT t.Name AS pista, ar.Name AS artista, ROUND(SUM(il.UnitPrice * il.Quantity), 2) AS ingresos "
        "FROM InvoiceLine il JOIN Track t ON t.TrackId = il.TrackId JOIN Album al ON al.AlbumId = t.AlbumId "
        "JOIN Artist ar ON ar.ArtistId = al.ArtistId JOIN Genre g ON g.GenreId = t.GenreId "
        "WHERE g.Name = ? GROUP BY t.TrackId ORDER BY ingresos DESC LIMIT 40"
    )
    with sqlite3.connect(f"file:{DB.as_posix()}?mode=ro", uri=True) as conexion:  # solo lectura
        cursor = conexion.execute(consulta, (genero,))
        columnas = [c[0] for c in cursor.description]
        return json.dumps([dict(zip(columnas, fila)) for fila in cursor.fetchall()], ensure_ascii=False)


analista = {
    "name": "analista-ventas",
    "description": "Analiza las ventas de UN género musical de Chinook y devuelve un resumen conciso.",
    "system_prompt": (
        "Eres un analista de ventas. Usa ventas_por_genero con el género que te indiquen y devuelve SOLO "
        "un resumen de tres líneas: pista líder, artista líder e ingresos. Responde en español."
    ),
    "tools": [ventas_por_genero],  # solo el subagente tiene esta tool
}

agent = create_deep_agent(
    model=strong_model,
    system_prompt="Eres un coordinador. Delegas el análisis de cada género con la tool task y no analizas datos tú. Responde en español.",
    subagents=[analista],
)

result = agent.invoke(
    {"messages": [{"role": "user", "content": "Delega en analista-ventas el análisis de Rock y de Metal y compáralos en dos frases."}]},
    config={"configurable": {"thread_id": "m4-aislamiento"}},
)

mensajes = result["messages"]
print("Mensajes en el historial del principal:", len(mensajes))
print("Resultados de subagentes (ToolMessage de task):", sum(1 for m in mensajes if m.type == "tool" and m.name == "task"))
print("Llamadas a ventas_por_genero visibles en el principal:", sum(1 for m in mensajes if m.type == "tool" and m.name == "ventas_por_genero"))
print(mensajes[-1].text)
```

🔍 **Qué observar:** el principal ve solo los `task` y sus resultados; las llamadas a `ventas_por_genero` (y los datos crudos) quedaron dentro de los subagentes. Con LangSmith verás los subagentes como ramas anidadas de la traza.

### 1.8 🎓 Modo `fork` (experimental, deepagents 0.7.12+)

Por defecto el subagente solo ve la descripción de su tarea. Con `mode: "fork"` ve la conversación del padre hasta ese momento y usa el system prompt del padre.

- **Cuándo:** si el subagente necesita contexto difícil de escribir en una descripción.
- **Coste:** contexto más grande. **Limitación:** en fork no puede definir sus propias `skills` (usa las del padre). Los labs del curso no lo usan.

### 1.9 💻 Aislado frente a `fork`

```python
from deepagents import create_deep_agent

from models import model

conversacion = [
    {"role": "user", "content": "Mi proyecto se llama Alfa-7 y es un boletín musical."},
    {"role": "assistant", "content": "Entendido: Alfa-7, un boletín musical."},
    {"role": "user", "content": "Delega en el subagente revisor la pregunta: ¿cómo se llama el proyecto del que hablábamos? Dime lo que responda."},
]

for modo in ("isolated", "fork"):
    revisor = {
        "name": "revisor",
        "description": "Responde preguntas sobre la conversación en curso.",
        "system_prompt": "Eres un revisor. Responde en español y en una frase. Si no sabes algo, dilo.",
        "mode": modo,  # "isolated" es el valor por defecto
    }
    agent = create_deep_agent(model=model, subagents=[revisor])
    result = agent.invoke({"messages": conversacion}, config={"configurable": {"thread_id": f"m4-fork-{modo}"}})
    respuesta = next((m for m in result["messages"] if m.type == "tool" and m.name == "task"), None)
    print(f"[{modo}]", respuesta.content if respuesta else "(no delegó)")
```

> 📘 **Ampliación (comprobada con `deepagents 0.7.32` y un modelo simulado).** El subagente aislado recibe solo el mensaje de la tarea (y no conoce «Alfa-7»); el `fork` recibe el historial del padre (sí lo conoce). Crear un subagente con `mode="fork"` emite el aviso «The feature `forked subagents` is in beta»: la API puede cambiar. El campo `mode` admite `"isolated"` (por defecto) y `"fork"`.

### 1.10 🎓 Síncrono frente a asíncrono

La pregunta que decide el modo: **¿el principal necesita el resultado para seguir?**

| Aspecto | Síncrono | Asíncrono |
|---|---|---|
| Ejecución | Termina dentro del paso | En segundo plano |
| Principal | Se bloquea hasta el subagente más lento | Lanza, sigue respondiendo y recoge después |
| Complejidad | Más simple | Más piezas |
| Uso típico | Resultado necesario de inmediato | Producción / trabajos largos |

En este módulo se usan **síncronos**.

### 1.11 🎓 Cuándo usar (y cuándo no) un subagente

- **Sí:** tarea multipaso que ensuciaría el contexto; dominio especializado; subtarea mejor con otro modelo; que el principal se centre en coordinar.
- **No:** tarea simple de un paso; necesitas conservar el contexto intermedio y no solo el resultado final.

### 1.12 📝 Quiz (respuestas)

1. Agente sin `middleware`, tarea de 12 pasos y nunca aparece `write_todos` → **C**: es opt-in y requiere `TodoListMiddleware`.
2. Cuatro investigaciones independientes con subagentes síncronos → **A**: cuatro llamadas `task` en un mismo mensaje; el principal continúa cuando todas terminan.
3. Un subagente lee 30 páginas y hace 40 llamadas; ¿qué se añade al historial del principal? → **C**: un único `ToolMessage` con la respuesta final.
4. Usuario que quiere seguir chateando durante 20 min de investigación → **D**: subagente asíncrono (el principal recibe un ID de tarea y queda libre).

### 1.13 ⚠️ Problemas frecuentes (inferidos en el material de origen)

| Síntoma | Causa probable |
|---|---|
| No aparece `write_todos` | Falta `TodoListMiddleware` |
| El subagente «no sabe» lo hablado antes | No está en `fork` y la descripción no incluye ese contexto |
| El principal se congela | Subagente síncrono con tarea larga → valorar asíncrono |
| Respuestas del subagente demasiado largas | No se le pidió un resumen conciso |

### 📌 Conceptos de la Lección 1

| Concepto | Idea clave | Código |
|---|---|---|
| Planificación | Lista visible de tareas; opt-in | `TodoListMiddleware()` → `write_todos`; `result["todos"]` |
| Delegación | Subagente = agente completo con contexto aislado | tool `task(description, subagent_type)` |
| Aislamiento | Recibe 1 mensaje, devuelve 1; al principal solo llega el resultado final | un `ToolMessage` por `task` |
| `fork` | El subagente ve la conversación del padre (experimental) | `"mode": "fork"` |
| Síncrono / asíncrono | ¿El principal necesita el resultado para seguir? | Módulo 5 para asíncronos |

---

## Lección 2 · Construyendo un equipo de subagentes

> ⚠️ El código de esta lección está **reconstruido** (equivalente) a partir de las descripciones de la página, que no incluye imports, `internet_search`, `TOP_GENRES`, `_HTML_TEMPLATE` ni el script de ejecución. Si difiere del repositorio, **manda el repositorio**.

### 2.1 🎓 Qué aprenderás

- La **delegación**: dividir, asignar a subagentes y unir resultados.
- Definir un subagente como diccionario y saber qué hereda y qué sobrescribe.
- Usar **permisos de archivos** para acotar dónde escribe cada agente.
- Aislar material voluminoso en archivos (*context quarantine*).
- Recuperar archivos de un `StateBackend` desde el código host.

### 2.2 🎓 Caso de uso

Un agente **editor** genera un **boletín musical semanal** para un distribuidor online con cuatro géneros: **Rock, Latin, Metal y Alternative & Punk**.

**Flujo:**
1. El usuario pide el boletín.
2. El editor llama a `task` una vez por género (en paralelo).
3. Cada investigador busca en la web, guarda notas crudas en `/research/<genero>/sources.md` y devuelve **un único segmento pulido**.
4. El editor ensambla los segmentos en Markdown.
5. Llama a `markdown_to_html`.
6. Escribe `/output/newsletter.html`.

**Un solo tipo de subagente:** no hay cuatro distintos; se define `genre-researcher` y el editor lo delega cuatro veces (el género es solo la tarea).

### 2.3 🎓 Anatomía de un subagente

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

> 📘 **Ampliación (leída de la definición `SubAgent` de `deepagents 0.7.32`).** Los campos admitidos son `name`, `description`, `system_prompt`, `tools`, `model`, `middleware`, `interrupt_on`, `skills`, `permissions`, `response_format` y `mode`. Detalles que el curso no menciona: si **omites** `system_prompt`, el subagente usa un prompt vacío; si **omites** `permissions`, hereda los del padre (si las das, los **reemplazan** por completo); `interrupt_on` y `skills` pueden ir dentro de cada subagente; y `response_format` (esquema Pydantic, `TypedDict`, dataclass o JSON Schema) hace que el subagente devuelva salida estructurada serializada en JSON. El curso, en el ejercicio de verificación adversarial, lo llama `response_schema`; **en `0.7.32` el campo se llama `response_format`**.

### 2.4 💻 Código del equipo (reconstrucción equivalente)

**Archivo del curso:** `python/m4/m4_2_newsletter_agent.py`. El fragmento siguiente reúne todo en un único script ejecutable: herramientas, permisos, subagente, editor y volcado a disco de los archivos del estado.

```python
# python/m4/m4_2_newsletter_agent.py  (reconstrucción)
import json
import os
from pathlib import Path

import markdown as md
import nh3
from langchain_core.tools import tool

from deepagents import FilesystemPermission, create_deep_agent

from models import model, strong_model

TOP_GENRES = ["Rock", "Latin", "Metal", "Alternative & Punk"]


@tool
def internet_search(query: str, max_results: int = 5) -> str:
    """Busca en la web con Tavily y devuelve los resultados como JSON.

    Args:
        query: Consulta de búsqueda.
        max_results: Número máximo de resultados.

    Returns:
        Resultados en JSON o un mensaje de error (por ejemplo, si falta TAVILY_API_KEY).
    """
    clave = os.getenv("TAVILY_API_KEY")
    if not clave:
        return json.dumps({"error": "Falta TAVILY_API_KEY"})
    from tavily import TavilyClient

    return json.dumps(TavilyClient(api_key=clave).search(query, max_results=max_results), ensure_ascii=False)


_HTML_TEMPLATE = (
    '<!doctype html><html lang="es"><head><meta charset="utf-8"><title>{title}</title></head>'
    "<body>{body}</body></html>"
)


@tool
def markdown_to_html(markdown_text: str, title: str = "Esta semana en la música") -> str:
    """Convierte un boletín en Markdown en una página HTML completa y con estilo.

    Args:
        markdown_text: Boletín en Markdown.
        title: Título de la página.

    Returns:
        Documento HTML completo.
    """
    body = md.markdown(markdown_text, extensions=["tables", "fenced_code"])
    body = nh3.clean(body)  # sanea: el texto viene de búsquedas web no confiables
    return _HTML_TEMPLATE.format(title=title, body=body)  # solo se sanea el cuerpo; la plantilla es confiable


# Investigadores: leer/escribir en /research/**; escritura denegada en el resto
research_permissions = [
    FilesystemPermission(operations=["read", "write"], paths=["/research/**"], mode="allow"),
    FilesystemPermission(operations=["write"], paths=["/**"], mode="deny"),
]

# Editor: puede leer la zona de investigación pero no escribir en ella
editor_permissions = [
    FilesystemPermission(operations=["write"], paths=["/research/**"], mode="deny"),
]

GENRE_PROMPT = """Eres un periodista musical que investiga un género para el
boletín semanal de un distribuidor musical en línea.
1. Usa internet_search para buscar novedades del género (varias búsquedas).
2. Guarda la salida COMPLETA y literal de todas las búsquedas con
   write_file("/research/<genero>/sources.md", ...). No resumas ni recortes.
3. Solo después, escribe un segmento breve (## <Género>, ~120-180 palabras, en español).
Devuelve SOLO el segmento terminado, sin resultados crudos."""

genre_researcher = {
    "name": "genre-researcher",
    "description": (
        "Investiga un género musical y escribe un segmento corto sobre sus novedades. "
        "Delega un género por llamada."
    ),
    "system_prompt": GENRE_PROMPT,        # propio; nunca se hereda
    "tools": [internet_search],           # sobrescribe el conjunto heredado
    "model": model,                       # sobrescribe: modelo más barato (Haiku en el curso)
    "permissions": research_permissions,  # sobrescribe: escritura acotada
}

EDITOR_PROMPT = f"""Eres el editor del boletín semanal de un distribuidor musical.
Géneros de esta semana: {", ".join(TOP_GENRES)}.
1. Para CADA género, delega en genre-researcher con la herramienta task,
   en paralelo, indicando la carpeta /research/<genero>/.
2. Reúne los cuatro segmentos. NO investigues tú.
3. Ensambla un Markdown: título "# Esta semana en la música", una frase de
   introducción y las cuatro secciones "## <Género>".
4. Llama a markdown_to_html y luego escribe el HTML en /output/newsletter.html.
Responde en español."""

agent = create_deep_agent(
    model=strong_model,              # modelo más potente para el editor
    tools=[markdown_to_html],        # tool que el investigador NO tiene
    system_prompt=EDITOR_PROMPT,
    subagents=[genre_researcher],
    permissions=editor_permissions,
)

# Script de ejecución: StateBackend no escribe en disco, así que copiamos los archivos del estado.
result = agent.invoke(
    {"messages": [{"role": "user", "content": "Genera el boletín de esta semana."}]},
    config={"configurable": {"thread_id": "m4-boletin"}},
)
out_root = Path("salida")  # en el curso: python/m4/output
for virtual_path, archivo in result["files"].items():
    contenido = archivo["content"] if isinstance(archivo, dict) else archivo  # ver la ampliación 📘 de abajo
    target = out_root / virtual_path.lstrip("/")
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(contenido if isinstance(contenido, str) else "\n".join(contenido), encoding="utf-8")
    print("Escrito:", target)
```

Las llamadas del editor tienen la forma `task(subagent_type="genre-researcher", description="Investiga Rock usando /research/Rock/ ...")`.

> 📘 **Ampliación (comprobada con `deepagents 0.7.32`).**
> - **Formato de `result["files"]`:** el material de origen avisa de que el formato real puede diferir. En `0.7.32` cada valor es un diccionario con `content`, `encoding`, `created_at` y `modified_at`; por eso el volcado de arriba lee `archivo["content"]` y no escribe el diccionario tal cual.
> - **`markdown_to_html` sanea de verdad:** con `nh3.clean`, un `<script>alert(1)</script>` dentro del Markdown desaparece del HTML y queda el resto del texto.
> - **Permisos:** con un modelo simulado se comprobó que el editor no puede escribir en `/research/**` y el investigador solo puede escribir en `/research/**`.

### 2.5 💻 Laboratorio paso a paso

**Requisitos:** clave del modelo y `TAVILY_API_KEY` en el entorno.

```bash
uv run python m4/m4.2_run_newsletter.py     # en el repositorio del curso
python 04-Modulo-4-Subagentes/04-Modulo-4-Ejemplo-Final.py equipo-web   # versión de esta guía (con Tavily)
python 04-Modulo-4-Subagentes/04-Modulo-4-Ejemplo-Final.py equipo       # versión sin web: datos de ventas de Chinook
```

1. Observa cómo el editor lanza cuatro investigadores en paralelo y ensambla los segmentos.
2. Abre `newsletter.html` en el navegador.
3. Revisa los archivos crudos en `research/<genero>/sources.md`.
4. (Opcional) Revisa la traza en LangSmith: `write_todos` y llamadas paralelas a subagentes.

🔍 **Salida esperada (curso):** cinco archivos copiados del estado a disco: `newsletter.html` (~6 400 caracteres) y un `sources.md` por género (~19 000–29 000 caracteres cada uno). Los crudos son voluminosos, pero el editor solo recibe segmentos de ~150 palabras: esa es la **cuarentena de contexto**. El ejemplo final lo mide por ti («notas crudas en archivos = … caracteres; lo que recibió el editor = … caracteres»).

> 💡 **Sugerencia (no del curso, sin probar con un modelo real):** el ejemplo final añade una versión **sin web** del mismo equipo, con una tool que consulta las ventas por género de Chinook, para poder practicar la delegación y la cuarentena de contexto sin clave de Tavily. El patrón es idéntico; solo cambia la tool del investigador.

### 2.6 📝 Quiz (respuestas)

1. ¿Por qué un solo tipo `genre-researcher`? → **B**: los cuatro hacen el mismo trabajo; el género es la tarea asignada.
2. `tools=[internet_search]` en el investigador → **C**: solo `internet_search` (+ tools de archivos integradas); el conjunto heredado se reemplaza.
3. ¿Por qué devolver solo el segmento y no el crudo? → **B**: mantiene el material crudo fuera del contexto del editor; el archivo es solo espacio de trabajo.
4. ¿Cómo llega `/output/newsletter.html` a tu disco con `StateBackend`? → **D**: el código host lee el archivo del estado tras `invoke` y lo guarda.

### 2.7 ⚠️ Problemas frecuentes

- Faltan claves (`TAVILY_API_KEY` o del modelo) → fallan búsqueda o modelo.
- Las búsquedas web cambian: el boletín no será idéntico entre ejecuciones.
- Coste: cuatro investigadores en paralelo = varias llamadas a Tavily y al modelo.
- `tools`, `model` y `permissions` **reemplazan**, no amplían.
- Permisos: gana la primera coincidencia; el orden importa.
- En `StateBackend` los archivos viven en el estado: si el script no los copia, no existen en disco.
- Los nombres de archivo de la fuente son inconsistentes (`m4_2_newsletter_agent.py` / `m4.2_run_newsletter.py`): verifica las rutas reales en tu repositorio.

### 2.8 📝 Ejercicios opcionales (derivados)

Añade un quinto género a `TOP_GENRES`; cambia el `model` del investigador y compara coste/calidad; revisa un `sources.md` y confirma que el segmento final no copia material crudo.

### 📌 Conceptos de la Lección 2

| Concepto | Idea clave | Código |
|---|---|---|
| Subagente | Diccionario con `name`, `description` y, normalmente, `system_prompt` | `subagents=[genre_researcher]` |
| Herencia | `tools`/`model`/`permissions` **reemplazan**; `system_prompt` no se hereda | — |
| Permisos por agente | Primera coincidencia gana; el `allow` específico antes del `deny` general | `FilesystemPermission(…)` |
| Cuarentena de contexto | Crudo a archivos; al principal solo el segmento | `/research/<género>/sources.md` |
| `StateBackend` | Los archivos no llegan a disco solos | volcar `result["files"]` |
| `general-purpose` | Subagente de respaldo; único que hereda skills | — |

---

## Lección 3 · Subagentes dinámicos

> ⚠️ Los archivos de laboratorio y *homework* (`m4_3_manuscript_agent.py`, `m4.3_homework.py`, `m4.3_run_manuscript.py`) **no aparecen en la página**: aquí van sus nombres e instrucciones; el código está en el repositorio. Los fragmentos de esta guía son una **reconstrucción propia** con un manuscrito sintético más pequeño.

### 3.1 🎓 Qué aprenderás

- Por qué delegar 1 000 elementos turno a turno falla, y cómo lo resuelve la **orquestación programática**.
- Que `task()` dentro del intérprete es la misma tool `task` del agente principal.
- Configurar `CodeInterpreterMiddleware` para habilitar subagentes dinámicos.
- Reconocer los patrones de orquestación y cuándo usar dinámicos frente a un equipo normal.

### 3.2 🎓 De un subagente a muchos

- **Delegación clásica:** el modelo llama a `task` una vez por subagente. Funciona con listas cortas (4 géneros).
- **Problema a escala:** con 1 000 transcripciones el modelo debe llevar la cuenta → vuelve el *context rot*. Sin ayuda, se niega, trocea confiando en su memoria o lanza lotes de ~20: nada garantiza cobertura total.

### 3.3 🎓 Orquestación programática

El modelo **escribe un script** que llama a los subagentes (bucles, condiciones, concurrencia) y corre en un **intérprete ligero**.

```text
# el modelo enumera cada elemento y tiene que recordar dónde va
task(description="summarize transcript 1 of 1,000")
task(description="summarize transcript 2 of 1,000")
# ...nada garantiza que llegue a la transcripción 1,000...
```

```text
# escrito una vez, ejecutado por código: el bucle es la garantía, no la memoria del modelo
for transcript in transcripts:
    task(description=f"summarize {transcript}")
```

`task()` es el mismo; **cambia dónde vive la decisión de seguir** (modelo frente a código). **Dynamic subagents** = subagentes despachados por código.

**Garantías:**

| Propiedad | Significado |
|---|---|
| **Cobertura determinista a escala** | `for batch in batches` toca todos los lotes; un modelo turno a turno puede parar en 75 de 500 |
| **Orquestación compleja fiable** | Ramas, paralelismo o secuencia según la tarea |

### 3.4 🎓 `task()` dentro del intérprete

- Con subagentes configurados, el intérprete expone una función global `task()`; cada llamada crea una **invocación nueva y aislada** (equivalente de PTC para subagentes).
- ⚠️ **Gobernanza:** `interrupt_on` solo pausa las tool calls que el modelo hace **directamente**. Las `task()` dentro de un `eval` **no pasan por ese filtro**. Para exigir aprobación antes de orquestar, aplícala a la **tool `eval`**. El `interrupt_on` dentro de la especificación de un subagente sí aplica.

> 📘 **Ampliación (leída del prompt que inyecta `langchain-quickjs 0.3.10` y comprobada con modelo simulado).**
> - **La firma real en JavaScript** es `await task({ description, subagentType, label, responseSchema })`: un solo objeto, con `subagentType` **obligatorio** (en la tool normal es `subagent_type`) y `label` opcional (solo para la interfaz de progreso). Devuelve una promesa; con `responseSchema` el valor llega ya tipado y no hay que hacer `JSON.parse`.
> - **El intérprete no puede leer archivos ni usar la red** («no built-in filesystem, network…»). Por eso el orquestador debe **localizar** el trabajo con sus propias tools (por ejemplo, `grep` para encontrar los encabezados de capítulo) y pasar a cada subagente *dónde* mirar (archivo y rango de líneas), no el contenido.
> - **Límites por defecto:** `timeout=5.0` s por llamada a `eval` y 64 MiB de memoria. Con un subagente simulado que tardaba 7 s dentro del `eval`, la llamada **no** fue cortada por el tiempo, así que el tiempo de espera de `task()` no parece contar para ese límite; el curso no lo detalla. También hay un tope de **32 subagentes concurrentes por intérprete** (el resto espera).
> - **Aprobación:** el prompt lo confirma con las mismas palabras que el curso. Con `interrupt_on={"eval": …}` y un `checkpointer`, el agente se pausó **antes** del `eval` con la petición `eval` en `interrupts`, y al aprobar se ejecutaron las `task()` del script.

### 3.5 🎓 Activación: la palabra «workflow»

- Activados **por defecto** (`CodeInterpreterMiddleware(subagents=True)`); se desactivan con `subagents=False`.
- La palabra **«workflow»** en el prompt es el disparador: el middleware inyecta la instrucción de escribir código que despache subagentes con `task()`. Para delegación directa, redacta **sin** «workflow».
- La **forma** (rama, fan-out, bucle…) la decide el modelo en cada ejecución → puede variar entre runs. Para resultados consistentes, descríbela en el system prompt o empaqueta ejemplos en un **skill** ([Módulo 3](../03-Modulo-3-Gestion-de-Contexto/03-Modulo-3-Gestion-de-Contexto-ESTUDIO.md)).

> 📘 **Ampliación (comprobada con `langchain-quickjs 0.3.10`).** La instrucción sobre «workflow» **va siempre** en el prompt de sistema (el texto es idéntico con y sin la palabra en la petición): una sección «When the user asks for a "workflow"» dice que, si la petición del usuario menciona un *workflow*, hay que repartir el trabajo entre subagentes en lugar de hacerlo todo uno mismo. Lo que la dispara es, pues, **la palabra en tu mensaje**.

### 3.6 🎓 Equipo normal frente a dinámicos

| Aspecto | Equipo de subagentes (N pequeño y fijo) | Subagentes dinámicos (N grande o variable) |
|---|---|---|
| Ejemplo | 4 géneros, un revisor, un analista | 1 000 transcripciones |
| Quién enumera | El modelo (cabe en el contexto) | El código |
| Riesgo | Ninguno relevante | Perder la cuenta |
| Cuándo | Delegación **por rol** | Fan-out sobre colecciones **grandes y uniformes** |

### 3.7 🎓 Seis patrones de orquestación

| Patrón | Forma | Cuándo | Ejemplo |
|---|---|---|---|
| **Clasificar y actuar** | Enrutar cada ítem a un especialista según su tipo | Entradas mixtas | Tickets, logs, feedback |
| **Fan-out y síntesis** | Misma tarea en paralelo y luego combinar | Trabajo uniforme e independiente | Revisión de código en un directorio |
| **Verificación adversarial** | Encontrar y verificar de forma independiente antes de conservar | Los falsos positivos son caros | Auditorías de seguridad |
| **Generar y filtrar** | Producir varias opciones, puntuar, quedarse con las mejores | Conviene generar varias y puntuar | Títulos, propuestas de corrección |
| **Torneo** | Comparaciones de dos en dos; avanzan los ganadores | Criterios subjetivos/relativos | Reescrituras de estilo |
| **Bucle hasta agotar** | Repetir hasta que una pasada no encuentre nada nuevo | Alcance desconocido | Todos los bugs de un repo |

Configuración de subagentes por patrón (`create_deep_agent(..., subagents=subagents)`); las descripciones se dejan en inglés como en el curso, porque son las que lee el modelo para elegir:

```python
# Clasificar y actuar
clasificar_y_actuar = [
    {"name": "bug-fixer", "description": "Fixes reported bugs."},
    {"name": "feature-analyst", "description": "Analyzes feature requests."},
    {"name": "support-agent", "description": "Answers general support questions."},
]

# Fan-out y síntesis
fan_out = [{"name": "reviewer", "description": "Reviews one file for authentication issues."}]

# Verificación adversarial
verificacion = [
    {"name": "reviewer", "description": "Audits code and reports findings."},
    {"name": "verifier", "description": "Independently confirms or refutes one finding."},
]

# Generar y filtrar
generar_y_filtrar = [
    {"name": "generator", "description": "Drafts one candidate option."},
    {"name": "scorer", "description": "Scores a candidate from 0-10."},
]

# Torneo
torneo = [
    {"name": "writer", "description": "Writes one candidate rewrite."},
    {"name": "judge", "description": "Compares two candidates and picks the better one."},
]

# Bucle hasta agotar
bucle = [{"name": "finder", "description": "Searches for findings not already collected."}]

for nombre, equipo in {
    "clasificar_y_actuar": clasificar_y_actuar, "fan_out": fan_out, "verificacion": verificacion,
    "generar_y_filtrar": generar_y_filtrar, "torneo": torneo, "bucle": bucle,
}.items():
    print(nombre, [s["name"] for s in equipo])
```

> 📘 **Ampliación (comprobada con `deepagents 0.7.32`).** Estos diccionarios tienen solo `name` y `description` (como en el curso). Para que funcionen de verdad conviene añadir a cada uno un `system_prompt` (si se omite, el subagente usa un prompt vacío) y, si tiene que producir datos para el siguiente paso del script, un `response_format`.

Ilustración del fan-out (del curso, **no** es un script ejecutable de Python: el agente real lo escribe en JavaScript dentro del intérprete; aquí con la sintaxis simplificada de la lección):

```text
files = glob("src/routes/**/*.ts")
reviews = [
    task(description=f"Review {file} for authentication issues. Cite line numbers.",
         subagent_type="reviewer")
    for file in files
]
```

El mismo fan-out con la sintaxis **real** del intérprete en `0.7.32` (JavaScript):

```javascript
const files = ["/src/routes/a.ts", "/src/routes/b.ts"]; // localizados antes con glob/grep
const reviews = await Promise.all(files.map(async (file) => ({
  file,
  result: await task({
    description: "Review " + file + " for authentication issues. Cite line numbers.",
    subagentType: "reviewer",
  }),
})));
JSON.stringify(reviews);
```

### 3.8 🎓 *Recursive Language Models* (RLM)

- Idea: dividir un contexto largo en trozos, llamar a cada uno y combinar, recursando en los que sigan siendo grandes.
- Deep Agents despacha **agentes completos** en vez de recursar sobre la misma llamada → el término de LangChain es ***recursive agents* (RA)**. El paper (Zhang, Kraska, Khattab, MIT CSAIL) reporta entradas «hasta dos órdenes de magnitud» por encima de la ventana de contexto.
- Prueba de humo del curso en **OOLONG** (preliminar, sin ajustar):

| Contexto | Sin intérprete | Con intérprete |
|---|---|---|
| 64k tokens | 0.58 | 0.67 |
| 128k tokens | 0.44 | 0.79 |

### 3.9 💻 Instalación y configuración

Requisitos: Python **3.11+** (intérprete en beta).

```bash
pip install -U "deepagents[quickjs]"
```

```python
import os

from langchain_openai import ChatOpenAI
from langchain_quickjs import CodeInterpreterMiddleware

from deepagents import create_deep_agent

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

```text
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

> ⚠️ Instalar con `curl … | bash` ejecuta un script descargado: revísalo antes. No se ha probado aquí.

### 3.10 💻 Laboratorio · «The Corrupted Trojan War Manuscript» (versión reducida)

**Enunciado del curso:** un editor insertó **14 oraciones anacrónicas** en una traducción de dominio público de la *Ilíada*, la *Odisea* y la *Eneida*. Corpus de **60 libros** (~2 MB), demasiado grande para el contexto. Objetivo: encontrarlas todas.

- Archivos del curso: `python/m4/data/epic_corpus.txt` (corpus) y `epic_corpus_key.json` (clave de autoevaluación). Libros separados por `=== EPIC BOOK N ===`. **No forman parte del material de esta carpeta.**
- **`python/m4/m4_3_manuscript_agent.py`:** agente principal con `CodeInterpreterMiddleware` y **un** subagente `book-scanner`; `FilesystemBackend` de **solo lectura** limitado a ese archivo; el prompt pide escribir un workflow que lea el manuscrito, lo divida en 60 libros y despache **un `book-scanner` por libro**. El corpus completo **nunca** entra en el contexto del principal; solo listas cortas de hallazgos.
- **Coste:** usa un modelo barato (Haiku o Nemotron); con Sonnet como principal, una ejecución completa cuesta **≈ 2–3 $**.

```bash
uv sync
uv run python m4/m4.3_run_manuscript.py     # en el repositorio del curso; 5–10 min
```

**Duración (curso): 5–10 min** (60 llamadas reales a subagentes; no está colgado). El script imprime el informe agrupado por libro y se **autoevalúa** contra `epic_corpus_key.json`: **la línea de autoevaluación es la que indica si salió bien**, no el total del informe.

🔍 **Salida esperada (curso):** 14 oraciones en 11 libros (5 Ilíada, 5 Odisea, 4 Eneida) y última línea **`self-check 14/14`**. Ejemplos de anacronismos: máquina expendedora, reloj inteligente, busca, camión de comida, feed de podcast, estado en redes sociales, teléfono sin señal, canción con anuncios, cafetera de espresso, mapas online, semáforo, pronóstico del tiempo.

**Interpretación (curso):**
- **> 14:** normal (frases extrañas pero reales de las traducciones, p. ej. «picnic» en Odisea 11 o «station hand» en el libro 17).
- **< 14:** un subagente no encontró la oración de su libro: límite normal de recuerdo del modelo, no un libro omitido (la cobertura de 60 llamadas está garantizada).

**Versión reducida de esta guía (reconstrucción propia).** Como el corpus del curso no está en el material, este fragmento fabrica un manuscrito sintético de 8 capítulos con 5 frases anacrónicas insertadas y reproduce la estructura del laboratorio: agente principal con intérprete, **un** subagente escáner, sistema de archivos de **solo lectura** y una autoevaluación contra la clave.

```python
import tempfile
from pathlib import Path

from langchain_quickjs import CodeInterpreterMiddleware

from deepagents import FilesystemPermission, create_deep_agent
from deepagents.backends import FilesystemBackend

from models import model, strong_model

FRASES = [
    "{n} cruzó la llanura al amanecer con la lanza al hombro.",
    "Los heraldos anunciaron que el consejo se reuniría al caer la tarde.",
    "{n} ofreció un cordero a los dioses antes de partir.",
    "El viento del norte hinchó las velas y las naves salieron del puerto.",
]
NOMBRES = ["Laertes", "Casandra", "Hécuba", "Néstor"]
CLAVE = {  # capítulo → frases anacrónicas insertadas
    2: ["Sacó el teléfono móvil y consultó el mapa antes de cruzar el puente."],
    4: ["Compró un café en la máquina expendedora junto a la muralla."],
    6: ["Publicó una foto de la batalla en sus redes sociales."],
}

bloques = []
for capitulo in range(1, 9):
    frases = [FRASES[(capitulo + k) % 4].format(n=NOMBRES[(capitulo + k) % 4]) for k in range(6)]
    for intrusa in CLAVE.get(capitulo, []):
        frases.insert(3, intrusa)
    bloques.append(f"=== CAPÍTULO {capitulo} ===\n" + "\n".join(frases))

raiz = Path(tempfile.mkdtemp(prefix="m4_manuscrito_"))
(raiz / "manuscrito.txt").write_text("\n\n".join(bloques) + "\n", encoding="utf-8")

PROMPT_ESCANER = (
    "Eres un escáner de capítulos. Lee SOLO el rango de líneas que te indican de /manuscrito.txt "
    "(read_file con offset y limit) y devuelve únicamente las frases anacrónicas que encuentres, "
    "citadas literalmente, o «ninguna». Responde en español."
)
PROMPT_PRINCIPAL = (
    "Eres un editor que revisa un manuscrito corrupto con frases ANACRÓNICAS. El manuscrito está en "
    "/manuscrito.txt y NO debes leerlo entero.\n"
    "1. Usa grep para localizar los encabezados «=== CAPÍTULO» y sus números de línea.\n"
    "2. En eval construye la lista de capítulos con su rango de líneas.\n"
    "3. Despacha UN escáner por capítulo con task() (subagentType: escaner-capitulos), en paralelo.\n"
    "4. Entrega los hallazgos agrupados por capítulo. Responde en español."
)

escaner = {
    "name": "escaner-capitulos",
    "description": "Lee un rango de líneas del manuscrito y devuelve las frases anacrónicas.",
    "system_prompt": PROMPT_ESCANER,
    "model": model,  # modelo barato para los escáneres
}

agent = create_deep_agent(
    model=strong_model,
    system_prompt=PROMPT_PRINCIPAL,
    backend=FilesystemBackend(root_dir=str(raiz), virtual_mode=True),
    permissions=[FilesystemPermission(operations=["write"], paths=["/**"], mode="deny")],  # solo lectura
    middleware=[CodeInterpreterMiddleware()],
    subagents=[escaner],
)

result = agent.invoke(
    # «workflow» es la palabra que activa la orquestación en código
    {"messages": [{"role": "user", "content": "Ejecuta un workflow que encuentre todas las frases anacrónicas del manuscrito."}]},
    config={"configurable": {"thread_id": "m4-manuscrito"}},
)
respuesta = result["messages"][-1].text
print(respuesta)

esperadas = [f for frases in CLAVE.values() for f in frases]
claves = ["teléfono móvil", "máquina expendedora", "redes sociales"]
print(f"self-check {sum(1 for c in claves if c in respuesta.lower())}/{len(esperadas)}")
```

🔍 **Qué observar:** el principal hace `grep` para saber dónde empieza cada capítulo y un **único `eval`** que despacha un escáner por capítulo; el manuscrito completo no entra en su contexto. El número de `task()` lo fija el **bucle**, no la memoria del modelo.

> 📘 **Ampliación (comprobada con un modelo simulado).** Con un orquestador simulado que lanza un `eval` con `Promise.all` sobre 8 capítulos, cada `task()` creó un escáner aislado y el script devolvió los hallazgos de los capítulos 2, 4, 6 y 7 (`5/5`). Eso demuestra la **mecánica**; con un modelo real puedes obtener menos (límite de recuerdo del modelo) o más (falsos positivos), como explica la interpretación del curso.

### 3.11 📝 Quiz (respuestas — todas **B**)

1. ¿Por qué importa más la orquestación en código al crecer las unidades de trabajo? → **B**: ventanas finitas y resumir pierde información; un bucle garantiza procesar todos.
2. ¿Qué hace `task()` en el intérprete? → **B**: llama al mismo tool `task`, creando un subagente completo con tools y estado aislados.
3. ¿Qué hace que el agente escriba código de orquestación? → **B**: la palabra «workflow» activa una instrucción del sistema.
4. ¿Qué describe mejor a un subagente despachado por `task()`? → **B**: un agente completo con tools y estado propios (*recursive agent*).
5. ¿Dos beneficios de orquestar en código? → **B**: cobertura determinista + orquestación compleja fiable.

### 3.12 📝 Homework · «Write Your Own Dynamic Subagent Workflow»

**Archivo del curso:** `python/m4/m4.3_homework.py` (solución del curso: `m4.3_homework_filled.py`, registro de tickets de soporte buscando quejas de facturación).

Repite la forma del laboratorio con un escenario propio: un corpus sintético en secciones etiquetadas y un subagente que busca algo distinto a anacronismos. Ideas: un cuento de Sherlock Holmes por capítulos (pistas que menciona y nunca explica), un guion por escenas (líneas que no cuadran con el personaje), un clásico corrupto con otro tipo de error (unidades, nombres cambiados, incoherencias).

- **TODO 1:** escribe un corpus propio (una sola cadena) con **≥ 5 secciones** y un formato de encabezado consistente (como `=== EPIC BOOK N ===`).
- **TODO 2:** escribe (a) el prompt del escáner de secciones y (b) el prompt del principal, que ejecute un workflow dividiendo el corpus y despachando **un escáner por sección**.

Esqueleto orientativo (**no es del curso**; los `TODO` son para que los rellenes tú):

```python
import tempfile
from pathlib import Path

from langchain_quickjs import CodeInterpreterMiddleware

from deepagents import FilesystemPermission, create_deep_agent
from deepagents.backends import FilesystemBackend

from models import model, strong_model

CORPUS = "\n\n".join(f"=== SECCIÓN {n} ===\nTODO texto de la sección {n}" for n in range(1, 6))  # TODO 1
SCANNER_PROMPT = "TODO qué debe buscar el escáner en SU sección y cómo devolverlo. Responde en español."  # TODO 2a
MAIN_PROMPT = "TODO workflow: localizar secciones con grep, despachar un escáner por sección con task() y reunir los hallazgos."  # TODO 2b

raiz = Path(tempfile.mkdtemp(prefix="m4_hw_"))
(raiz / "corpus.txt").write_text(CORPUS, encoding="utf-8")

agent = create_deep_agent(
    model=strong_model,
    system_prompt=MAIN_PROMPT,
    backend=FilesystemBackend(root_dir=str(raiz), virtual_mode=True),
    permissions=[FilesystemPermission(operations=["write"], paths=["/**"], mode="deny")],
    middleware=[CodeInterpreterMiddleware()],
    subagents=[{
        "name": "section-scanner",
        "description": "Escanea UNA sección del corpus y devuelve lo que se le pide.",
        "system_prompt": SCANNER_PROMPT,
        "model": model,
    }],
)
result = agent.invoke(
    {"messages": [{"role": "user", "content": "Ejecuta un workflow sobre /corpus.txt."}]},
    config={"configurable": {"thread_id": "m4-hw"}},
)
print(result["messages"][-1].text)
```

**Extensión opcional · verificación adversarial.** Añade un segundo subagente **`finding-verifier`** junto a `section-scanner`; recibe **un hallazgo a la vez** y lo confirma o refuta. Reescribe `MAIN_PROMPT` en dos etapas: (1) un `section-scanner` por sección con salida estructurada, (2) un `finding-verifier` por hallazgo con su propia salida estructurada; reporta solo los **confirmados**. Comprueba en la traza que se despacharon ambas etapas; si el modelo se saltó la verificación, afina `MAIN_PROMPT`.

```python
from pydantic import BaseModel

from models import model


class Hallazgos(BaseModel):
    """Frases sospechosas encontradas en una sección."""

    frases: list[str]


class Veredicto(BaseModel):
    """Veredicto sobre un hallazgo concreto."""

    confirmado: bool
    motivo: str


section_scanner = {
    "name": "section-scanner",
    "description": "Escanea UNA sección y devuelve las frases sospechosas.",
    "system_prompt": "Busca frases anacrónicas en tu sección. Responde en español.",
    "model": model,
    "response_format": Hallazgos,  # en deepagents 0.7.32 el campo se llama response_format (no response_schema)
}
finding_verifier = {
    "name": "finding-verifier",
    "description": "Confirma o refuta UN hallazgo de forma independiente.",
    "system_prompt": "Comprueba de forma independiente si la frase es realmente anacrónica. Responde en español.",
    "model": model,
    "response_format": Veredicto,
}
print([s["name"] for s in (section_scanner, finding_verifier)])
```

### 3.13 ⚠️ Problemas frecuentes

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
| El script de `eval` intenta leer el archivo | El intérprete no tiene sistema de archivos: localiza con `grep`/`glob` y pasa rutas al subagente |

### 3.14 💻 Gobernanza · aprobar el `eval` antes de orquestar

Fragmento **propio** (no es del curso) que aplica la regla de la sección 3.4: la aprobación se pone en `eval`.

```python
from langchain_quickjs import CodeInterpreterMiddleware
from langgraph.checkpoint.memory import MemorySaver
from langgraph.types import Command

from deepagents import create_deep_agent

from models import model

agent = create_deep_agent(
    model=model,
    middleware=[CodeInterpreterMiddleware()],
    subagents=[{"name": "escaner", "description": "Escanea un fragmento.", "system_prompt": "Responde en español."}],
    interrupt_on={"eval": {"allowed_decisions": ["approve", "reject"]}},  # el `task()` del script no pasa por aquí
    checkpointer=MemorySaver(),
)
config = {"configurable": {"thread_id": "m4-gobernanza"}}
result = agent.invoke(
    {"messages": [{"role": "user", "content": "Ejecuta un workflow que escanee los fragmentos."}]},
    config=config,
    version="v2",
)
while result.interrupts:  # una pausa por cada `eval` que el modelo quiera ejecutar
    for peticion in result.interrupts[0].value["action_requests"]:
        print("Se pide aprobar:", peticion["name"], str(peticion["args"].get("code", ""))[:120])
    result = agent.invoke(Command(resume={"decisions": [{"type": "approve"}]}), config=config, version="v2")
print(result.value["messages"][-1].text)
```

**Referencias del curso:** Paper [Recursive Language Models](https://arxiv.org/abs/2512.24601) · Blog: [Introducing Dynamic Subagents](https://www.langchain.com/blog/introducing-dynamic-subagents-in-deep-agents) · [Cómo usar RLMs](https://www.langchain.com/blog/how-to-use-rlms-in-deep-agents) · Docs: [Subagents](https://docs.langchain.com/oss/python/deepagents/subagents) · [dcode](https://docs.langchain.com/oss/python/deepagents/code/overview) · Lecciones relacionadas: Intérprete (Módulo 2), HITL (Módulo 1), Skills (Módulo 3).

### 📌 Conceptos de la Lección 3

| Concepto | Idea clave | Código |
|---|---|---|
| Orquestación programática | El **bucle** (código) garantiza la cobertura, no la memoria del modelo | `task()` dentro de `eval` |
| `task()` en JavaScript | Mismo `task`; objeto con `description` y `subagentType` | `await task({description, subagentType})` |
| «workflow» | La palabra en tu petición activa la orquestación en código | — |
| Intérprete | Sin archivos ni red: el orquestador localiza y los subagentes leen | `grep` + rangos de líneas |
| Gobernanza | `interrupt_on` no cubre `task()` dentro de `eval`: protege `eval` | `interrupt_on={"eval": …}` |
| Patrones | Clasificar, fan-out, verificación, generar y filtrar, torneo, bucle | Seis listas de `subagents` |

---

## Resumen del Módulo 4

### Chuleta de consulta rápida

| Quiero… | Escribo… |
|---|---|
| Una lista de tareas visible | `middleware=[TodoListMiddleware()]` → tool `write_todos`; `result["todos"]` |
| Delegar trabajo pesado fuera del contexto | `subagents=[{"name", "description", "system_prompt", …}]` → el principal usa `task` |
| Que el subagente vea la conversación | `"mode": "fork"` (experimental; no admite `skills` propias) |
| Un subagente con su propia tool y modelo | `"tools": [...]`, `"model": ...` (**reemplazan**, no amplían) |
| Limitar dónde escribe cada agente | `"permissions": [FilesystemPermission(…)]` (primera coincidencia gana) |
| Aislar el material crudo | Que el subagente lo guarde con `write_file` en `/research/…` y devuelva solo el resumen |
| Sacar a disco los archivos de `StateBackend` | Recorrer `result["files"]` y escribir `archivo["content"]` |
| Procesar una colección grande sin perder la cuenta | `CodeInterpreterMiddleware()` + la palabra «workflow» en la petición |
| Despachar subagentes desde JavaScript | `await task({description, subagentType})` |
| Exigir aprobación antes de orquestar | `interrupt_on={"eval": …}` + `checkpointer` |
| Salida estructurada de un subagente | `"response_format": MiEsquema` (en 0.7.32) |

### Trampas frecuentes

| ⚠️ Trampa | Causa / solución |
|---|---|
| No aparece `write_todos` | Falta `TodoListMiddleware` |
| El subagente no conoce lo hablado | Está aislado: pasa el contexto en la descripción o usa `fork` |
| `tools`/`model`/`permissions` «no suman» | **Reemplazan** lo heredado |
| El subagente no tiene prompt | `system_prompt` no se hereda; si se omite, es vacío |
| El boletín no aparece en disco | `StateBackend` no escribe: vuelca `result["files"]` |
| Allow/deny en orden equivocado | Gana la primera coincidencia |
| El principal delega uno a uno en una colección enorme | Falta «workflow» o el intérprete |
| Orquesta cuando querías delegar | Quita «workflow» de la petición |
| `interrupt_on` no frena las `task()` del script | Aprobación en `eval` |
| El script de `eval` no puede leer el archivo | El intérprete no tiene sistema de archivos |
| `response_schema` no funciona | En 0.7.32 es `response_format` |

### ✅ Lista de comprobación

- [ ] Vídeo «Module 4: Introduction» visto
- [ ] Lección 1: quiz de delegación (4/4) y laboratorio de aislamiento
- [ ] Lección 2: boletín generado (`newsletter.html` + 4 `sources.md`) y quiz
- [ ] Lección 3: laboratorio del manuscrito (autoevaluación), quiz y *homework*
- [ ] Ejemplo final ejecutado y modificado
- [ ] Encuesta de feedback del Módulo 4

---

## Ejemplo final integrador del Módulo 4

Un único programa, **Redacción con equipo de subagentes y revisión masiva**, que reúne todo lo explicado en este documento. Está guardado también como archivo ejecutable: `04-Modulo-4-Ejemplo-Final.py` (misma carpeta).

### Qué lección se aplica en cada parte

| Parte del código | Lección | Concepto |
|---|---|---|
| `MODELO`, `MODELO_FUERTE` + `crear_modelo()` | M1 · 3 | Modelo barato para subagentes y más capaz para quien coordina |
| `demo_planificacion()` | 1 | `TodoListMiddleware` y `result["todos"]` |
| `ventas_por_genero` + `demo_delegacion()` | 1 | Subagente con su tool; el principal solo recibe el `ToolMessage` de `task` |
| `demo_fork()` | 1 | Subagente aislado frente a `mode="fork"` |
| `PERMISOS_INVESTIGADOR`, `PERMISOS_EDITOR`, `crear_equipo_boletin()` | 2 | `genre-researcher`, permisos por agente, herencia/sustitución |
| `exportar_archivos()` + `ejecutar_boletin()` | 2 | Volcado de `result["files"]` y medida de la cuarentena de contexto |
| `demo_equipo()` / `demo_equipo_web()` | 2 | Boletín con datos de Chinook (sin web) o con Tavily |
| `generar_manuscrito()` + `demo_dinamicos()` | 3 | Orquestación en código con `task()` dentro de `eval`; autoevaluación |
| `--aprobar-eval` | 3 | `interrupt_on` aplicado a `eval` |

### Código completo

```python
"""
EJEMPLO FINAL DEL MÓDULO 4 · Redacción con equipo de subagentes y revisión masiva
====================================================================================

Un único programa que reúne TODO lo explicado en el Módulo 4 del curso
«Introduction to Deep Agents»:

    Lección 1 · Planificación (write_todos) ..................... ``demo_planificacion``
                Delegación y aislamiento de contexto (task) ..... ``demo_delegacion``
                Modo fork (experimental) ........................ ``demo_fork``
    Lección 2 · Equipo de subagentes: boletín de ventas ......... ``demo_equipo``
                (mismo equipo con búsqueda web de Tavily) ....... ``demo_equipo_web``
    Lección 3 · Subagentes dinámicos: manuscrito corrupto ....... ``demo_dinamicos``

Requisitos
----------
* Clave del modelo en el ``.env`` de la raíz de LangChainAcademy
  (``ANTHROPIC_API_KEY`` por defecto; ver las constantes ``MODELO`` y ``MODELO_FUERTE``).
* Paquetes: deepagents, langchain, langchain-anthropic, langgraph, langchain-quickjs,
  markdown, nh3, python-dotenv. Para ``equipo-web``: tavily-python.
* ``Chinook.db`` en ``resources/`` (o en la carpeta ``resources/`` del curso 1) para
  ``delegacion`` y ``equipo``. Si falta, esas demos se omiten.
* Solo ``equipo-web``: ``TAVILY_API_KEY``. Si falta, la demo se omite.

Qué escribe en disco
--------------------
``equipo`` y ``equipo-web`` copian los archivos del estado del agente (el boletín en HTML
y las notas crudas de cada investigador) a la carpeta ``salida/`` junto a este archivo,
porque ``StateBackend`` no escribe nada en disco por sí solo (Lección 2).

Otro proveedor (por ejemplo, tu configuración con DeepSeek)
-----------------------------------------------------------
Cambia ``MODELO`` y ``MODELO_FUERTE`` por ``"deepseek:deepseek-chat"`` (requiere
``pip install langchain-deepseek`` y ``DEEPSEEK_API_KEY``). Los subagentes dinámicos
exigen que el modelo escriba JavaScript correcto para ``eval`` y use ``task()``: con
modelos pequeños es normal que falle (el curso usa un modelo barato pero capaz).

Uso (desde cualquier carpeta)
-----------------------------
    python 04-Modulo-4-Ejemplo-Final.py                     # todas (omite lo que falte)
    python 04-Modulo-4-Ejemplo-Final.py planificacion fork  # varias
    python 04-Modulo-4-Ejemplo-Final.py dinamicos --aprobar-eval   # pide aprobar el eval
    # demos: planificacion | delegacion | fork | equipo | equipo-web | dinamicos
"""

import json
import os
import sqlite3
import sys
import tempfile
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional
from uuid import uuid4

from dotenv import load_dotenv
from langchain.agents.middleware import TodoListMiddleware
from langchain.chat_models import init_chat_model
from langchain_core.tools import tool
from langgraph.checkpoint.memory import MemorySaver
from langgraph.types import Command

from deepagents import FilesystemPermission, create_deep_agent
from deepagents.backends import FilesystemBackend

load_dotenv()  # busca el .env hacia arriba desde ESTA carpeta (el de la raíz del repositorio)

# En Windows la consola puede no admitir los emojis o símbolos que a veces
# devuelve el modelo: forzamos UTF-8 (y sustituimos lo imposible) para no fallar.
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

# =============================================================================
# 0. CONFIGURACIÓN
# =============================================================================
# Modelo barato para los subagentes. Alternativas: "openai:gpt-4.1-mini",
# "deepseek:deepseek-chat" (tu configuración; requiere langchain-deepseek).
MODELO = "anthropic:claude-haiku-4-5"
# Modelo más capaz para quien coordina (editor y orquestador). El curso usa su
# ``strong_model`` (Sonnet); aquí se usa el identificador de Sonnet 5.5 de la API.
MODELO_FUERTE = "anthropic:claude-sonnet-5-5"

# Raíz del curso (este archivo vive en una subcarpeta): las rutas a recursos se
# calculan desde AQUÍ, así que el programa funciona lanzado desde cualquier carpeta.
RAIZ_CURSO = Path(__file__).resolve().parent.parent
CANDIDATAS_CHINOOK = [
    RAIZ_CURSO / "resources" / "Chinook.db",
    RAIZ_CURSO / "resources" / "chinook.db",
    RAIZ_CURSO.parent / "1- Introduction to LangChain - Python" / "resources" / "Chinook.db",
]
SALIDA = Path(__file__).resolve().parent / "salida"

GENEROS = ["Rock", "Latin", "Metal", "Alternative & Punk"]  # nombres tal cual están en Chinook


def crear_modelo(nombre: str = MODELO) -> Any:
    """Crea el modelo de chat a partir de una cadena ``"proveedor:modelo"``.

    Args:
        nombre: Cadena ``"proveedor:modelo"`` (interfaz única de LangChain).

    Returns:
        Modelo listo para pasar a ``create_deep_agent(model=...)``.
    """
    return init_chat_model(nombre, timeout=120, max_retries=2)


def buscar_chinook() -> Optional[Path]:
    """Devuelve la ruta de ``Chinook.db`` si existe en alguna ubicación conocida."""
    return next((ruta for ruta in CANDIDATAS_CHINOOK if ruta.exists()), None)


def titulo(texto: str) -> None:
    """Imprime un título de sección legible."""
    print(f"\n===== {texto} =====")


def pregunta(texto: str) -> Dict[str, Any]:
    """Construye la entrada del agente con un mensaje de usuario."""
    return {"messages": [{"role": "user", "content": texto}]}


def hilo_nuevo(prefijo: str = "m4") -> Dict[str, Any]:
    """Configuración con un ``thread_id`` único (el estado del intérprete es por hilo)."""
    return {"configurable": {"thread_id": f"{prefijo}-{uuid4().hex[:8]}"}}


def estado_de(resultado: Any) -> Dict[str, Any]:
    """Devuelve el diccionario de estado, venga de ``invoke`` normal o de ``version="v2"``."""
    return resultado.value if hasattr(resultado, "value") else resultado


def contenido_de(archivo: Any) -> str:
    """Devuelve el texto de un archivo del estado (objeto con ``content``, cadena o lista de líneas)."""
    contenido = archivo.get("content", "") if isinstance(archivo, dict) else archivo
    return "\n".join(contenido) if isinstance(contenido, list) else str(contenido)


# =============================================================================
# 1. HERRAMIENTAS
# =============================================================================
@tool
def ventas_por_genero(genero: str) -> str:
    """Devuelve las pistas más rentables de un género de la tienda Chinook (JSON, solo lectura).

    Args:
        genero: Nombre exacto del género (por ejemplo, "Rock" o "Alternative & Punk").

    Returns:
        Lista JSON con pista, artista, ingresos y unidades vendidas (máximo 40), o un error.
    """
    ruta = buscar_chinook()
    if ruta is None:
        return json.dumps({"error": "No se encuentra Chinook.db"})
    consulta = (
        "SELECT t.Name AS pista, ar.Name AS artista, "
        "ROUND(SUM(il.UnitPrice * il.Quantity), 2) AS ingresos, SUM(il.Quantity) AS unidades "
        "FROM InvoiceLine il JOIN Track t ON t.TrackId = il.TrackId "
        "JOIN Album al ON al.AlbumId = t.AlbumId JOIN Artist ar ON ar.ArtistId = al.ArtistId "
        "JOIN Genre g ON g.GenreId = t.GenreId WHERE g.Name = ? "
        "GROUP BY t.TrackId ORDER BY ingresos DESC, unidades DESC LIMIT 40"
    )
    try:
        # mode=ro: la base de datos se abre en SOLO LECTURA.
        with sqlite3.connect(f"file:{ruta.as_posix()}?mode=ro", uri=True) as conexion:
            cursor = conexion.execute(consulta, (genero,))
            columnas = [c[0] for c in cursor.description]
            return json.dumps([dict(zip(columnas, fila)) for fila in cursor.fetchall()], ensure_ascii=False)
    except Exception as error:  # el agente lee el error y puede corregirse
        return json.dumps({"error": str(error)})


@tool
def internet_search(query: str, max_results: int = 5) -> str:
    """Busca en la web con Tavily y devuelve los resultados como JSON.

    Args:
        query: Consulta de búsqueda.
        max_results: Número máximo de resultados.

    Returns:
        Resultados en JSON o un mensaje de error (por ejemplo, si falta ``TAVILY_API_KEY``).
    """
    clave = os.getenv("TAVILY_API_KEY")
    if not clave:
        return json.dumps({"error": "Falta TAVILY_API_KEY"})
    try:
        from tavily import TavilyClient

        return json.dumps(TavilyClient(api_key=clave).search(query, max_results=max_results), ensure_ascii=False)
    except Exception as error:  # el agente lee el error y decide
        return json.dumps({"error": str(error)})


PLANTILLA_HTML = """<!doctype html>
<html lang="es"><head><meta charset="utf-8"><title>{title}</title>
<style>body{{font-family:system-ui,sans-serif;max-width:46rem;margin:2rem auto;padding:0 1rem;line-height:1.55}}
h1{{border-bottom:2px solid #444}}h2{{margin-top:2rem}}</style></head>
<body>{body}</body></html>
"""


@tool
def markdown_to_html(markdown_text: str, title: str = "Esta semana en la música") -> str:
    """Convierte un boletín en Markdown en una página HTML completa y con estilo.

    Args:
        markdown_text: Boletín en Markdown.
        title: Título de la página.

    Returns:
        Documento HTML completo.
    """
    import markdown as md
    import nh3

    cuerpo = md.markdown(markdown_text, extensions=["tables", "fenced_code"])
    cuerpo = nh3.clean(cuerpo)  # sanea: el texto puede venir de búsquedas web no confiables
    return PLANTILLA_HTML.format(title=title, body=cuerpo)  # la plantilla se considera confiable


# =============================================================================
# 2. LECCIÓN 1 · PLANIFICACIÓN Y DELEGACIÓN
# =============================================================================
def demo_planificacion(modelo: Any, fuerte: Any) -> None:
    """``write_todos``: la lista de tareas es opt-in y se activa con ``TodoListMiddleware``."""
    titulo("Lección 1 · Planificación (TodoListMiddleware → write_todos)")
    agente = create_deep_agent(
        model=modelo,
        middleware=[TodoListMiddleware()],
        system_prompt="Eres un coordinador. Para tareas de varios pasos, planifica con write_todos y ve marcando el progreso. Responde en español.",
    )
    resultado = agente.invoke(
        pregunta(
            "Prepara un plan en cuatro pasos para lanzar un boletín musical semanal "
            "(elegir géneros, recopilar datos, redactar, publicar) y ve marcando cada paso como completado."
        ),
        config=hilo_nuevo("todos"),
    )
    iconos = {"pending": "⬜", "in_progress": "🔄", "completed": "✅"}
    for tarea in resultado.get("todos", []):
        print(f"  {iconos.get(tarea.get('status'), '•')} {tarea.get('content')}")
    if not resultado.get("todos"):
        print("ℹ️ El modelo no llegó a usar write_todos: repite la ejecución o refuerza el prompt.")
    print("🤖", resultado["messages"][-1].text[:300])


def demo_delegacion(modelo: Any, fuerte: Any) -> None:
    """Delegación: el principal NO tiene la tool de datos; la tiene el subagente.

    Comprueba el aislamiento de contexto: el historial del principal solo contiene el
    resultado final del subagente (un ``ToolMessage`` de ``task``), no sus llamadas internas.
    """
    titulo("Lección 1 · Delegación y aislamiento de contexto (tool task)")
    if buscar_chinook() is None:
        print("⚠️ Demo omitida: no se encuentra Chinook.db.")
        return
    analista = {
        "name": "analista-ventas",
        "description": "Analiza las ventas de UN género musical de Chinook y devuelve un resumen conciso.",
        "system_prompt": (
            "Eres un analista de ventas. Usa ventas_por_genero con el género que te indiquen y devuelve "
            "SOLO un resumen de tres líneas: pista líder, artista líder e ingresos totales de las cinco primeras pistas. Español."
        ),
        "tools": [ventas_por_genero],  # sobrescribe: solo el subagente tiene esta tool
    }
    agente = create_deep_agent(
        model=fuerte,
        system_prompt="Eres un coordinador. Delegas el análisis de cada género con la tool task y no analizas datos tú. Responde en español.",
        subagents=[analista],
    )
    resultado = agente.invoke(
        pregunta("Delega en analista-ventas el análisis de los géneros Rock y Metal y compáralos en dos frases."),
        config=hilo_nuevo("deleg"),
    )
    mensajes = resultado["messages"]
    llamadas_task = [m for m in mensajes if m.type == "tool" and m.name == "task"]
    llamadas_datos = [m for m in mensajes if m.type == "tool" and m.name == "ventas_por_genero"]
    print(f"📨 Mensajes en el historial del principal: {len(mensajes)}")
    print(f"🧩 Resultados de subagentes recibidos (ToolMessage de task): {len(llamadas_task)}")
    print(f"🔒 Llamadas a ventas_por_genero visibles en el principal: {len(llamadas_datos)} (esperado: 0)")
    print("🤖", mensajes[-1].text[:400])


def demo_fork(modelo: Any, fuerte: Any) -> None:
    """Modo ``fork`` (experimental): el subagente ve la conversación del padre. Se compara con el aislado."""
    titulo("Lección 1 · Subagente aislado frente a fork (experimental)")
    conversacion = [
        {"role": "user", "content": "Mi proyecto se llama Alfa-7 y es un boletín musical."},
        {"role": "assistant", "content": "Entendido: Alfa-7, un boletín musical."},
        {"role": "user", "content": "Delega en el subagente revisor la pregunta: ¿cómo se llama el proyecto del que hablábamos? Dime lo que responda."},
    ]
    for modo in ("isolated", "fork"):
        revisor = {
            "name": "revisor",
            "description": "Responde preguntas sobre la conversación en curso.",
            "system_prompt": "Eres un revisor. Responde en español y en una frase. Si no sabes algo, dilo.",
            "mode": modo,
        }
        agente = create_deep_agent(model=modelo, subagents=[revisor])
        resultado = agente.invoke({"messages": conversacion}, config=hilo_nuevo("fork"))
        recibido = next((m for m in resultado["messages"] if m.type == "tool" and m.name == "task"), None)
        print(f"[{modo:8}] el subagente respondió: {str(recibido.content)[:200] if recibido else '(no delegó)'}")
    print("ℹ️ Esperado: el aislado no conoce «Alfa-7»; el fork sí (a costa de más contexto).")


# =============================================================================
# 3. LECCIÓN 2 · EQUIPO DE SUBAGENTES (BOLETÍN)
# =============================================================================
PERMISOS_INVESTIGADOR = [
    FilesystemPermission(operations=["read", "write"], paths=["/research/**"], mode="allow"),  # la excepción, PRIMERO
    FilesystemPermission(operations=["write"], paths=["/**"], mode="deny"),                    # lo demás: solo lectura
]
PERMISOS_EDITOR = [
    FilesystemPermission(operations=["write"], paths=["/research/**"], mode="deny"),  # lee la investigación, no la altera
]

TEMAS: Dict[str, Dict[str, str]] = {
    "ventas": {
        "titulo": "Lo más vendido esta semana en Chinook",
        "descripcion": "Investiga las ventas de un género musical de Chinook y escribe un segmento corto.",
        "prompt": (
            "Eres un analista de una tienda de música digital que prepara el boletín semanal.\n"
            "1. Llama UNA vez a ventas_por_genero con el género que te indiquen.\n"
            "2. Guarda la salida COMPLETA y literal con write_file('/research/<genero>/sources.md', ...). No la resumas.\n"
            "3. Solo después escribe un segmento breve (## <Género>, 80-120 palabras, en español) con la pista y el artista líderes.\n"
            "Devuelve SOLO el segmento terminado, sin datos crudos."
        ),
    },
    "web": {
        "titulo": "Esta semana en la música",
        "descripcion": "Investiga las novedades de un género musical en la web y escribe un segmento corto.",
        "prompt": (
            "Eres un periodista musical que investiga un género para el boletín semanal de un distribuidor online.\n"
            "1. Usa internet_search para buscar novedades del género (varias búsquedas).\n"
            "2. Guarda la salida COMPLETA y literal con write_file('/research/<genero>/sources.md', ...). No resumas ni recortes.\n"
            "3. Solo después escribe un segmento breve (## <Género>, 120-180 palabras, en español).\n"
            "Devuelve SOLO el segmento terminado, sin resultados crudos."
        ),
    },
}


def crear_equipo_boletin(modelo: Any, fuerte: Any, herramienta: Any, tema: str) -> Any:
    """Crea el editor (agente principal) y su equipo de investigadores.

    Un solo tipo de subagente (``genre-researcher``): el editor lo delega una vez por género.

    Args:
        modelo: Modelo barato de los investigadores.
        fuerte: Modelo del editor.
        herramienta: Tool de investigación (datos de Chinook o búsqueda web).
        tema: Clave de ``TEMAS`` (``"ventas"`` o ``"web"``).

    Returns:
        Agente editor listo para invocar.
    """
    config = TEMAS[tema]
    investigador = {
        "name": "genre-researcher",
        "description": config["descripcion"] + " Delega un género por llamada.",
        "system_prompt": config["prompt"],  # propio: nunca se hereda
        "tools": [herramienta],             # sobrescribe el conjunto heredado
        "model": modelo,                    # sobrescribe: modelo más barato
        "permissions": PERMISOS_INVESTIGADOR,  # sobrescribe: escritura acotada a /research/**
    }
    prompt_editor = (
        f"Eres el editor del boletín semanal «{config['titulo']}».\n"
        f"Géneros de esta semana: {', '.join(GENEROS)}.\n"
        "1. Para CADA género, delega en genre-researcher con la herramienta task, en paralelo, indicando la carpeta /research/<genero>/.\n"
        "2. Reúne los segmentos. NO investigues tú.\n"
        f"3. Ensambla un Markdown: título «# {config['titulo']}», una frase de introducción y una sección «## <Género>» por género.\n"
        "4. Llama a markdown_to_html y escribe el HTML en /output/newsletter.html.\n"
        "Responde en español."
    )
    return create_deep_agent(
        model=fuerte,
        tools=[markdown_to_html],  # tool que el investigador NO tiene
        system_prompt=prompt_editor,
        subagents=[investigador],
        permissions=PERMISOS_EDITOR,
    )


def exportar_archivos(resultado: Dict[str, Any], destino: Path) -> List[Path]:
    """Copia a disco los archivos del estado (``StateBackend`` no escribe nada por sí solo).

    Args:
        resultado: Respuesta del agente (con la clave ``files``).
        destino: Carpeta raíz de la exportación.

    Returns:
        Rutas de los archivos escritos.
    """
    escritos: List[Path] = []
    for ruta_virtual, archivo in resultado.get("files", {}).items():
        objetivo = destino / ruta_virtual.lstrip("/")
        objetivo.parent.mkdir(parents=True, exist_ok=True)
        objetivo.write_text(contenido_de(archivo), encoding="utf-8")
        escritos.append(objetivo)
    return escritos


def ejecutar_boletin(modelo: Any, fuerte: Any, herramienta: Any, tema: str) -> None:
    """Genera el boletín, lo exporta a ``salida/`` y mide la cuarentena de contexto."""
    agente = crear_equipo_boletin(modelo, fuerte, herramienta, tema)
    resultado = agente.invoke(pregunta("Genera el boletín de esta semana."), config=hilo_nuevo("boletin"))
    destino = SALIDA / tema
    escritos = exportar_archivos(resultado, destino)
    print(f"📂 Archivos copiados del estado a {destino}:")
    for ruta in escritos:
        print(f"   {ruta.relative_to(destino)}  ({ruta.stat().st_size} bytes)")
    crudo = sum(len(contenido_de(a)) for r, a in resultado.get("files", {}).items() if r.startswith("/research/"))
    segmentos = sum(len(str(m.content)) for m in resultado["messages"] if m.type == "tool" and m.name == "task")
    print(f"🧪 Cuarentena de contexto: notas crudas en archivos = {crudo} caracteres; "
          f"lo que recibió el editor de los subagentes = {segmentos} caracteres")
    print("🤖", resultado["messages"][-1].text[:300])


def demo_equipo(modelo: Any, fuerte: Any) -> None:
    """Equipo de investigadores (uno por género) con datos reales de ventas de Chinook."""
    titulo("Lección 2 · Equipo de subagentes: boletín de ventas (Chinook)")
    if buscar_chinook() is None:
        print("⚠️ Demo omitida: no se encuentra Chinook.db.")
        return
    ejecutar_boletin(modelo, fuerte, ventas_por_genero, "ventas")


def demo_equipo_web(modelo: Any, fuerte: Any) -> None:
    """El mismo equipo con la búsqueda web de Tavily (la versión del curso)."""
    titulo("Lección 2 · Equipo de subagentes: boletín con búsqueda web (Tavily)")
    if not os.getenv("TAVILY_API_KEY"):
        print("⚠️ Demo omitida: falta TAVILY_API_KEY.")
        return
    ejecutar_boletin(modelo, fuerte, internet_search, "web")


# =============================================================================
# 4. LECCIÓN 3 · SUBAGENTES DINÁMICOS
# =============================================================================
NOMBRES = ["Laertes", "Casandra", "Hécuba", "Néstor", "Pentesilea", "Eumeo", "Tiresias", "Dido"]
FRASES = [
    "{n} cruzó la llanura al amanecer con la lanza al hombro.",
    "Los heraldos anunciaron que el consejo se reuniría al caer la tarde.",
    "{n} ofreció un cordero a los dioses antes de partir.",
    "El viento del norte hinchó las velas y las naves salieron del puerto.",
    "Una nube de polvo cubrió el campamento durante toda la mañana.",
    "{n} escuchó en silencio el relato del anciano junto al fuego.",
    "Las mujeres tejían en el patio mientras los hombres afilaban las espadas.",
    "El río bajaba crecido y nadie se atrevió a vadearlo hasta el mediodía.",
    "{n} guardó el escudo en la tienda y se tendió a descansar.",
    "Al caer la noche, los vigías encendieron las hogueras de la muralla.",
    "Un mensajero llegó a caballo con noticias del rey.",
    "{n} contó las naves una a una y no halló ninguna perdida.",
]
# Capítulo → frases ANACRÓNICAS insertadas (la «clave» de autoevaluación).
ANACRONISMOS: Dict[int, List[str]] = {
    2: ["Sacó el teléfono móvil y consultó el mapa antes de cruzar el puente."],
    4: ["Compró un café en la máquina expendedora junto a la muralla.",
        "Preparó un espresso con la cafetera de espresso de la tienda."],
    6: ["Publicó una foto de la batalla en sus redes sociales."],
    7: ["Esperó a que el semáforo se pusiera en verde para entrar en la ciudad."],
}
PALABRAS_CLAVE = ["teléfono móvil", "máquina expendedora", "cafetera de espresso", "redes sociales", "semáforo"]
NUM_CAPITULOS = 8


def generar_manuscrito() -> str:
    """Genera un manuscrito sintético de 8 capítulos con frases anacrónicas insertadas.

    Cada capítulo empieza con el encabezado ``=== CAPÍTULO N ===`` (como los libros del
    laboratorio original empiezan con ``=== EPIC BOOK N ===``).

    Returns:
        Texto completo del manuscrito.
    """
    bloques: List[str] = []
    for capitulo in range(1, NUM_CAPITULOS + 1):
        frases = [FRASES[(capitulo * 3 + k) % len(FRASES)].format(n=NOMBRES[(capitulo + k) % len(NOMBRES)]) for k in range(8)]
        for desplazamiento, intrusa in enumerate(ANACRONISMOS.get(capitulo, [])):
            frases.insert(4 + desplazamiento, intrusa)
        bloques.append(f"=== CAPÍTULO {capitulo} ===\n" + "\n".join(frases))
    return "\n\n".join(bloques) + "\n"


PROMPT_ORQUESTADOR = (
    "Eres un editor que revisa un manuscrito corrupto: alguien insertó frases ANACRÓNICAS "
    "(objetos o tecnología que no existían en la época de la historia). El manuscrito está en "
    "/manuscrito.txt y NO debes leerlo entero.\n"
    "1. Usa grep para localizar los encabezados «=== CAPÍTULO» y sus números de línea.\n"
    "2. En el intérprete (eval) construye la lista de capítulos con su rango de líneas.\n"
    "3. Despacha UN escáner por capítulo con task() (subagentType: escaner-capitulos), en paralelo y por lotes de 10, "
    "indicando el archivo y el rango de líneas que debe leer.\n"
    "4. Reúne los hallazgos y entrégalos agrupados por capítulo, con la frase literal. Responde en español."
)
PROMPT_ESCANER = (
    "Eres un escáner de capítulos. Lee SOLO el rango de líneas que te indican de /manuscrito.txt "
    "(read_file con offset y limit) y devuelve únicamente las frases anacrónicas que encuentres, "
    "citadas literalmente, o «ninguna». Sé breve. Responde en español."
)
PETICION_DINAMICOS = "Ejecuta un workflow que encuentre todas las frases anacrónicas del manuscrito y dime en qué capítulo está cada una."


def decisor_automatico(peticion: Dict[str, Any]) -> Dict[str, Any]:
    """Aprueba la petición mostrando antes el código que se va a ejecutar (modo ``--aprobar-eval``)."""
    codigo = str(peticion["args"].get("code", ""))
    print(f"  ⏸ Se pide aprobar `{peticion['name']}`. Código (inicio): {codigo[:160]!r}")
    return {"type": "approve"}


def demo_dinamicos(modelo: Any, fuerte: Any, aprobar_eval: bool = False) -> None:
    """Subagentes dinámicos: el código (no la memoria del modelo) garantiza cubrir todos los capítulos.

    Args:
        modelo: Modelo barato de los escáneres.
        fuerte: Modelo del orquestador.
        aprobar_eval: Si es ``True``, exige aprobación humana ANTES de ejecutar ``eval``
            (``interrupt_on`` no cubre las ``task()`` que ocurren dentro del script).
    """
    titulo("Lección 3 · Subagentes dinámicos (CodeInterpreterMiddleware + task())")
    from langchain_quickjs import CodeInterpreterMiddleware

    raiz = Path(tempfile.mkdtemp(prefix="m4_manuscrito_"))
    try:
        (raiz / "manuscrito.txt").write_text(generar_manuscrito(), encoding="utf-8")
        escaner = {
            "name": "escaner-capitulos",
            "description": "Lee un rango de líneas del manuscrito y devuelve las frases anacrónicas.",
            "system_prompt": PROMPT_ESCANER,
            "model": modelo,
        }
        extra: Dict[str, Any] = {}
        if aprobar_eval:  # la gobernanza hay que ponerla en `eval`, no en `task`
            extra = {"checkpointer": MemorySaver(), "interrupt_on": {"eval": {"allowed_decisions": ["approve", "reject"]}}}
        agente = create_deep_agent(
            model=fuerte,
            system_prompt=PROMPT_ORQUESTADOR,
            backend=FilesystemBackend(root_dir=str(raiz), virtual_mode=True),
            permissions=[FilesystemPermission(operations=["write"], paths=["/**"], mode="deny")],  # solo lectura
            middleware=[CodeInterpreterMiddleware()],  # subagents=True por defecto
            subagents=[escaner],
            **extra,
        )
        config = hilo_nuevo("dinamicos")
        print(f"📖 Manuscrito de {NUM_CAPITULOS} capítulos con {sum(len(v) for v in ANACRONISMOS.values())} frases anacrónicas insertadas.")
        if aprobar_eval:
            resultado = agente.invoke(pregunta(PETICION_DINAMICOS), config=config, version="v2")
            while resultado.interrupts:
                decisiones = [decisor_automatico(p) for p in resultado.interrupts[0].value["action_requests"]]
                resultado = agente.invoke(Command(resume={"decisions": decisiones}), config=config, version="v2")
        else:
            resultado = agente.invoke(pregunta(PETICION_DINAMICOS), config=config)
        estado = estado_de(resultado)
        respuesta = estado["messages"][-1].text
        print("🤖", respuesta[:600])
        evals = sum(1 for m in estado["messages"] for c in (getattr(m, "tool_calls", []) or []) if c["name"] == "eval")
        print(f"📊 Llamadas a eval del orquestador: {evals}")
        halladas = [p for p in PALABRAS_CLAVE if p in respuesta.lower()]
        print(f"✅ Autoevaluación: {len(halladas)}/{len(PALABRAS_CLAVE)} anacronismos mencionados "
              "(puede ser menor: es un límite de recuerdo del modelo, no un capítulo omitido)")
    finally:
        import shutil

        shutil.rmtree(raiz, ignore_errors=True)


# =============================================================================
# 5. PUNTO DE ENTRADA
# =============================================================================
DEMOS: Dict[str, Callable[..., None]] = {
    "planificacion": demo_planificacion,
    "delegacion": demo_delegacion,
    "fork": demo_fork,
    "equipo": demo_equipo,
    "equipo-web": demo_equipo_web,
    "dinamicos": demo_dinamicos,
}


def main(argumentos: Optional[List[str]] = None) -> None:
    """Ejecuta las demos pedidas por línea de comandos (sin argumentos: todas)."""
    argumentos = list(sys.argv[1:] if argumentos is None else argumentos)
    aprobar_eval = "--aprobar-eval" in argumentos
    nombres = [a for a in argumentos if not a.startswith("--")]
    if not nombres or "todo" in nombres:
        nombres = list(DEMOS)
    desconocidas = [n for n in nombres if n not in DEMOS]
    if desconocidas:
        print(f"Demos desconocidas: {desconocidas}. Disponibles: {', '.join(DEMOS)}")
        sys.exit(2)

    modelo = crear_modelo()
    fuerte = crear_modelo(MODELO_FUERTE)
    for nombre in nombres:
        if nombre == "dinamicos":
            demo_dinamicos(modelo, fuerte, aprobar_eval=aprobar_eval)
        else:
            DEMOS[nombre](modelo, fuerte)


if __name__ == "__main__":
    main()
```

### Cómo ejecutarlo

```bash
# desde la carpeta de este módulo (o desde cualquier otra: las rutas se calculan solas)
python 04-Modulo-4-Ejemplo-Final.py                          # todas (omite lo que falte)
python 04-Modulo-4-Ejemplo-Final.py planificacion fork       # solo estas
python 04-Modulo-4-Ejemplo-Final.py equipo                   # boletín con datos de Chinook
python 04-Modulo-4-Ejemplo-Final.py dinamicos --aprobar-eval # pide aprobar el eval antes de orquestar
```

| Demo | Coste / tiempo | Requisitos |
|---|---|---|
| `planificacion`, `fork` | Bajo | Clave del modelo |
| `delegacion` | Bajo–medio | Clave del modelo; `Chinook.db` (si falta, se omite) |
| `equipo` | Medio (4 investigadores + editor) | Clave del modelo; `Chinook.db` |
| `equipo-web` | Medio | Clave del modelo; `TAVILY_API_KEY` (si falta, se omite) |
| `dinamicos` | Medio (8 escáneres + orquestador) | Clave del modelo; `langchain-quickjs` |

🔍 **Qué verás:** `planificacion` imprime la lista de tareas con su estado; `delegacion` termina con «Llamadas a ventas_por_genero visibles en el principal: 0 (esperado: 0)»; `fork` muestra que el aislado no conoce «Alfa-7» y el fork sí; `equipo` copia los archivos a `salida/ventas/` y mide notas crudas frente a lo que recibió el editor; `dinamicos` imprime el informe por capítulo, el número de `eval` y la autoevaluación sobre 5 anacronismos.

⚠️ La respuesta del modelo **varía** entre ejecuciones: si el orquestador no escribe el `eval` o los escáneres se saltan alguna frase, repite o afina el prompt. Con otros proveedores (DeepSeek, Ollama) cambia `MODELO` y `MODELO_FUERTE`; los modelos pequeños fallan más con las tools y con el JavaScript del intérprete. El ejemplo final **no necesita** `models.py` (tiene sus propias constantes).

---

## Fuentes

**Del curso**
- Lecciones de texto y vídeo de la plataforma de LangChain Academy («Introduction to Deep Agents», Módulo 4) y repositorio `langchain-ai/lca-deepagents` (`python/m4/`), recogidos en `_archivo/transcripciones-originales/04-Modulo-4-Subagentes.md`.
- Documentación enlazada por el curso: [Delegation](https://docs.langchain.com/oss/python/deepagents/harness#delegation) · [Subagents](https://docs.langchain.com/oss/python/deepagents/subagents) · [Async subagents](https://docs.langchain.com/oss/python/deepagents/async-subagents) · [Context engineering](https://docs.langchain.com/oss/python/deepagents/context-engineering) · [Backends](https://docs.langchain.com/oss/python/deepagents/backends) · [Tavily](https://docs.tavily.com/) · [dcode](https://docs.langchain.com/oss/python/deepagents/code/overview) · Blog: [Running subagents in the background](https://www.langchain.com/blog/running-subagents-in-the-background) · [Introducing Dynamic Subagents](https://www.langchain.com/blog/introducing-dynamic-subagents-in-deep-agents) · [Cómo usar RLMs en Deep Agents](https://www.langchain.com/blog/how-to-use-rlms-in-deep-agents) · Paper: [Recursive Language Models](https://arxiv.org/abs/2512.24601)

**Verificación de los apartados 📘**
- Comportamiento comprobado ejecutando los paquetes instalados (`deepagents 0.7.32`: `SubAgent`, `create_deep_agent`, tool `task`; `langchain-quickjs 0.3.10`: `CodeInterpreterMiddleware` y el prompt que inyecta; `langchain 1.4.7`: `TodoListMiddleware`) con un modelo simulado. No se han contrastado en esta pasada con una página web de la documentación; los valores y los textos internos pueden cambiar en otras versiones.

**Tu material:** [`../mis-ejemplos/07-Ejemplos-propios-en-espanol-con-DeepSeek.md`](../mis-ejemplos/07-Ejemplos-propios-en-espanol-con-DeepSeek.md) · [`../models.py`](../models.py)

**Anterior:** [Módulo 3 · Gestión de contexto](../03-Modulo-3-Gestion-de-Contexto/03-Modulo-3-Gestion-de-Contexto-ESTUDIO.md) · **Siguiente:** Módulo 5 · Proyecto final (`../05-Modulo-5-Proyecto-Final-Asistente-de-Ventas/05-Modulo-5-Proyecto-Final-Asistente-de-Ventas-ESTUDIO.md`, próximamente en esta reestructuración).

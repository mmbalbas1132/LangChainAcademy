# Ejemplos propios en español · Deep Agents con DeepSeek

> Complemento de los módulos 00–06. Todos los ejemplos usan **tu configuración de modelos (DeepSeek)** y un caso propio en español: un **asistente para un docente de FP** (módulos, alumnado, notas, rúbricas, informes).
> ⚠️ Son ejemplos **escritos por mí a partir de la API vista en el curso**, no copiados del repo. Las firmas pueden variar según la versión de `deepagents`: si algo no encaja, manda `lca-deepagents` y la documentación oficial. Las partes que más conviene verificar llevan 🔍.

## Índice
0. Preparación y `models.py` con DeepSeek
1. Primer agente (M1)
2. Herramientas propias y MCP (M1)
3. Hilos y memoria de conversación (M1)
4. Human-in-the-loop (M1)
5. Backends, archivos y permisos (M2)
6. Intérprete de código (M2)
7. Contexto: resumen automático (M3)
8. Skills en español (M3)
9. Memoria a largo plazo con `AGENTS.md` (M3)
10. Subagentes (M4)
11. Subagentes asíncronos (M4/M5)
12. Despliegue con `langgraph dev` y llamada por API (M5)
13. Proyecto integrador: «Asistente del docente de FP»
14. Notas sobre DeepSeek y MDA

---

## 0 · Preparación

### Dependencias
```bash
# DeepSeek necesita su integración de LangChain
uv add langchain-deepseek
# (el resto del curso ya trae deepagents, langgraph, langchain-mcp-adapters, etc.)
```

### `.env` (ya lo tienes configurado)
```dotenv
DEEPSEEK_API_KEY=sk-...        # obtenida en https://console.deepseek.com
# Opcionales según ejercicio:
# TAVILY_API_KEY=...           # búsqueda web
# LANGSMITH_API_KEY=...        # trazas / sandboxes LangSmith
```

### `models.py` (tu configuración)
```python
# models.py
from dotenv import load_dotenv
from langchain.chat_models import init_chat_model

load_dotenv()

# DeepSeek requiere DEEPSEEK_API_KEY en .env
model = init_chat_model("deepseek:deepseek-chat", timeout=60, max_retries=2)

# Modelo para pasos que necesitan más razonamiento
strong_model = init_chat_model("deepseek:deepseek-chat", timeout=120, max_retries=2)
```
Uso en cualquier script: `from models import model, strong_model`.

> Mismo modelo en ambos, pero con **timeouts distintos**: `strong_model` espera más (120 s) para tareas largas. Si algún día quieres un modelo de razonamiento distinto, solo cambias `strong_model` aquí y todo el proyecto se actualiza.

---

## 1 · Primer agente

```python
# 01_primer_agente.py
from deepagents import create_deep_agent
from models import model

agente = create_deep_agent(
    model=model,
    system_prompt=(
        "Eres un asistente para un docente de Formación Profesional. "
        "Respondes siempre en español, de forma breve y estructurada."
    ),
)

resultado = agente.invoke(
    {"messages": [{"role": "user", "content": "Propón 3 actividades para enseñar JOINs en SQL."}]}
)
print(resultado["messages"][-1].content)
```
Qué observar: aunque no hayas dado herramientas, el agente trae las integradas (`write_todos`, `ls`, `read_file`, `write_file`, `edit_file`, `task`). Prueba a pedirle: «Planifica una unidad didáctica de 6 sesiones y guárdala en `unidad_sql.md`».

---

## 2 · Herramientas propias y MCP

### Herramientas con `@tool`
```python
# 02_herramientas.py
from langchain_core.tools import tool
from deepagents import create_deep_agent
from models import model

MODULOS = {
    "BD":  {"nombre": "Bases de datos", "horas": 160, "ra": 6},
    "LND": {"nombre": "Lenguajes de marcas", "horas": 107, "ra": 5},
    "PRG": {"nombre": "Programación", "horas": 256, "ra": 8},
}

ALUMNADO = {
    "A001": {"nombre": "Lucía Pérez", "notas": {"BD": [7.5, 8.0, 6.5]}},
    "A002": {"nombre": "Pablo Rey", "notas": {"BD": [4.0, 5.5, 6.0]}},
}


@tool
def consultar_modulo(codigo: str) -> str:
    """Devuelve nombre, horas y número de resultados de aprendizaje de un módulo.

    Args:
        codigo: Código del módulo (BD, LND o PRG).
    """
    m = MODULOS.get(codigo.upper())
    if not m:
        return f"No existe el módulo '{codigo}'. Disponibles: {', '.join(MODULOS)}."
    return f"{m['nombre']}: {m['horas']} horas, {m['ra']} resultados de aprendizaje."


@tool
def notas_alumno(id_alumno: str, modulo: str) -> str:
    """Devuelve las notas registradas de un alumno en un módulo.

    Args:
        id_alumno: Identificador del alumno (p. ej. A001).
        modulo: Código del módulo.
    """
    a = ALUMNADO.get(id_alumno)
    if not a:
        return f"Alumno '{id_alumno}' no encontrado."
    notas = a["notas"].get(modulo.upper())
    if not notas:
        return f"{a['nombre']} no tiene notas en {modulo}."
    return f"{a['nombre']} · {modulo}: {notas}"


agente = create_deep_agent(
    model=model,
    tools=[consultar_modulo, notas_alumno],
    system_prompt=(
        "Eres el asistente de un docente de FP. Usa SIEMPRE las herramientas para "
        "datos de módulos o alumnado; no inventes cifras. Responde en español."
    ),
)

r = agente.invoke({"messages": [{"role": "user", "content": "¿Cómo va Pablo Rey (A002) en BD?"}]})
print(r["messages"][-1].content)
```
Claves: la **docstring** es lo que el modelo lee para decidir cuándo usar la tool; los tipos y `Args` describen los parámetros.

### Herramientas vía MCP 🔍
```python
# 02b_mcp.py
import asyncio
from langchain_mcp_adapters.client import MultiServerMCPClient
from deepagents import create_deep_agent
from models import model


async def main():
    cliente = MultiServerMCPClient(
        {
            "correo-simulado": {
                "transport": "streamable_http",   # 🔍 en el curso aparece "streamable-http"/URL; usa la forma que acepte tu versión
                "url": "http://127.0.0.1:5002/mcp",
            }
        }
    )
    herramientas_mcp = await cliente.get_tools()      # descubre las tools en tiempo de ejecución

    agente = create_deep_agent(model=model, tools=herramientas_mcp)
    r = await agente.ainvoke(
        {"messages": [{"role": "user", "content": "Lista los correos sin leer."}]}
    )
    print(r["messages"][-1].content)


asyncio.run(main())
```
Con MCP, `get_tools()` es asíncrono: por eso este script usa `ainvoke` y `asyncio.run`.

---

## 3 · Hilos y memoria de conversación

```python
# 03_hilos.py
from langgraph.checkpoint.memory import MemorySaver
from deepagents import create_deep_agent
from models import model

agente = create_deep_agent(
    model=model,
    system_prompt="Asistente de docente de FP. Responde en español.",
    checkpointer=MemorySaver(),      # guarda el estado por hilo (en memoria)
)

config_a = {"configurable": {"thread_id": "tutoria-lucia"}}
config_b = {"configurable": {"thread_id": "tutoria-pablo"}}

agente.invoke({"messages": [{"role": "user", "content": "Hoy hablo de Lucía: va muy bien en SQL."}]}, config_a)
agente.invoke({"messages": [{"role": "user", "content": "Hoy hablo de Pablo: le cuesta la normalización."}]}, config_b)

# Mismo hilo → recuerda; hilo distinto → no mezcla
r = agente.invoke({"messages": [{"role": "user", "content": "¿De quién te hablé hoy?"}]}, config_a)
print(r["messages"][-1].content)     # → Lucía
```
`MemorySaver` se pierde al cerrar el proceso. En despliegue (`langgraph dev`) el servidor aporta persistencia, así que no hace falta pasar `checkpointer`.

---

## 4 · Human-in-the-loop (aprobación humana)

```python
# 04_hitl.py
from langchain_core.tools import tool
from langgraph.checkpoint.memory import MemorySaver
from langgraph.types import Command
from deepagents import create_deep_agent
from models import model


@tool
def enviar_correo_familia(destinatario: str, asunto: str, cuerpo: str) -> str:
    """Envía un correo a la familia de un alumno (simulado)."""
    return f"Correo enviado a {destinatario}: {asunto}"


agente = create_deep_agent(
    model=model,
    tools=[enviar_correo_familia],
    interrupt_on={"enviar_correo_familia": True},   # 🔍 True = aprobar/editar/rechazar; también admite dict con allowed_decisions
    checkpointer=MemorySaver(),                      # obligatorio para poder pausar y reanudar
)

config = {"configurable": {"thread_id": "correo-1"}}

r = agente.invoke(
    {"messages": [{"role": "user", "content":
        "Avisa a familia@ejemplo.es de que Pablo ha faltado 3 días seguidos."}]},
    config,
)

if "__interrupt__" in r:
    print("⏸ Pendiente de aprobación:", r["__interrupt__"])
    # Decisión del docente: aprobar tal cual
    r = agente.invoke(
        Command(resume={"decisions": [{"type": "approve"}]}),   # 🔍 forma exacta según versión
        config,
    )
    print(r["messages"][-1].content)
```
Alternativas de decisión: `approve`, `edit` (con los argumentos corregidos) o `reject`. Úsalo para **toda acción irreversible** (enviar, borrar, escribir en BD).

---

## 5 · Backends, archivos y permisos

### Elegir backend
```python
# 05_backends.py
from deepagents import create_deep_agent
from deepagents.backends import StateBackend, FilesystemBackend, CompositeBackend, StoreBackend
from langgraph.store.memory import InMemoryStore
from models import model

# a) Efímero (por defecto): archivos virtuales dentro del estado del hilo
agente_efimero = create_deep_agent(model=model, backend=StateBackend)  # 🔍 clase o instancia según versión

# b) Disco real, limitado a una carpeta (recomendado: virtual_mode=True)
agente_disco = create_deep_agent(
    model=model,
    backend=FilesystemBackend(root_dir="./espacio_docente", virtual_mode=True),
)

# c) Mixto: /memoria/ persiste entre hilos, el resto es efímero
almacen = InMemoryStore()
agente_mixto = create_deep_agent(
    model=model,
    store=almacen,
    backend=lambda rt: CompositeBackend(            # 🔍 firma de la factoría
        default=StateBackend(rt),
        routes={"/memoria/": StoreBackend(rt)},
    ),
)
```
| Backend | Cuándo |
|---|---|
| `StateBackend` | Borradores y trabajo temporal del hilo |
| `FilesystemBackend(virtual_mode=True)` | Que el agente lea/escriba en **una carpeta concreta** de tu disco |
| `CompositeBackend` + `StoreBackend` | Parte de los archivos persistente entre conversaciones |

### Permisos por ruta 🔍
```python
from deepagents import FilesystemPermission   # 🔍 import y campos según versión

permisos = [
    # Solo lectura en plantillas
    FilesystemPermission(operations=["read"], paths=["/plantillas/**"], mode="allow"),
    # Escritura permitida solo en /salidas
    FilesystemPermission(operations=["write"], paths=["/salidas/**"], mode="allow"),
    # Todo lo demás: denegado
    FilesystemPermission(operations=["read", "write"], paths=["/**"], mode="deny"),
]

agente = create_deep_agent(
    model=model,
    backend=FilesystemBackend(root_dir="./espacio_docente", virtual_mode=True),
    permissions=permisos,
)
```
Regla mental: se evalúan **en orden y gana la primera que coincide**; pon las excepciones antes de la regla general `deny`.

---

## 6 · Intérprete de código (QuickJS)

```python
# 06_interprete.py
from langchain_quickjs import CodeInterpreterMiddleware
from deepagents import create_deep_agent
from models import model

agente = create_deep_agent(
    model=model,
    middleware=[CodeInterpreterMiddleware()],
    system_prompt=(
        "Cuando necesites calcular (medias, ponderaciones, porcentajes), "
        "usa el intérprete en lugar de estimar de cabeza."
    ),
)

pregunta = (
    "Calcula la nota final ponderada: examen 60 % (6.5), práctica 30 % (8.0), "
    "actitud 10 % (9.0). Redondea a 2 decimales."
)
r = agente.invoke({"messages": [{"role": "user", "content": pregunta}]})
print(r["messages"][-1].content)       # 6.5*.6 + 8*.3 + 9*.1 = 7.20
```
**Tools desde el intérprete (PTC)** 🔍: `CodeInterpreterMiddleware(ptc=["notas_alumno"])` permite que el código del intérprete llame a esa tool en bucle (p. ej. recorrer todo el alumnado) sin pasar cada resultado por el contexto del modelo.

---

## 7 · Contexto: resumen automático

```python
# 07_contexto.py
from deepagents import create_deep_agent
from models import model

# El resumen/offload se activa solo cuando el contexto crece mucho.
# Aquí sólo hay que dar un modelo válido; el middleware usa su perfil para saber el límite.
agente = create_deep_agent(
    model=model,
    system_prompt="Asistente docente. Si una herramienta devuelve mucho texto, trabaja sobre archivos.",
)
```
Ideas prácticas (del Módulo 3):
- Resultados enormes (listados completos de alumnado) → que el agente los **guarde en un archivo** y lea solo lo necesario.
- Para forzar la prueba, pide al agente una tarea larga con muchas lecturas y revisa en la traza cuándo aparece el resumen.
- 🔍 Con DeepSeek, el límite de contexto es el del modelo concreto (consulta la documentación de DeepSeek): si es menor que el de los modelos del curso, el resumen saltará antes.

---

## 8 · Skills en español

Estructura:
```text
proyecto/
└── skills/
    └── informe-trimestral/
        └── SKILL.md
```
`skills/informe-trimestral/SKILL.md`:
```markdown
---
name: informe-trimestral
description: Genera el informe trimestral de un módulo de FP con asistencia, notas medias y alumnado en riesgo. Úsalo cuando el docente pida un informe trimestral, de evaluación o de seguimiento de un módulo.
---

# Informe trimestral de módulo

## Pasos
1. Identifica el módulo (código) y el trimestre. Si falta alguno, pregúntalo.
2. Usa `notas_alumno` para cada alumno del grupo y calcula la media con el intérprete.
3. Marca "en riesgo" a quien tenga media < 5.
4. Escribe el informe en `/salidas/informe-<modulo>-<trimestre>.md` con esta estructura:
   - Resumen (3 líneas)
   - Tabla: alumno | media | estado
   - Recomendaciones (máx. 3)
5. Termina indicando la ruta del archivo.

## Reglas
- No inventes notas: si faltan datos, dilo.
- Tono profesional y breve.
```
Código:
```python
# 08_skills.py
from deepagents import create_deep_agent
from deepagents.backends import FilesystemBackend
from models import model

agente = create_deep_agent(
    model=model,
    tools=[...],                                  # consultar_modulo, notas_alumno...
    backend=FilesystemBackend(root_dir=".", virtual_mode=True),
    skills=["/skills"],                           # carpeta (ruta virtual dentro del backend)
)
```
Solo `name` y `description` van siempre en contexto; el cuerpo se carga **si la descripción encaja con la petición**. Por eso la `description` debe decir *qué hace* y *cuándo usarla*.

---

## 9 · Memoria a largo plazo con `AGENTS.md`

`AGENTS.md` (en la raíz del proyecto):
```markdown
# Manual del asistente docente

## Contexto
- Docente de FP en Lugo (Galicia). Módulos: BD, LND, PRG.
- Idioma de trabajo: español; documentos oficiales también en gallego si se pide.

## Estilo
- Respuestas breves; tablas para comparar; listas para pasos.
- Nunca enviar comunicaciones a familias sin aprobación.

## Convenciones
- Notas con un decimal; escala 0–10.
- Informes en Markdown dentro de /salidas/.
```
Código:
```python
# 09_memoria.py
from deepagents import create_deep_agent
from deepagents.backends import FilesystemBackend
from models import model

agente = create_deep_agent(
    model=model,
    backend=FilesystemBackend(root_dir=".", virtual_mode=True),
    memory=["/AGENTS.md"],      # se inyecta en el prompt dentro de <agent_memory>
)
```
Si quieres que el agente **aprenda preferencias y las guarde entre conversaciones**, combina `memory=[...]` con un `StoreBackend` accesible desde una ruta persistente (ver `CompositeBackend` en el §5) y pídele explícitamente: «Recuerda que prefiero las notas con un decimal».

---

## 10 · Subagentes

```python
# 10_subagentes.py
from deepagents import create_deep_agent
from models import model, strong_model

analista_notas = {
    "name": "analista-notas",
    "description": "Analiza notas de un módulo: medias, aprobados, alumnado en riesgo. Úsalo para cálculos y estadísticas de calificaciones.",
    "system_prompt": (
        "Eres analista de calificaciones. Devuelve SOLO un resumen compacto: "
        "media del grupo, nº de aprobados y lista de alumnos en riesgo."
    ),
    "tools": [notas_alumno],          # del §2
    "model": model,
}

redactor_comunicados = {
    "name": "redactor-comunicados",
    "description": "Redacta comunicados a familias o a jefatura de estudios con tono formal y claro.",
    "system_prompt": "Redactas comunicados formales en español, de máximo 120 palabras.",
    "model": strong_model,
}

agente = create_deep_agent(
    model=model,
    system_prompt=(
        "Eres el coordinador del asistente docente. Delega el análisis de notas en "
        "`analista-notas` y la redacción en `redactor-comunicados`; no hagas ese trabajo tú."
    ),
    subagents=[analista_notas, redactor_comunicados],
)
```
Por qué delegar: el subagente trabaja en su **contexto aislado** y solo devuelve un resumen, así el agente principal no se llena de datos intermedios. Se pueden lanzar **varios a la vez** para tareas independientes (p. ej. analizar BD, LND y PRG en paralelo).

> Subagentes dinámicos (Módulo 4): se generan desde código del intérprete con un bucle (p. ej. un subagente por módulo). Pídeselo así: «Haz un workflow que analice cada módulo por separado y combine los resultados».

---

## 11 · Subagentes asíncronos

Dos despliegues: uno ligero (supervisor) y otro especializado en un puerto distinto.

**Especialista** — `especialista/agent.py`
```python
import time
from langchain_core.tools import tool
from deepagents import create_deep_agent
from models import model


@tool
def generar_informe_pesado(modulo: str) -> str:
    """Genera un informe estadístico completo de un módulo (tarda)."""
    time.sleep(20)     # simula un cálculo largo
    return f"Informe de {modulo}: media 6.4, 78 % de aprobados, 3 alumnos en riesgo."


graph = create_deep_agent(model=model, tools=[generar_informe_pesado])
```
`especialista/langgraph.json`
```json
{
  "dependencies": ["."],
  "graphs": { "agent": "./agent.py:graph" },
  "env": "../.env"
}
```
**Supervisor** — `supervisor/agent.py`
```python
from deepagents import AsyncSubAgent, create_deep_agent
from models import model

subagentes = [
    AsyncSubAgent(
        name="estadistico",
        description="Genera informes estadísticos completos de un módulo. Lento: vive en su propio despliegue. Solo devuelve media, % de aprobados y alumnos en riesgo.",
        graph_id="agent",
        url="http://127.0.0.1:2025",
    )
]

graph = create_deep_agent(model=model, subagents=subagentes)
```
**Arranque (dos terminales)**
```bash
# Terminal 1
cd especialista && uv run langgraph dev --port 2025
# Terminal 2
cd supervisor && uv run langgraph dev
```
**Prueba:** «Lanza informes de BD y de PRG a la vez» → dos `task_id` al instante; luego «¿cómo va el de BD?» (`check_async_task`), «cambia el de PRG a solo el primer trimestre» (`update_async_task`) y «cancela el de BD» (`cancel_async_task`).

---

## 12 · Despliegue con `langgraph dev` y llamada por API

`asistente/agent.py`
```python
from deepagents import create_deep_agent
from models import model

graph = create_deep_agent(
    model=model,
    tools=[consultar_modulo, notas_alumno],
    system_prompt="Asistente de docente de FP. Responde en español.",
)
```
`asistente/langgraph.json`
```json
{
  "dependencies": ["../.."],
  "graphs": { "agent": "./agent.py:graph" },
  "env": "../../.env"
}
```
```bash
cd asistente
uv run langgraph dev          # http://localhost:2024  ·  docs en /docs  ·  Studio se abre solo
```
**Cliente por HTTP** — `llamar_api.py`
```python
import asyncio
from langgraph_sdk import get_client

API_URL = "http://127.0.0.1:2024"
ASSISTANT_ID = "agent"          # clave del grafo en langgraph.json


async def main():
    cliente = get_client(url=API_URL)
    hilo = await cliente.threads.create()
    async for evento in cliente.runs.stream(
        hilo["thread_id"],
        ASSISTANT_ID,
        input={"messages": [{"role": "user", "content": "¿Cuántas horas tiene el módulo BD?"}]},
        stream_mode="values",
    ):
        if evento.data and "messages" in evento.data:
            print(evento.data["messages"][-1].get("content"))


asyncio.run(main())
```
Recuerda: `models.py` debe ser importable desde donde sirves el grafo (de ahí `dependencies`), y `.env` debe contener `DEEPSEEK_API_KEY`.

---

## 13 · Proyecto integrador: «Asistente del docente de FP»

Une todo lo anterior en un solo agente desplegable.

```text
asistente_fp/
├── agent.py
├── langgraph.json
├── AGENTS.md                    # manual (§9)
├── skills/
│   └── informe-trimestral/SKILL.md   # §8
├── tools.py                     # consultar_modulo, notas_alumno, enviar_correo_familia
├── subagentes.py                # analista-notas, redactor-comunicados (§10)
├── espacio/                     # carpeta de trabajo real
│   ├── plantillas/
│   └── salidas/
└── data/
```
`asistente_fp/agent.py`
```python
from pathlib import Path

from deepagents import create_deep_agent
from deepagents.backends import FilesystemBackend
from langchain_quickjs import CodeInterpreterMiddleware

from models import model, strong_model
from subagentes import construir_subagentes
from tools import consultar_modulo, notas_alumno, enviar_correo_familia

AQUI = Path(__file__).resolve().parent

PROMPT = (
    "Eres el asistente de un docente de FP. Sigue tu manual (AGENTS.md) y usa la skill "
    "adecuada para cada tarea. Calcula con el intérprete, no de cabeza. "
    "Responde siempre en español, breve y estructurado."
)

graph = create_deep_agent(
    model=strong_model,
    tools=[consultar_modulo, notas_alumno, enviar_correo_familia],
    system_prompt=PROMPT,
    subagents=construir_subagentes(model, strong_model),
    skills=["/skills"],
    memory=["/AGENTS.md"],
    backend=FilesystemBackend(root_dir=str(AQUI), virtual_mode=True),
    middleware=[CodeInterpreterMiddleware()],
    interrupt_on={"enviar_correo_familia": True},     # nada sale sin aprobación
    name="asistente-docente-fp",
).with_config({"recursion_limit": 50})
```
`langgraph.json`
```json
{
  "dependencies": ["../.."],
  "graphs": { "agent": "./agent.py:graph" },
  "env": "../../.env"
}
```
**Pruebas sugeridas (en este orden)**
1. «¿Qué módulos tengo y cuántas horas suman?» → solo tools.
2. «Calcula la media ponderada de Lucía en BD» → intérprete.
3. «Hazme el informe trimestral de BD» → skill + subagente + archivo en `/espacio/salidas/`.
4. «Avisa a la familia de Pablo de sus faltas» → redacta con el subagente y **se detiene a pedir aprobación**.
5. «Recuerda que prefiero las notas con un decimal» → ver si lo aplica después (§9).

---

## 14 · Notas sobre DeepSeek y MDA

| Tema | Nota |
|---|---|
| Integración | `init_chat_model("deepseek:deepseek-chat", ...)` requiere `langchain-deepseek` y `DEEPSEEK_API_KEY` |
| Tool calling | `deepseek-chat` lo soporta; si el agente no llama a una tool, mejora la docstring y el prompt |
| Contexto | Revisa el límite real de DeepSeek: determina cuándo salta el resumen automático (§7) |
| Imágenes | `deepseek-chat` es solo texto: los ejemplos del curso con imágenes no aplican tal cual |
| Latencia/coste | Con `timeout` y `max_retries` ya controlas fallos transitorios; sube `timeout` en subagentes largos |
| Comportamiento | Los prompts del curso están pensados para modelos de Anthropic: si un flujo se desvía, **hazlo más explícito** (pasos numerados, reglas "SIEMPRE/NUNCA") |
| MDA (Módulo 6) | 🔍 Los ejemplos de MDA usan `anthropic:claude-...` y la clave se reenvía como secreto del despliegue; usar DeepSeek en `define_deep_agent` depende de que el runtime gestionado lo admita: compruébalo en la documentación de MDA antes de intentarlo |
| Sandboxes LangSmith (M2/M5) | Requieren cuenta LangSmith (Plus o superior en el lab avanzado); el modelo no afecta |

### Lista de comprobación
- [ ] `langchain-deepseek` instalado y `DEEPSEEK_API_KEY` en `.env`
- [ ] `models.py` importable desde el proyecto
- [ ] §1–4 ejecutados (agente, tools, hilos, aprobación)
- [ ] §5–9 probados (backends, intérprete, contexto, skills, memoria)
- [ ] §10–12 probados (subagentes, asíncronos, despliegue + API)
- [ ] §13 desplegado con `langgraph dev` y probado con las 5 pruebas

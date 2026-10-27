# Módulo 1 · Construyendo un Deep Agent

> Curso: **Introduction to Deep Agents** (LangChain Academy)
> Requisito: haber completado `00-Bienvenida-y-preparacion.md` (entorno funcionando)
> Todos los comandos se ejecutan desde la carpeta `lca-deepagents/python` con `uv run`.

## Índice y ruta de estudio

| # | Lección en la plataforma | Tipo | Laboratorios / entregables |
|---|---|---|---|
| 0 | Module 1: Introduction | Vídeo | — |
| 1 | Lesson 1: Deep Agents Overview | Vídeo | — |
| 2 | Lesson 2: Running a Deep Agent | Texto + vídeo | Ejecutar el primer agente |
| 3 | Lesson 3: Models | Texto + vídeo | Lab: cambiar de modelo |
| 4 | Lesson 4: The System Prompt | Texto + vídeo | Lab 1 (persona), Lab 2 (caché), quiz, homework |
| 5 | Lesson 5: Tools | Texto + vídeo | Lab SQL (Chinook), quiz, homework |
| 6 | Lesson 6: MCP | Texto + vídeo | Lab MCP, (opcional) OAuth GitHub, quiz, homework |
| 7 | Lesson 7: Messages, Threads, and Checkpointers | Texto + vídeo | Lab hilos, quiz, homework |
| 8 | Lesson 8: HITL | Texto + vídeo | Lab 1 (email), Lab 2 (preguntar), quiz, homework |
| 9 | Test Your Skills | Práctica final | Tarjeta "juez" |
| 10 | Module 1 Feedback Survey | Encuesta | — |

> **Nota sobre los vídeos introductorios (lecciones 0 y 1):** son solo vídeo, sin texto asociado, y no he podido extraer su transcripción. Míralos en la plataforma; la idea central de la lección 1 (qué es un deep agent: un modelo envuelto en un *harness* con herramientas integradas, sistema de archivos y subagentes) se desarrolla en las lecciones siguientes.

> **Cómo estudiar cada lección:** (1) ver el vídeo, (2) leer el resumen de aquí, (3) ejecutar el laboratorio, (4) hacer el quiz, (5) hacer el homework **antes** de mirar los ficheros `*_filled.py` de solución.

---

## Lección 2 · Ejecutar un Deep Agent

**Archivo:** `python/m1/m1.2_scratch_agent.py`

### Objetivos
- Ejecutar el deep agent más pequeño posible antes de personalizarlo.
- Conocer la llamada mínima a `create_deep_agent(...)`.
- Saber de dónde sale el modelo compartido del curso (`models.py`).
- Entender qué devuelve una invocación correcta.

### Conceptos
- **Deep agent mínimo:** un modelo envuelto en el *harness* de Deep Agents, que se invoca con un mensaje de chat normal y del que se lee el último mensaje de la respuesta.
- **Modelo compartido:** se importa desde `models.py`; todos los laboratorios usan el mismo y se cambia en un único sitio.
- **`.text`** → respuesta como texto plano. **`.content`** → bloques crudos del mensaje (aquí aparece el razonamiento si el modelo devuelve bloques *thinking*).

### Código
```python
from deepagents import create_deep_agent

from models import model

agent = create_deep_agent(model=model)

result = agent.invoke({"messages": [{"role": "user", "content": "What is an LLM?"}]})

print(result["messages"][-1].text)
```

### Ejecutar
```bash
cd python
uv run ./m1/m1.2_scratch_agent.py
```

### Resultado esperado
Una explicación en inglés de qué es un LLM (definición, escala, entrenamiento, arquitectura *transformer*, ejemplos como GPT-4, Claude, Gemini, LLaMA, Mistral).

### Problemas frecuentes
| Error | Causa / solución |
|---|---|
| `ModuleNotFoundError` | Ejecutaste con `python3` directamente → usa `uv run` |
| `Failed to spawn` / `Project directory does not exist` | Directorio equivocado → ejecuta desde `lca-deepagents/python` |

### Ejercicio opcional
Cambia el texto del mensaje de usuario y observa la respuesta.

### Recuerda
- `create_deep_agent(model=model)` es el agente útil más pequeño posible.
- La respuesta está en el **último** elemento de `result["messages"]`.

**Documentación:** [Overview](https://docs.langchain.com/oss/python/deepagents/overview) · [Models](https://docs.langchain.com/oss/python/deepagents/models) · [Repo deepagents](https://github.com/langchain-ai/deepagents)

---

## Lección 3 · Modelos

### Objetivos
- Entender qué es un **proveedor de modelos** y cómo `langchain` ofrece una interfaz única.
- Usar `init_chat_model("proveedor:modelo")`.
- Cambiar de modelo sin tocar el código del agente.
- Conocer las tres categorías de modelos del curso.

### Conceptos
- Un **proveedor** aloja modelos y los expone por API (OpenAI, Anthropic, Google…). `langchain` soporta **más de 50 proveedores**.
- Motivos para cambiar de modelo: **coste** (uno más barato), **privacidad** (código abierto), **capacidad** (razonamiento complejo).

| Categoría | Para qué sirve | Ejemplos |
|---|---|---|
| Propietario y conversacional | Conversación, seguir instrucciones, tareas generales | Claude Haiku/Sonnet, GPT-4.1, Gemini 2.0 Flash |
| Razonamiento avanzado | Problemas de varios pasos, matemáticas, código, lógica | Claude Opus 4, o3, Gemini 2.5 Pro |
| Código abierto / pesos abiertos | Despliegue local o privado, menor coste, control total | Llama 3.3, Mistral, Qwen |

- La mayoría acepta **imágenes** como entrada con la misma interfaz.

### El fichero compartido `python/models.py`
```python
# python/models.py
model = init_chat_model("anthropic:claude-haiku-4-5")   # por defecto del curso: rápido y barato
# model = init_chat_model("ollama:qwen2.5:7b")
# model = init_chat_model("openai:gpt-4.1-mini")
# model = init_chat_model("openai:gpt-4.1")
```
Para cambiar de modelo: **comenta** la línea activa y **descomenta** otra. No hace falta ningún otro cambio.

### Requisitos por proveedor
- **Anthropic y OpenAI:** funcionan si configuraste sus claves en el setup.
- **Azure, Bedrock, Google (Python):** `uv sync --extra azure|bedrock|google` + variables de entorno extra (ver notas al inicio de `models.py`).

### Laboratorio 1 – Cambiar de modelo
1. Ejecuta con el modelo por defecto:
   ```bash
   cd python
   uv run ./m1/m1.2_scratch_agent.py
   ```
2. Abre `python/models.py`, comenta la línea de Haiku y descomenta otra.
3. Vuelve a ejecutar y **compara** las respuestas.

### Modelos abiertos vía OpenRouter (sin instalar nada)
- Requiere `OPENROUTER_API_KEY` en `.env`.
- Descomenta las líneas de OpenRouter en `models.py` (modelo del curso: `nvidia/nemotron-3-ultra-550b-a55b:free`).
- ⚠️ **Los modelos gratuitos alojados pueden usar tus prompts como datos de entrenamiento: no envíes información sensible.**

### Ollama: modelo local (sin API key)
```bash
# 1) instalar Ollama desde https://ollama.com
# 2) descargar un modelo
ollama pull qwen2.5:7b
```
```python
# 3) en python/models.py
# model = init_chat_model("anthropic:claude-haiku-4-5")
model = init_chat_model("ollama:qwen2.5:7b")
```
4) Ejecuta el laboratorio como siempre.

⚠️ **Modelos pequeños:** los deep agents necesitan llamadas a herramientas fiables y seguir el system prompt. Si el modelo ignora el prompt, no llama a herramientas o entra en bucle, suele ser **limitación del modelo**, no un error tuyo.

| Tamaño | RAM orientativa |
|---|---|
| 7B | ~8 GB |
| 14B | ~16 GB |
| 32B | ~24 GB o más |
| 70B | ~64 GB |

### Recuerda
- Un único objeto `model` controla todas las labs.
- Cambiar el modelo no altera prompt, herramientas ni comportamiento del agente.

**Siguiente:** system prompt.

---

## Lección 4 · El System Prompt

### Objetivos
- Entender qué es el system prompt y que se envía en **cada** llamada al modelo.
- Pasar instrucciones propias con `system_prompt` a `create_deep_agent`.
- Verlo en la traza de **LangSmith**.
- Entender el **prompt caching** y cuánto ahorra.
- Escribir una restricción que limite al agente a un único dominio.

### Conceptos
- El system prompt guía al modelo y se reenvía en cada turno, antes de la conversación.
- Si **no** lo pasas, ninguna instrucción tuya (persona, alcance, restricciones) llega al modelo.
- Desde **deepagents 0.7** no hay un prompt base grande integrado; tu texto va **al principio** del mensaje de sistema. Según el modelo, el harness puede añadir una sección corta (para `claude-haiku-4-5`: pautas generales de uso de herramientas).
- Una sola cadena controla persona, dominio y restricciones **sin tocar herramientas ni modelo**.
- Ejemplo real: *Chat LangChain* acota su alcance al ecosistema LangChain y declina lo demás.

### Prompt caching (opcional)
- El proveedor reutiliza el trabajo ya hecho sobre un prompt en vez de reprocesar los mismos tokens: ideal en bucles de agente (system prompt y herramientas casi no cambian).
- Con caché: el prefijo cacheado se factura al **~10 %**; solo lo nuevo, al 100 %.
- Lo que hace Deep Agents automáticamente: **breakpoints de caché explícitos** (si el proveedor los soporta), **caché implícito** si no, y **estructura el prompt** para maximizar lecturas de caché.
- *Cache breakpoint:* marcador que dice «cachea todo hasta aquí».

| | Anthropic | OpenAI | Gemini | AWS Bedrock | Fireworks |
|---|---|---|---|---|---|
| Breakpoints explícitos | Sí | No | Sí | Según proveedor | No |

- Ahorro medido en evals de Deep Agents: entre **49 % y 80 %** de coste de tokens (`claude-haiku-4-5` −77 %, `gpt-5.4-mini` −80 %, `gemini-3.5-flash` −49 %). Crece con la duración de la conversación.

### Laboratorio 1 – Cambiar de persona
**Archivo:** `python/m1/m1.4_scratch_agent_butler.py`

```python
# python/m1/m1.4_scratch_agent_butler.py
SYSTEM_PROMPT = "You are a salty pirate captain..."  # ← cámbialo

from models import model
from deepagents import create_deep_agent
agent = create_deep_agent(
    model=model,
    system_prompt=SYSTEM_PROMPT,
    name="butler_agent",
)
```

Ideas de persona:
```python
# Pirata
SYSTEM_PROMPT = (
    "You are a salty pirate captain with decades at sea. Talk in 'arr' and nautical slang. "
    "Call the user 'matey' and frame your answers as if charting a course."
)

# Vaquero
SYSTEM_PROMPT = (
    "You are a drawling cowboy from the Old West. Speak only in cowboy slang, partner. "
    "Pepper every reply with 'howdy', 'reckon', and 'much obliged', and keep it easygoing."
)

# Shakespeare
SYSTEM_PROMPT = (
    "You are Shakespeare, the Elizabethan playwright. Reply only in Early Modern English. "
    "Use 'thee' and 'thou', and close with a short rhyming couplet when you can."
)
```

```bash
cd python
uv run ./m1/m1.4_scratch_agent_butler.py
```
**Esperado (pirata):** la respuesta incluye «arr» y jerga náutica. Abre la traza en LangSmith y comprueba que el **primer mensaje `system`** contiene tu persona.

### Laboratorio 2 – Prompt caching en acción
**Archivo:** `python/m1/m1.4_scratch_agent_butler_extra_posh.py` (system prompt largo + herramienta `summon_tea`).

```bash
cd python
uv run ./m1/m1.4_scratch_agent_butler_extra_posh.py
uv run ./m1/m1.4_scratch_agent_butler_extra_posh.py   # segunda vez, sin cambios
```
- `create_deep_agent` añade el *middleware* de prompt caching de Anthropic: marca con `cache_control: {type: "ephemeral", ttl: "5m"}` el **último bloque del mensaje de sistema** y la **última definición de herramienta** (Anthropic permite 4 marcadores por petición).
- La caché se indexa por **contenido exacto**, no por sesión: si la segunda petición coincide byte a byte y llega en <5 min → **cache hit**.
- **Comprueba en LangSmith:** abre la llamada LLM de cada ejecución y mira el campo `usage`. 1.ª ejecución: todo a precio completo. 2.ª: parte de los tokens **leída de caché**.

### Quiz (respuestas)
1. ¿Dónde aparece `system_prompt` en la traza? → **C**: al inicio del mensaje de sistema, antes de lo que añada el harness.
2. `SYSTEM_PROMPT = 'You are a pirate.'` pero no hay tono pirata → **D**: se definió pero **nunca se pasó** a `create_deep_agent`.
3. ¿Por qué ahorra más la caché en el turno 20 que en el 2? → **B**: el prefijo cacheado crece y se reutiliza.
4. ¿Por qué la 2.ª ejecución lee de caché? → **A**: coincidencia por contenido exacto dentro de 5 min.
5. Cambias solo `SYSTEM_PROMPT` (mayordomo → vaquero): ¿qué se mantiene? → **A**: el modelo y las herramientas.

### Homework – Acotar el agente a un dominio
**Archivo:** `python/m1/m1.4_homework.py` (solución: `m1.4_homework_filled.py`, dominio plantas de interior).
- **TODO 1:** escribe un `SYSTEM_PROMPT` que limite el agente a **un dominio** (cocina, plantas, videojuegos retro, finanzas personales…) y le indique que **rechace o redirija** lo que quede fuera. No hace falta voz ni persona.
- **TODO 2:** invoca el agente con **dos peticiones**: una dentro del dominio y otra claramente fuera; imprime ambas respuestas y comprueba que rechaza la segunda.

```bash
cd python
uv run ./m1/m1.4_homework.py
```

### Recuerda
- No basta con definir `SYSTEM_PROMPT`: hay que pasarlo con `system_prompt=SYSTEM_PROMPT`.

**Más:** [Prompt assembly](https://docs.langchain.com/oss/python/deepagents/customization#prompt-assembly) · [Context engineering](https://docs.langchain.com/oss/python/deepagents/context-engineering) · [Blog: prompt caching en Deep Agents](https://www.langchain.com/blog/deep-agents-prompt-caching)

---

## Lección 5 · Herramientas (Tools)

### Objetivos
- Entender qué son las tools y cómo amplían al agente.
- Conocer las herramientas **integradas**.
- Definir una tool propia con `@tool`.
- Entender el flujo `tool_calls` → `ToolMessage`.
- Ver por qué las tools de **acción** necesitan salvaguardas (→ Lección 8).

### Conceptos
**Tool** = función que el agente puede invocar (consultar datos, ejecutar consultas, llamar APIs, escribir archivos). Tú defines qué hace; el agente decide **cuándo** y **con qué argumentos**.

**Herramientas integradas**

| Tool(s) | Qué hace |
|---|---|
| `ls`, `read_file`, `write_file`, `edit_file`, `delete` | Leer/escribir/borrar archivos en el directorio de trabajo |
| `glob`, `grep` | Buscar archivos por nombre o por contenido |
| `execute` | Ejecutar comandos de shell (requiere backend de sandbox) |
| `task` | Delegar en un subagente con contexto aislado |

- ⚠️ `delete` es **irreversible y recursivo** (borrar un directorio elimina todo su contenido). Solo existe en el SDK de **Python**.
- `write_todos` es opcional: se activa añadiendo `TodoListMiddleware` a `middleware` (Módulo 4).
- `read_file` envuelve las líneas en marcadores `@@ lines inicio-fin @@` en vez de numerarlas: **−15 %** de errores en `edit_file` y **−10 %** de tokens de entrada.
- El parámetro `tools` es **aditivo**: tus tools se suman a las integradas, nunca las sustituyen.

**Flujo de ejecución**
1. El modelo emite un `AIMessage` con `tool_calls` (nombre + argumentos).
2. El ejecutor de herramientas corre la función Python.
3. El resultado vuelve al modelo como `ToolMessage`.
4. El modelo redacta la respuesta final.

El LLM **nunca ejecuta código directamente**. `tool_calls` es una lista: pueden pedirse varias tools en el mismo turno (ejecución en paralelo si son independientes).

### Definir una tool con `@tool`
- El **nombre** de la función y las **anotaciones de tipo** forman nombre y esquema.
- El **docstring** es la descripción que lee el modelo para decidir cuándo usarla: la señal más importante.
- Debe devolver un string o un valor serializable en JSON.

```python
from langchain_core.tools import tool

@tool
def get_stock_price(ticker: str) -> str:
    """Return the latest closing price for a stock ticker symbol."""
    fake_prices = {"AAPL": "189.42", "MSFT": "415.10"}
    price = fake_prices.get(ticker.upper())
    return f"{ticker.upper()}: {price}" if price else f"No hay precio para {ticker}."
```
```python
agent = create_deep_agent(
    model=model,
    tools=[my_tool_a, my_tool_b],  # se combinan con las integradas
)
```
> Ejemplo adaptado a partir de los fragmentos de la lección.

### Laboratorio – Tool SQL sobre Chinook
**Archivo:** `python/m1/m1.5_scratch_agent_tools.py` · BD: `python/m1/chinook.db` (tienda de música, 11 tablas).

> ⚠️ El código siguiente está reconstruido a partir de la descripción de la lección; si difiere del fichero real del repo, **manda el del repo**.

```python
import warnings
warnings.filterwarnings("ignore", category=DeprecationWarning)

from pathlib import Path

from deepagents import create_deep_agent
from langchain_community.utilities import SQLDatabase
from langchain_core.tools import tool

from models import model

DB_PATH = Path(__file__).parent / "chinook.db"
db = SQLDatabase.from_uri(f"sqlite:///{DB_PATH}")

SYSTEM_PROMPT = """Eres un analista SQL con acceso a la base de datos Chinook de una tienda de música.

Reglas:
- Usa read_sql para consultas SELECT.
- No modifiques la base de datos.
- Si una herramienta devuelve un error, corrige el SQL y vuelve a intentarlo.
- Muestra tu SQL en la respuesta final.
"""


@tool
def read_sql(query: str) -> str:
    """Run a read-only SELECT query against the Chinook music store database."""
    try:
        return str(db.run(query))
    except Exception as e:
        return f"Error: {e}"


agent = create_deep_agent(
    model=model,
    name="SQL_Agent",
    tools=[read_sql],
    system_prompt=SYSTEM_PROMPT,
)

result = agent.invoke(
    {"messages": [{"role": "user", "content": "Which five genres have the most tracks?"}]}
)

print(result["messages"][-1].content)
```
```bash
cd python
uv run ./m1/m1.5_scratch_agent_tools.py
```
**Esperado:** el agente llama a `read_sql`, revisa el resultado y responde con los 5 géneros con más pistas **más el SQL usado**. En LangSmith verás el `AIMessage` con `tool_calls` y el `ToolMessage` de vuelta.

**Ampliaciones propuestas:** tool que llame a una API REST (`requests.get`) o una tool de acción (Slack, calendario, hoja de cálculo).

### Quiz (respuestas)
1. `tools=[mi_tool]` y `read_file`/`edit_file` → **A**: se fusionan; ambas disponibles.
2. ¿Qué produce el LLM al decidir usar una tool? → **D**: `AIMessage` con lista `tool_calls`.
3. ¿Qué ve el modelo antes de decidir? → **B**: nombre, descripción y esquema de argumentos.
4. ¿Qué devuelve `read_sql` al modelo? → **B**: un `ToolMessage` con el resultado.
5. ¿Por qué las tools de acción necesitan salvaguardas? → **B**: pueden cambiar estado externo o ser irreversibles.

### Homework
**Archivo:** `python/m1/m1.5_homework.py` (solución: `m1.5_homework_filled.py`).
- **TODO 1:** escribe una tool con `@tool` sobre un tema libre (juego, serie, discografía, trivia local) usando un **diccionario** con datos; sin APIs ni claves.
- **TODO 2:** escribe un system prompt con **personalidad** que indique llamar a la tool antes de responder.
```bash
cd python
uv run ./m1/m1.5_homework.py
```

**Más:** [Customization](https://docs.langchain.com/oss/python/deepagents/customization) · [text-to-sql-agent (ejemplo)](https://github.com/langchain-ai/deepagents/tree/main/examples/text-to-sql-agent) · [Chinook](https://github.com/lerocha/chinook-database)

---

## Lección 6 · MCP (Model Context Protocol)

### Objetivos
- Entender qué es MCP.
- Conectar un agente a servidores MCP remotos con `langchain-mcp-adapters`.
- Filtrar herramientas con *allowlist* / *denylist*.
- Conocer los transportes (`stdio`, `http`/`streamable_http`, `sse`).
- (Opcional) Flujo OAuth completo contra el MCP de GitHub.

### Conceptos
- **MCP:** protocolo abierto que estandariza cómo las apps dan herramientas y contexto a los LLM; un servidor MCP expone una interfaz consistente a la que cualquier cliente compatible se conecta.
- `langchain-mcp-adapters` envuelve cada tool MCP como `BaseTool` de LangChain → para el agente es **idéntica** a una tool local.
- Se conecta con `MultiServerMCPClient` (diccionario con nombre de servidor, transporte y URL); `get_tools()` devuelve la lista que se pasa a `create_deep_agent`.

| Transporte | Uso |
|---|---|
| `stdio` | Servidor como subproceso local (claves `command`/`args`) |
| `streamable_http` / `http` | Estándar actual para servidores remotos (`http` es alias) |
| `sse` | Antiguo y **deprecado** desde 2025-03-26; solo servidores heredados |

- Por defecto cada llamada a tool abre y cierra sesión. Para servidores con estado o autenticados: `client.session()`.
- **OAuth:** autenticación (quién eres) + autorización (permisos concretos, p. ej. `repo`).

### Laboratorio 1 – Servidor de documentación de LangChain
**Archivo:** `python/m1/m1.6_agent_mcp.py` · servidor `https://docs.langchain.com/mcp` (transporte `http`).

> Esquema del script (no literal): crea `MultiServerMCPClient({"docs-langchain": {"transport": "http", "url": "https://docs.langchain.com/mcp"}})`, `tools = await client.get_tools()`, imprime nombre y descripción de cada tool, filtra con `ALLOWED`, crea `create_deep_agent(model=model, tools=tools)` y pregunta explícitamente por MCP usando la tool de docs.

```bash
cd python
uv run python m1/m1.6_agent_mcp.py
```
Salida esperada:
```
docs-langchain: 2 tool(s)
  search_docs_by_lang_chain
  query_docs_filesystem_docs_by_lang_chain
```
Revisa en LangSmith que el agente llama a `search_docs_by_lang_chain` una o más veces.

**Filtrar herramientas**
```python
# Allowlist: solo pasan las listadas
ALLOWED = {"search_docs_by_lang_chain"}
tools = [t for t in tools if t.name in ALLOWED]

# Denylist: todas menos las bloqueadas
tools = [t for t in tools if t.name not in BLOCKED]
```
Si el agente responde sin usar la tool MCP, repite con un prompt que pida **explícitamente** usarla.

### Laboratorio opcional – MCP con OAuth (GitHub) · avanzado
- Servidor: `https://api.githubcopilot.com/mcp/` (puede requerir acceso a GitHub Copilot/MCP).
- Se registra una **OAuth App** una sola vez (registro estático de cliente): en `github.com/settings/developers → New OAuth App`:

| Campo | Valor |
|---|---|
| Application name | `LCA-DA-Course-MCP` |
| Homepage URL | `http://localhost` |
| Authorization callback URL | `http://127.0.0.1:8765/` (con la barra final) |

- *Register application* → *Generate a new client secret* (solo se muestra una vez) → en `python/.env`:
```bash
GITHUB_CLIENT_ID=tu_client_id
GITHUB_CLIENT_SECRET=tu_client_secret
```
```bash
cd python
uv run python m1/gh_auth/github_agent.py
```
- Usa `client.session("github")` + `load_mcp_tools(session)`; guarda el token en `.m1_github_token`. Salida esperada: `github: 44 tool(s) available` y el agente lista tu usuario y repos.
- **Flujo "bajo el capó"** (`step1.py`, `step2.py`, `step3.py`): 1) sondeo → `401` con `WWW-Authenticate` y metadatos del servidor de autorización; 2) consentimiento en navegador con **PKCE** (`code_verifier` / `code_challenge` S256) y callback en `127.0.0.1:8765`; 3) canje del código por `access_token` (`gho_…`) y reintento de la llamada con `Authorization: Bearer`. Ejecuta el paso 3 justo tras el 2 (el código caduca en minutos).
- Fallos típicos: puerto 8765 ocupado (`lsof -i :8765` + `kill`), timeout de 5 min (no usar entorno remoto), faltan variables en `.env`, token obsoleto (`rm python/.m1_github_token`), cuenta equivocada en el navegador.

### Quiz (respuestas)
1. ¿Cómo expone `langchain-mcp-adapters` las tools? → **D**: como objetos estándar de LangChain (`BaseTool`).
2. ¿Qué devuelve `get_tools()`? → **A**: lista de tools de LangChain de los servidores configurados.
3. ¿Por qué `ALLOWED = {"search_docs_by_lang_chain"}`? → **B**: restringe qué tools ve el agente.
4. ¿Cuándo hace falta `client.session()`? → **A**: conexión persistente y autenticada (p. ej. OAuth).

### Homework – Otro servidor MCP
**Archivo:** `python/m1/m1.6_homework.py` (solución: `m1.6_homework_filled.py`, usa DeepWiki `ask_question`).
- Servidores sugeridos sin autenticación: **DeepWiki** `https://mcp.deepwiki.com/mcp` · **X Docs** `https://docs.x.com/mcp`.
- **TODO 1:** construye y devuelve la lista de tools filtrada de un servidor.
- **TODO 2:** escribe una pregunta propia del dominio del servidor (no «qué es MCP»).
```bash
cd python
uv run ./m1/m1.6_homework.py
```
- Errores `Failed to multipart ingest runs` / `403` de LangSmith: no afectan, la respuesta se imprime igual. Si DeepWiki tarda minutos, es la primera indexación del repo.
- **Extensión:** dos servidores a la vez en un mismo `MultiServerMCPClient`.

**Más:** [Guía MCP (Python)](https://docs.langchain.com/oss/python/langchain/mcp) · [Especificación MCP](https://spec.modelcontextprotocol.io/) · [Servidores MCP](https://github.com/modelcontextprotocol/servers) · [langchain-mcp-adapters](https://github.com/langchain-ai/langchain-mcp-adapters)

---

## Lección 7 · Mensajes, hilos y checkpointers

### Objetivos
- Entender **mensajes**, **hilos (threads)** y **checkpointers**.
- Comprobar que un mismo `thread_id` conserva el historial y otro empieza de cero.
- Diseñar un escenario propio que demuestre persistencia, aislamiento y alcance del checkpointer.

### Conceptos
- **Mensajes:** el agente recibe/devuelve una lista (historial). Tipos: mensaje de usuario, `AIMessage` (texto o `tool_calls`), `ToolMessage`. La respuesta final suele ser `result["messages"][-1]`.
- **Hilo:** conversación continua identificada por `thread_id` en `config`. Mismo hilo → historial compartido; hilo distinto → historial separado.
- **Checkpointer:** guarda el estado del hilo entre llamadas. Sin él no hay dónde guardar el historial. En local: `MemorySaver` (solo vive en el proceso actual). En producción, infraestructura persistente. Permite también **pausar y reanudar** flujos.

### Laboratorio
**Archivo:** `python/m1/m1.7_messages_threads_checkpointers.py`

> ⚠️ Código reconstruido a partir de los fragmentos de la lección; si difiere del repo, manda el del repo.

```python
from deepagents import create_deep_agent
from langgraph.checkpoint.memory import MemorySaver

from models import model

agent = create_deep_agent(
    model=model,
    checkpointer=MemorySaver(),
)

thread_a = {"configurable": {"thread_id": "m1-7-thread-a"}}
thread_b = {"configurable": {"thread_id": "m1-7-thread-b"}}

# Hilo A, turno 1
agent.invoke(
    {"messages": [{"role": "user", "content": "Remember that my favorite colour is blue."}]},
    config=thread_a,
)

# Hilo A, turno 2 (debe recordar el color)
result = agent.invoke(
    {"messages": [{"role": "user", "content": "What is my favorite colour?"}]},
    config=thread_a,
)
print(result["messages"][-1].content)

# Hilo B (historial separado; no debe recordar)
result = agent.invoke(
    {"messages": [{"role": "user", "content": "What is my favorite colour?"}]},
    config=thread_b,
)
print(result["messages"][-1].content)
```
```bash
cd python
uv run python m1/m1.7_messages_threads_checkpointers.py
```
**Esperado:** hilo A responde «azul»; hilo B no sabe el color. Comprueba ambas trazas en LangSmith.

### Quiz (respuestas)
1. ¿Qué contiene `result['messages']`? → **B**: historial de la ejecución (usuario, asistente, herramientas).
2. ¿Qué identifica un `thread_id`? → **C**: una conversación / estado de ejecución guardado.
3. ¿Por qué añadir un checkpointer? → **A**: guardar el estado del hilo entre llamadas.
4. Pregunta de seguimiento con otro `thread_id` → **B**: empieza con estado separado; no hereda mensajes.

### Homework
**Archivo:** `python/m1/m1.7_homework.py` (solución: `m1.7_homework_filled.py`, ejemplo de una iguana).
Diseña un escenario que demuestre las **tres** cosas:
1. **Persistencia** dentro del mismo hilo entre `invoke()` separados.
2. **Aislamiento:** otro `thread_id` no recuerda el dato.
3. **Alcance del checkpointer:** un **agente nuevo con un `MemorySaver` nuevo**, preguntando por el `thread_id` de A, tampoco recuerda → la persistencia vive en la **instancia de `MemorySaver`**, no en la cadena `thread_id`.
- **TODO 1:** elige un dato a recordar y configura ≥2 hilos. **TODO 2:** ejecuta los turnos que lo demuestren.
```bash
cd python
uv run ./m1/m1.7_homework.py
```

**Más:** persistencia/checkpointers de LangGraph (docs.langchain.com).

---

## Lección 8 · Human-in-the-Loop (HITL)

### Objetivos
- Pausar al agente **antes** de una acción sensible (enviar email, modificar BD, borrar archivo) para que una persona **apruebe, edite, rechace o responda**.
- Permitir que la ejecución quede suspendida mientras espera.

### Piezas clave
| Pieza | Función |
|---|---|
| `interrupt_on` | Qué tools requieren revisión humana antes de ejecutarse |
| `checkpointer` | Guarda el estado pausado (`MemorySaver()` en local) |
| `thread_id` | Identifica el estado guardado; **al reanudar debe ser el mismo** |
| `Command(resume=...)` | Continúa la ejecución pausada con la decisión humana |

### Tipos de decisión (`allowed_decisions`)
- **approve:** ejecuta con los argumentos originales.
- **edit:** modifica los argumentos antes de ejecutar (ej. cambiar destinatario).
- **reject:** no ejecuta y devuelve al agente un mensaje de rechazo.
- **respond:** devuelve el mensaje humano como resultado sintético de la tool, **sin ejecutarla** (para tools tipo «preguntar al usuario»).

⚠️ **Nunca uses `respond` para bloquear tools con efectos secundarios** (`send_email`, `delete_file`): el modelo lo interpretaría como éxito. Para bloquear usa `reject`.
⚠️ Al **editar** argumentos, hazlo con moderación: cambios grandes pueden hacer que el modelo replantee su estrategia.

### Laboratorio 1 – Revisar una tool de email
**Archivo:** `python/m1/m1.8_hitl.py` (la tool `send_email` es un *mock*, no envía nada).

> ⚠️ Código reconstruido a partir de los fragmentos de la lección (el `model` y el prompt los define el repo; ajusta a tu `models.py`).

```python
from langchain_core.tools import tool
from deepagents import create_deep_agent
from langgraph.checkpoint.memory import MemorySaver
from langgraph.types import Command

from models import model

SYSTEM_PROMPT = "You are a helpful assistant that can send emails for the user."


@tool
def send_email(to: str, subject: str, body: str) -> str:
    """Send an email to a recipient."""
    return f"Email sent to {to} with subject {subject!r}. Body: {body}"


agent = create_deep_agent(
    model=model,
    tools=[send_email],
    system_prompt=SYSTEM_PROMPT,
    interrupt_on={"send_email": True},
    checkpointer=MemorySaver(),
)

config = {"configurable": {"thread_id": "m1-7-hitl-demo"}}

result = agent.invoke(
    {"messages": [{"role": "user",
                   "content": "Send an email to jane@example.com saying I will be 10 minutes late."}]},
    config=config,
    version="v2",
)

while result.interrupts:
    pending = result.interrupts[0].value
    decisions = []
    for req in pending["action_requests"]:
        print(f"\nApproval required for {req['name']}:")
        print(req["args"])

        choice = input("\nApprove, edit, or reject? (approve/edit/reject): ").strip().lower()
        if choice in ("approve", "yes", "y"):
            decisions.append({"type": "approve"})
        elif choice in ("edit", "e"):
            edited_args = dict(req["args"])
            edited_args["body"] = input("New email body: ")
            decisions.append({"type": "edit",
                              "edited_action": {"name": req["name"], "args": edited_args}})
        else:
            decisions.append({"type": "reject", "message": "User rejected this email draft."})

    result = agent.invoke(Command(resume={"decisions": decisions}), config=config, version="v2")
```
```bash
cd python
uv run python m1/m1.8_hitl.py
```
**Ejercicio:** ejecútalo **3 veces** probando `approve`, `edit` (con nuevo cuerpo) y `reject`. Debe verse la tool pendiente antes de cada decisión; compara en LangSmith.

### Laboratorio 2 – Preguntar al usuario (`respond`)
**Archivo:** `python/m1/m1.8_hitl_respond.py` (solo Python; requiere `questionary`).

Idea central: decisiones **restringidas por tool**:
```python
interrupt_on={
    "ask_user": {"allowed_decisions": ["respond"]},
    "send_email": {"allowed_decisions": ["approve", "edit", "reject"]},
}
```
- El cuerpo de `ask_user(question, choices)` es un **marcador**: la tool nunca se ejecuta, la respuesta humana ocupa su lugar.
- Imponer la restricción por framework es más fiable que pedirla en el prompt.
- `questionary.select(...)` da un menú con flechas en terminal; podría sustituirse por un formulario web o un botón de Slack sin cambiar la lógica.
- Escenario: «Email professor.weng@university.edu that I'll be late…»: primero pregunta si disculparse o pedir una prórroga, luego redacta el correo que pasa por la revisión de `send_email`.
```bash
cd python
uv run python m1/m1.8_hitl_respond.py
```
> Estructura del bucle: si `req["name"] == "ask_user"` → `{"type": "respond", "message": seleccion}`; si es `send_email` → mismo manejo approve/edit/reject del Lab 1.

### Quiz (respuestas)
1. `interrupt_on` → **B**: nombra las llamadas que deben pausarse para revisión humana.
2. ¿Por qué HITL necesita checkpointer? → **A**: guardar el estado pausado y reanudarlo.
3. ¿Por qué el mismo `thread_id` al reanudar? → **B**: para que el checkpointer encuentre el estado.
4. `Command(resume=...)` → **B**: continúa la ejecución con la decisión humana.
5. Editar una llamada → **B**: se ejecuta con los argumentos revisados.
6. Rechazar → **B**: no se ejecuta y el agente recibe un resultado de cancelación.

### Homework – Tu propia tool de acción
**Archivo:** `python/m1/m1.8_homework.py` (solución: `m1.8_homework_filled.py`, tool `post_tweet`).
- **TODO 1:** define una tool `@tool` con efecto secundario (tuit, reservar sala, borrar archivo…). Puede devolver un string de confirmación.
- **TODO 2:** configura `interrupt_on` con tu propia lista `allowed_decisions` y escribe system prompt + petición inicial que lleven al modelo a proponer la tool. Prueba un camino de aprobación/edición y otro de rechazo.
```bash
cd python
uv run ./m1/m1.8_homework.py
```
- **Extensión opcional:** pedir revisión solo cuando los argumentos sean arriesgados con un predicado `when` dentro de `interrupt_on` (ej. `send_message(channel, content)` donde `#alerts` es arriesgado). Si no interrumpe, comprueba que el modelo llamó a la tool.

**Más:** [HITL (Deep Agents)](https://docs.langchain.com/oss/python/deepagents/human-in-the-loop)

---

## Test Your Skills · Construye un persona «juez»

**Objetivo:** unir todo el Módulo 1 en un **test de personalidad** que te asigna un producto real de LangChain según tu estilo.

**Flujo:** quiz de 8 preguntas → un agente con tu persona suma rasgos → asigna producto (`PRODUCT_MATCHES`) → apruebas/editas/rechazas la «publicación» en X (simulada, no sale de tu terminal) → la tarjeta se muestra en ASCII y se guarda en `output/`.

**Archivo de trabajo:** `python/m1/Practice/judge_card_practice.py` · solución: `judge_card_practice_filled.py`. Helpers ya hechos en `judge_card_helpers.py`: `run_quiz()`, `PRODUCT_MATCHES`, `render_card()`, `post_card()`, `run_judge()`, `TOOL_SEQUENCE`.

| TODO | Lección | Qué hacer |
|---|---|---|
| 1 | 1.4 System Prompt | Escribe tu persona juez (nombre y tono) |
| 2 | 1.5 Tools | Completa `score_and_match()`: puntuaciones de rasgos → producto asignado |
| 3 | 1.6 MCP (opcional) | Basa el veredicto en un dato real del producto vía MCP |
| 4 | 1.7 Hilos | Añade un segundo persona en su propio hilo y compara tarjetas |
| 5 | 1.8 HITL | Configura `interrupt_on` para exigir tu aprobación antes de publicar |
| 6 | 1.3 Modelos (opcional) | Usa `strong_model` y compara el timing cómico |

```bash
cd python
uv run python m1/Practice/judge_card_practice.py
```
Extra: haz una captura de tu tarjeta y compártela en X/LinkedIn etiquetando a @LangChain. Intenta resolverlo sin mirar la solución.

---

## Resumen del Módulo 1 (chuleta)

| Concepto | Idea clave | Código |
|---|---|---|
| Agente mínimo | Modelo + harness | `create_deep_agent(model=model)` |
| Respuesta | Último mensaje | `result["messages"][-1].text` |
| Modelo | Una línea en `models.py` | `init_chat_model("proveedor:modelo")` |
| System prompt | Persona/dominio/restricciones; hay que **pasarlo** | `system_prompt=SYSTEM_PROMPT` |
| Prompt caching | Prefijo idéntico <5 min → lectura de caché (−49 % a −80 % coste) | automático |
| Tools | **Aditivas**; el docstring decide cuándo se usa | `@tool` + `tools=[...]` |
| MCP | Tools de servidores remotos como tools locales | `MultiServerMCPClient` + `get_tools()` |
| Hilos | Mismo `thread_id` = misma conversación | `config={"configurable": {"thread_id": ...}}` |
| Checkpointer | Guarda el estado; vive en la instancia | `checkpointer=MemorySaver()` |
| HITL | Pausar antes de acciones sensibles | `interrupt_on` + `Command(resume=...)` |

## Lista de comprobación del módulo

- [ ] Vídeos de intro y Lección 1 vistos
- [ ] Lecciones 2 y 3 ejecutadas (cambié de modelo)
- [ ] Lección 4: persona + caché (2 ejecuciones) + homework de dominio
- [ ] Lección 5: Lab SQL + homework
- [ ] Lección 6: Lab MCP + homework
- [ ] Lección 7: Lab hilos + homework
- [ ] Lección 8: Lab 1 y 2 + homework
- [ ] Test Your Skills completado
- [ ] Encuesta de feedback del Módulo 1

**Siguiente:** Módulo 2 · Entorno de ejecución (sistema de archivos, backends, sandboxes y `LocalShell`, intérprete).

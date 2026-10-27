# Módulo 0 · Bienvenida al curso y preparación del entorno

> Curso: **Introduction to Deep Agents** (LangChain Academy)
> Sección de la plataforma: *Welcome to the Course* (6 elementos)
> Tiempo estimado: 30–45 min (la mayor parte es instalar y configurar claves)

## 1. Qué contiene esta sección

| # | Elemento en la plataforma | Tipo | Qué hacer |
|---|---|---|---|
| 1 | Welcome | Vídeo (2 min) | Verlo: presentación del curso |
| 2 | Getting Set Up (Python) | Vídeo (2 min) | Verlo y seguir el texto de abajo |
| 3 | Getting Set Up – Text (Python) | Texto | **Seguir paso a paso (sección 3 de este documento)** |
| 4 | Getting Set Up (TypeScript) | Vídeo (3 min) | Solo si vas a usar TypeScript |
| 5 | Getting Set Up – Text (TypeScript) | Texto | Solo si vas a usar TypeScript |
| 6 | Language Translation | Vídeo (<1 min) | Cómo traducir las lecciones (ver nota abajo) |

> **Recomendación:** haz el curso en **Python** (es el lenguaje con todas las funcionalidades; en TypeScript faltan algunas, p. ej. `delete` y `respond` en HITL).

> **Traducción de lecciones:** las lecciones de texto indican *"For translation, open lesson in new tab and use Chrome translate"*. Este conjunto de documentos en español sustituye a eso.

## 2. Qué vas a construir en el curso (mapa general)

El curso tiene **5 módulos**:

1. **Módulo 1 – Construir un Deep Agent:** modelos, system prompt, herramientas, MCP, hilos/checkpointers y aprobación humana (HITL).
2. **Módulo 2 – Entorno de ejecución:** sistema de archivos, *backends*, sandboxes / `LocalShell`, intérprete.
3. **Módulo 3 – Gestión de contexto:** resumen y *offload*, *skills*, memoria.
4. **Módulo 4 – Subagentes:** delegación, equipo de subagentes, subagentes dinámicos.
5. **Módulo 5 – Proyecto final:** visión general, despliegue local, asistente de ventas.

## 3. Preparación del entorno (Python)

### 3.1 Requisitos previos

- **Python 3.11 – 3.14**
- **uv** (gestor de paquetes/entornos de Python): <https://docs.astral.sh/uv/>
- **API key de un proveedor de LLM.** El curso usa **Anthropic** por defecto (crear clave en la consola de Anthropic).
- **API key de LangSmith** (para ver las trazas): <https://smith.langchain.com> → *Settings → API Keys*.
- **API key de Tavily** (opcional, solo para los laboratorios de los módulos 4 y 5: búsqueda web).
- **Windows:** el curso se ejecuta mediante **WSL** (Windows Subsystem for Linux).

> Tu caso (Windows): instala WSL2 con Ubuntu y haz todo el curso desde la terminal de WSL.

### 3.2 Instalar `uv`

```bash
# macOS / Linux / WSL
curl -LsSf https://astral.sh/uv/install.sh | sh

# macOS con Homebrew
brew install uv

# Windows (PowerShell), si no usas WSL
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
```

### 3.3 Clonar el repositorio del curso

```bash
git clone --depth 1 https://github.com/langchain-ai/lca-deepagents.git
cd lca-deepagents/python
```

### 3.4 Configurar variables de entorno

```bash
cp .env.example .env
```

Edita `.env` y completa como mínimo:

```bash
LANGSMITH_API_KEY=tu_clave
LANGSMITH_TRACING=true
LANGSMITH_PROJECT=lca-deepagents
ANTHROPIC_API_KEY=tu_clave
# Opcionales:
# OPENROUTER_API_KEY=...
# TAVILY_API_KEY=...
```

Notas:

- Si estás **fuera de EE. UU.**, descomenta el *endpoint regional* de LangSmith (UE o APAC) que aparece en el `.env.example`. (Estás en España → usa el de **UE**.)
- El curso usa `load_dotenv(override=True)`: los valores de `.env` **tienen prioridad** sobre las variables del sistema.
- Si no quieres crear cuenta en LangSmith aún: `LANGSMITH_TRACING=false`.

### 3.5 Instalar dependencias

```bash
uv sync
```

### 3.6 Verificar la instalación

```bash
uv run python env_utils.py
```

Debes ver cada clave **enmascarada**. Si alguna aparece como `<not set>`, rellénala en `python/.env`.

### 3.7 Solución de problemas

| Síntoma | Solución |
|---|---|
| `ModuleNotFoundError: No module named 'dotenv'` | Ejecuta con `uv run python env_utils.py` o activa el entorno (`source .venv/bin/activate`; en Windows nativo `.venv\Scripts\activate`) |
| Errores de trazado de LangSmith | Revisa `LANGSMITH_TRACING=true` y la clave; o pon `LANGSMITH_TRACING=false` |
| Versión de Python incorrecta | `uv sync` instala la versión adecuada automáticamente |

### 3.8 Opcional: tutor con agente de código

```bash
cd lca-deepagents
npx skills add langchain-ai/lca-tutors/lca-deepagents
```

Luego se invoca con `/lca-deepagents` desde tu agente de código.

## 4. (Opcional) Preparación en TypeScript

Resumen (el detalle está en la lección *Getting Set Up – Text (TypeScript)*):

- Repo: el mismo (`lca-deepagents`), carpeta `typescript/`.
- Gestor de paquetes: **pnpm**. Instalar dependencias con `pnpm install` dentro de `typescript/`.
- Los scripts se ejecutan con `pnpm tsx ./ruta/script.ts`.
- Los imports relativos llevan extensión `.js` (p. ej. `../models.js`) aunque el fichero sea `.ts`.

## 5. Lista de comprobación antes de pasar al Módulo 1

- [ ] Python 3.11+ y `uv` instalados
- [ ] Repo `lca-deepagents` clonado
- [ ] `python/.env` con clave de Anthropic (u otro proveedor) y de LangSmith
- [ ] `uv sync` ejecutado sin errores
- [ ] `uv run python env_utils.py` muestra las claves enmascaradas
- [ ] Cuenta de LangSmith accesible (para ver trazas en los laboratorios)

**Siguiente:** `01-Modulo-1-Construyendo-un-Deep-Agent.md`

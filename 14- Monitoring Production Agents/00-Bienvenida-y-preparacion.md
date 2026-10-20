# Bienvenida y preparación · Monitoring Production Agents

> **Curso:** Monitoring Production Agents (LangChain Academy)
> **Fuentes:** lecciones oficiales en texto (páginas de `langchain-ai.github.io/lca-lessons/production-monitoring/`, incrustadas en la plataforma) y repositorio público `langchain-ai/lca-production-monitoring` (commit `141c19e`, carpeta `python/`). Página: https://academy.langchain.com/courses/take/production-monitoring
> **Nota de fidelidad:** este curso se imparte con **lecciones en texto**. Los vídeos de Descript (laboratorios y capstone) se enlazan pero **sin transcripción accesible**, por lo que no se resumen; tampoco hay texto en los vídeos «Welcome», «Language Translation», introducciones de módulo en vídeo y «Conclusion». Se traduce la **versión en texto**. Los bloques de código, comandos y prompts van **sin modificar** (solo Python; no hay lecciones en TypeScript); los prompts de ejemplo y las salidas se dejan en inglés. Las imágenes no se incluyen. Las preguntas de test que aparecen dentro de los laboratorios sí se traducen, con su respuesta; **los cuestionarios de la plataforma (p. ej. el «Capstone Quiz») y las encuestas no se han leído ni se incluyen**.

## Qué es este curso

Curso de LangChain Academy sobre **monitorización de agentes en producción** con LangSmith: costes, analítica de producto (Insights), calidad (sentimiento, errores, latencia, pruebas A/B) y seguridad (inyección de prompts, PII). Los laboratorios usan **trazas ya preparadas** que subes a tu proyecto; no necesitas un agente tuyo en producción. El curso **no** enseña a instrumentar el trazado (para eso, el curso Building Reliable Agents).

| Módulo | Tema | Lecciones |
|---|---|---|
| 1 | Monitorización del coste | Introducción, Token and Cost Breakdowns, Setting Up Cost Tracking, Viewing Costs in the UI, Lab |
| 2 | Analítica de producto con Insights | Introducción, Analyze Trends with Insights, Lab (requiere plan Plus; opcional) |
| 3 | Monitorizar la calidad | Introducción, Tracking User Sentiment, Monitoring Errors and Latency, A/B Testing Prompt Versions, Lab |
| 4 | Monitorización de seguridad | Introducción, Online Evals for Security Monitoring, Dashboards and Alerts for Security, Lab |
| Capstone | Agente de soporte de ACME | Capstone (texto) + cuestionario en la plataforma |

Los vídeos «Welcome», «Language Translation», las introducciones de módulo en vídeo y «Conclusion» no tienen texto accesible.

## Preparación (lección oficial «Getting Started · Python»)

## Monitorización en producción — Python

### Introducción

¡Te damos la bienvenida al curso **Production Monitoring** de LangChain Academy!

---

### Trazar tu agente

Para seguir los laboratorios subirás nuestras trazas ya preparadas, así que no necesitas un agente tuyo en producción para completar el curso.

Si quieres seguirlo con tu propio agente en producción, también está genial. Sin embargo, este curso **no** enseña cómo instrumentar tu agente con trazado. Si necesitas configurarlo, tienes dos opciones:

1. Consultar nuestro curso anterior, [Building Reliable Agents](https://academy.langchain.com/courses/building-reliable-agents), que cubre el trazado desde cero
2. Abrir un proyecto vacío en LangSmith y seguir las guías de configuración que se muestran allí

---

### 🚀 Preparación

#### Requisitos previos

* Se recomienda el navegador Chrome
* Asegúrate de usar Python >=3.12, <=3.13 [Más información](#python-virtual-environments)
* Un gestor de paquetes/proyectos: [uv](https://docs.astral.sh/uv/) (recomendado) o [pip](https://pypi.org/project/pip/)

#### Cuenta de LangSmith

Crea una cuenta de [LangSmith](https://smith.langchain.com/) si aún no tienes una y luego crea una clave de API. La necesitarás para tu archivo `.env` más adelante.

*(Imágenes: panel de LangSmith y claves de API de LangSmith.)*

Para más información sobre LangSmith, consulta nuestra documentación [aquí](https://docs.langchain.com/langsmith/home).

#### Claves de API del proveedor de modelos

Varias funciones de este curso (Insights y los evaluadores online) requieren que haya una clave de un proveedor de modelos guardada en LangSmith para funcionar. Puedes obtener una clave de cualquiera de los principales proveedores de modelos en la nube y guardarla en **Settings > Integrations > Provider Secrets**. Hazlo ahora para tenerla lista cuando la necesites.

#### Clonar el repositorio

```bash
# Clone the repo (shallow - latest code only)
git clone --depth 1 https://github.com/langchain-ai/lca-production-monitoring.git
cd lca-production-monitoring/python
```

#### Configurar las variables de entorno

Haz una copia de example.env y rellena tus claves.

```bash
cp example.env .env
```

Edita el archivo `.env`:

```bash
# Required for evaluation and tracing
LANGSMITH_API_KEY='your_langsmith_api_key_here'
LANGSMITH_TRACING=true
LANGSMITH_PROJECT=lca-production-monitoring
# Uncomment the following if you are on the EU instance:
#LANGSMITH_ENDPOINT=https://eu.api.smith.langchain.com
```

#### Instalar las dependencias

Crea un entorno virtual e instala las dependencias. [Más información](#python-virtual-environments)

Con uv (recomendado)

```bash
uv sync
```

Con pip

```bash
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

#### Verificación de la preparación

Tras completar la sección de preparación, recomendamos ejecutar este comando para verificar tu entorno:

Con uv

```bash
uv run python env_utils.py
```

Con pip

```bash
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
python env_utils.py
```

[Si el script señala problemas, consulta esta sección más abajo.](#setup-verification-issues)

#### Ejecutar scripts

Este curso usa scripts de Python (no notebooks).

Con uv (recomendado)

```bash
# Example: upload traces
uv run python ./python/module-1/upload_traces.py --project ACME-cost
```

Con pip

```bash
source .venv/bin/activate  # On Windows: .venv\Scripts\activate

# Example: upload traces
python ./python/module-1/upload_traces.py --project ACME-cost
```

#### Si usas agentes de código en el curso

Puedes dar a tu agente acceso a la documentación de LangSmith. Las instrucciones están [aquí](https://docs.langchain.com/use-these-docs).

### 🎓 Lecciones

#### Módulo 1: Monitorización del coste

* **Lección 1 — Desglose de tokens y costes.** Construir agentes a escala introduce costes de uso no triviales. LangSmith registra automáticamente el uso de tokens y los costes de LLM de los principales proveedores, y permite enviar datos de coste personalizados para cualquier componente adicional.
* **Lección 2 — Seguimiento de costes.** Configura LangSmith para rastrear tanto los costes de LLM (calculados a partir del recuento de tokens) como costes personalizados de otros componentes de tu pipeline.
* **Lección 3 — Ver los costes.** Explora el uso y el gasto en tres vistas de la interfaz de LangSmith: el árbol de trazas, la tabla de ejecuciones y el panel de monitorización.
* **Laboratorio del Módulo 1.** Sube trazas a un proyecto de LangSmith y usa el panel de monitorización para investigar un pico de coste y desglosar el gasto por cliente.
* **Quiz del Módulo 1.**

#### Módulo 2: Monitorización de analítica de producto

* **Lección 1 — Analizar tendencias con Insights.** Cuando tienes miles de conversaciones a la semana, necesitas alejarte para ver el conjunto. Insights lee y agrupa hasta 1.000 trazas en categorías y produce un informe con las tendencias clave de tus datos.
* **Laboratorio del Módulo 2.** Explora dos formas de usar Insights para la analítica de producto; ambas parten del mismo lote de trazas pero abordan el análisis desde direcciones opuestas.
* **Quiz del Módulo 2.**

#### Módulo 3: Monitorización de la calidad

* **Lección 1 — Monitorizar latencia y errores.** Configura alertas para picos de errores y de latencia y enrútalas a Linear para el seguimiento de incidencias y a Datadog para la monitorización del rendimiento.
* **Lección 2 — Monitorizar el sentimiento del usuario.** Tu agente puede responder rápido, evitar errores y aun así dejar frustrados a los usuarios. El sentimiento del usuario cubre el hueco que dejan las alertas de latencia y errores.
* **Lección 3 — Pruebas A/B.** Despliega dos versiones de un prompt en paralelo, etiqueta cada ejecución con la versión que usó y compara los resultados en el panel para medir cuál rinde mejor.
* **Laboratorio del Módulo 3.** Sube un lote de trazas y usa los paneles de LangSmith para determinar qué versión de la aplicación rindió mejor.
* **Quiz del Módulo 3.**

#### Módulo 4: Monitorización de la seguridad

* **Lección 1 — Monitorizar la seguridad.** Los agentes basados en LLM son no deterministas y los usuarios adversarios encontrarán formas creativas de explotarlo. Configura evaluadores online como una capa de defensa en profundidad.
* **Lección 2 — Configurar alertas.** Configura paneles para visualizar las tendencias de inyección de prompts y una alerta de PagerDuty para avisar a tu equipo en el momento en que se filtre información personal (PII).
* **Laboratorio del Módulo 4.** Construye un panel de inyección de prompts y configura alertas de filtración de PII mediante evaluadores online.
* **Quiz del Módulo 4.**

#### Proyecto final (Capstone)

* **Quiz del Capstone.** Aplica tus habilidades de monitorización a un sistema de atención al cliente ya construido, trabajando el seguimiento de costes, Insights, la evaluación de seguridad y más.

### 📖 Recursos relacionados

#### Problemas de la verificación de la preparación

**Qué comprueba la verificación:**  
- ✅ Ubicación y versión del ejecutable de Python (debe ser >=3.12, <=3.13)  
- ✅ Que el entorno virtual esté correctamente activado  
- ✅ Que los paquetes requeridos estén instalados con las versiones correctas  
- ✅ Que los paquetes estén en el site-packages de la versión correcta de Python  
- ✅ Que las variables de entorno (claves de API) estén correctamente configuradas

**Problemas de configuración y soluciones:**

ImportError al ejecutar env\_utils.py

Si ves un error como `ModuleNotFoundError: No module named 'dotenv'`, probablemente estás ejecutando Python fuera del entorno virtual.

**Solución:**  
- Usa `uv run python xxx.py` (recomendado), o  
- Activa primero el entorno virtual:  
- macOS/Linux: `source .venv/bin/activate`  
- Windows: `.venv\Scripts\activate`

Conflictos de variables de entorno

Si ves un aviso sobre «ENVIRONMENT VARIABLE CONFLICTS DETECTED», tienes claves de API definidas en el entorno de tu sistema que difieren de las de tu archivo .env. Como `load_dotenv()` no sobrescribe por defecto las variables existentes, se usarán los valores de tu sistema.

**Soluciones:**  
1. Elimina las variables de entorno del sistema en conflicto (los comandos se muestran en el aviso)  
2. Usa `load_dotenv(override=True)` en tus scripts para forzar que los valores de .env tengan prioridad  
3. Actualiza tu archivo .env para que coincida con el entorno de tu sistema

Errores de trazado de LangSmith

Si ves «LANGSMITH\_TRACING is enabled but LANGSMITH\_API\_KEY still has the example/placeholder value», debes definir una clave de API de LangSmith válida en tu archivo .env.

Versión de Python incorrecta

Si ves un aviso de que la versión de Python no cumple los requisitos, necesitas Python >=3.12 y <=3.13.

**Solución:**  
- Si usas `uv`: ejecuta `uv sync`, que instalará automáticamente la versión correcta de Python  
- Si usas pip: instala Python 3.12 o 3.13 con [pyenv](#python-virtual-environments) o desde [python.org](https://www.python.org/downloads/)

#### Entornos virtuales de Python

Gestionar tu versión de Python suele hacerse mejor con entornos virtuales. Esto te permite elegir una versión de Python para el curso independiente de la versión de Python del sistema.

Con uv (recomendado)
`uv` instalará una versión de Python compatible con las versiones especificadas en el `pyproject.toml` dentro del directorio `.venv` al ejecutar el `uv sync` indicado arriba. Usará esa versión al invocar con `uv run`. Para más información, consulta [uv](https://docs.astral.sh/uv/).

Con pyenv + pip

Si usas pip en lugar de uv, quizá prefieras pyenv para gestionar tus versiones de Python. Para más información, consulta [pyenv](https://github.com/pyenv/pyenv).

```bash
pyenv install 3.13
pyenv local 3.13
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

`example.env` de `python/` (en el repositorio):

```bash
# Required
OPENAI_API_KEY='your_openai_api_key_here'

# Optional, used by the question generator
ANTHROPIC_API_KEY='your_anthropic_api_key_here'

# Required for evaluation and tracing
LANGSMITH_API_KEY='your_langsmith_api_key_here'
LANGSMITH_TRACING=true
LANGSMITH_PROJECT=lca-reliable-agents
# Uncomment the following if you are on the EU instance:
#LANGSMITH_ENDPOINT=https://eu.api.smith.langchain.com
```

`pyproject.toml` de `python/`:

```toml
[project]
name = "lca-production-monitoring"
version = "0.1.0"
description = "OfficeFlow agent with LangSmith production monitoring"
requires-python = "==3.12.0"
dependencies = [
    "langchain",
    "langchain-anthropic",
    "langchain-classic>=1.0.7",
    "langchain-community",
    "langchain-core>=1.3.3",
    "python-dotenv",
    "fastapi",
    "uvicorn",
    "ddtrace>=4.8.2",
    "openai>=2.29.0",
    "numpy>=2.4.2",
    "langsmith>=0.8.18",
    "click>=8.3.1",
    "rich>=14.3.3",
    "aiohttp>=3.13.4",
    "pygments>=2.20.0",
    "requests>=2.33.0",
    "starlette>=1.3.1",
    "urllib3>=2.7.0",
]
```

**Notas sacadas del repositorio (no de la lección):** `pyproject.toml` exige Python `==3.12.0` y no incluye integradores de otros proveedores aparte de `langchain-anthropic` y `openai`; los scripts de subida solo usan el SDK de LangSmith. El agente del capstone usa `gpt-5-nano` / `gpt-5-mini` y el generador de clientes `gpt-5` (OpenAI). `env_utils.py` (≈26 KB) es el verificador de entorno que invoca la lección y no se reproduce.

## Adaptación a tu configuración (DeepSeek) — sugerencia mía, NO probada

Los laboratorios **suben trazas ya hechas**, por lo que el código del curso no llama a ningún modelo; el uso de un proveedor de modelos está en LangSmith (Insights y evaluadores online, con la clave guardada en **Settings > Integrations > Provider Secrets**). Qué hacer con DeepSeek **no lo sé y no lo he probado**:

- **No he comprobado** si LangSmith admite DeepSeek como proveedor para Insights/evaluadores; habría que mirar la lista de proveedores en *Provider Secrets*. Si no, tendrías que guardar una clave de OpenAI o Anthropic (con coste, ver las notas de cada laboratorio).
- Si quisieras usar DeepSeek en tu propio código con LangChain: `init_chat_model("deepseek:deepseek-chat", timeout=60, max_retries=2)` con `DEEPSEEK_API_KEY` en `.env` e instalando `langchain-deepseek` (que **no** está en el `pyproject.toml` del curso).

## Siguiente

`01-Modulo-1-Monitorizacion-del-coste.md`

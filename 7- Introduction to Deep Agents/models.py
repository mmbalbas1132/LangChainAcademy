"""
Modelos compartidos del curso «Introduction to Deep Agents» (Módulo 1, Lección 3).

Todos los fragmentos de las guías hacen ``from models import model`` (o
``from models import model, strong_model``): así se cambia de modelo en UN solo
sitio, sin tocar el prompt, las herramientas ni el comportamiento del agente.

Es el equivalente de ``python/models.py`` del repositorio del curso
(``langchain-ai/lca-deepagents``). Ejecuta los fragmentos desde la carpeta raíz
del curso para que ``import models`` lo encuentre.

Cómo cambiar de modelo
----------------------
Deja activa UNA sola línea de ``model`` (comenta las demás). Hace falta la clave del
proveedor en el ``.env`` de la raíz de LangChainAcademy:

* Anthropic (curso) .... ``ANTHROPIC_API_KEY``
* OpenAI ............... ``OPENAI_API_KEY``
* DeepSeek (tuyo) ...... ``DEEPSEEK_API_KEY`` + ``pip install langchain-deepseek``
* Ollama (local) ....... sin clave; ``ollama pull qwen2.5:7b`` antes

⚠️ Los deep agents necesitan llamadas a herramientas fiables. Con modelos pequeños
(7B) es normal que ignoren el prompt o entren en bucle: es una limitación del
modelo, no un error tuyo.
"""

from dotenv import load_dotenv
from langchain.chat_models import init_chat_model

load_dotenv()  # carga el .env de la raíz de LangChainAcademy (se busca hacia arriba)

# --- Modelo habitual: rápido y barato (por defecto del curso) -----------------
model = init_chat_model("anthropic:claude-haiku-4-5")
# model = init_chat_model("ollama:qwen2.5:7b")                # local, sin clave
# model = init_chat_model("openai:gpt-4.1-mini")
# model = init_chat_model("openai:gpt-4.1")
# model = init_chat_model("deepseek:deepseek-chat", timeout=60, max_retries=2)   # tu configuración

# --- Modelo «fuerte» para pasos que necesitan más razonamiento (Módulos 4 y 5) -
# El curso lo usa para el editor del boletín y el asistente de ventas.
strong_model = init_chat_model("anthropic:claude-sonnet-5-5")
# strong_model = init_chat_model("openai:gpt-4.1")
# strong_model = init_chat_model("deepseek:deepseek-chat", timeout=120, max_retries=2)  # tu configuración

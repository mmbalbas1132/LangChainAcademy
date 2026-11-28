"""
EJEMPLO FINAL DEL MÓDULO 1 · Chef personal integrador
======================================================

Un único programa que reúne TODO lo explicado en el Módulo 1 del curso
"Introduction to LangChain - Python":

    Lección 1 · Modelo (init_chat_model + parámetros), create_agent, invoke,
                historial, streaming, system prompt, estructura en el prompt
                y salida estructurada (response_format).
    Lección 2 · Herramientas (@tool con nombre y descripción), tool_calls,
                ToolMessage, búsqueda web con Tavily, trazas con LangSmith.
    Lección 3 · Memoria a corto plazo: InMemorySaver + thread_id.
    Lección 4 · Mensajes multimodales: bloques text + image en Base64.
    Lección 5 · Proyecto Personal Chef (+ reto extra de la foto de la nevera).

Requisitos
----------
* Archivo .env con OPENAI_API_KEY y TAVILY_API_KEY
  (opcional: LANGSMITH_API_KEY + LANGSMITH_TRACING=true para ver las trazas).
* Paquetes: langchain, langchain-openai, langgraph, tavily-python,
  python-dotenv, pydantic.

Uso
---
    python 01-Modulo-1-Ejemplo-Final.py                 # demos de texto + imagen de img/ si existe
    python 01-Modulo-1-Ejemplo-Final.py otra_foto.jpg   # usa tu propia imagen en la demo multimodal
"""
# Convierte datos binarios a texto en Base64 para enviarlos al modelo (Lección 4). En Python 3.9+ es parte de la stdlib.
import base64
# Acceso al interprete, rutas de archivos y directorios, impresión bonita y tipado.
import sys
# Permite construir rutas de archivos y directorios de forma portable (Windows, Linux, MacOS).
from pathlib import Path
# Pretty Print: imprime estructuras de datos complejas de forma legible.
from pprint import pprint
# Tipado de datos: Any, Dict, List, Optional.
from typing import Any, Dict, List, Optional

from dotenv import load_dotenv
from langchain.agents import create_agent
from langchain.chat_models import init_chat_model
from langchain.messages import HumanMessage
from langchain.tools import tool
from langgraph.checkpoint.memory import InMemorySaver
from pydantic import BaseModel
from tavily import TavilyClient

# Carga OPENAI_API_KEY, TAVILY_API_KEY y (opcional) las variables LANGSMITH_*
# del archivo .env. Si LANGSMITH_TRACING=true, las ejecuciones se trazan solas.
load_dotenv()

# En Windows la consola puede no admitir los emojis o símbolos que a veces
# devuelve el modelo: forzamos UTF-8 (y sustituimos lo imposible) para no fallar.
# En Lynux no es necesario, pero no hace daño. En MacOS la consola ya es UTF-8.
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

# Carpeta raíz del curso (contiene resources/ e img/). Los ejemplos viven en
# subcarpetas, así que se calcula desde la ubicación de ESTE archivo: funciona
# igual lo ejecutes desde donde lo ejecutes.
RAIZ_CURSO = Path(__file__).resolve().parent.parent
RUTA_IMAGEN = RAIZ_CURSO / "img" / "IMG_20261022_121441.jpg"   # foto por defecto


# =============================================================================
# 1. MODELO (Lección 1.1 – 1.3)
# =============================================================================
# init_chat_model crea el "cerebro" del agente. Los parámetros extra se pasan
# directamente al modelo. Cambiar de proveedor es cambiar el nombre del modelo
# (y poner su clave en el .env).
MODELO = init_chat_model(
    model="gpt-5-nano",   # barato y de rendimiento decente (elección del curso)
    temperature=1.0,      # aleatoriedad de la salida (valor usado en el notebook)
    timeout=60,           # segundos máximos de espera antes de cancelar
    max_retries=6,        # reintentos si la petición falla
    # max_tokens se omite a propósito para no recortar recetas largas;
    # añádelo (p. ej. max_tokens=1000) si quieres un tope de longitud.
)


# =============================================================================
# 2. HERRAMIENTAS (Lección 2.2 y 2.5)
# =============================================================================
# TavilyClient() lee TAVILY_API_KEY del entorno.
tavily_client = TavilyClient()


@tool(
    "web_search",  # nombre visible para el modelo (snake_case)
    description="Busca información en la web, por ejemplo recetas que usen los ingredientes indicados.",
)
def web_search(query: str) -> Dict[str, Any]:
    """Busca en la web con Tavily y devuelve el diccionario de resultados.

    Args:
        query: Texto de la búsqueda (por ejemplo, "recipes with chicken and rice").

    Returns:
        Diccionario con los resultados (artículos y páginas) que devuelve Tavily.
    """
    return tavily_client.search(query)


# =============================================================================
# 3. PROMPT Y ESQUEMA DE SALIDA (Lección 1.8 – 1.11)
# =============================================================================
# System prompt: rol + herramienta disponible + qué devolver (Lección 5).
SYSTEM_PROMPT = """

Eres un chef personal. El usuario te dará una lista de ingredientes que le han sobrado en casa.

Usa la herramienta de búsqueda web para buscar recetas que se puedan preparar con esos ingredientes.

Devuelve sugerencias de recetas y, si el usuario lo pide, las instrucciones completas de la receta.

Responde siempre en español de España (usa "tú", medidas habituales en España y vocabulario peninsular).

"""


class Receta(BaseModel):
    """Esquema de salida estructurada: los campos que el agente debe rellenar."""

    nombre: str                     # nombre de la receta
    ingredientes_usados: List[str]  # ingredientes del usuario que aprovecha
    pasos: List[str]                # instrucciones en orden
    tiempo_aproximado: str          # duración estimada, en texto libre


# =============================================================================
# 4. AGENTES (Lección 1.4, 3.2 y 5.2)
# =============================================================================
def crear_chef(estructurado: bool = False):
    """Crea un agente chef con herramienta de búsqueda y memoria.

    Cada agente lleva su propio ``InMemorySaver``: la memoria vive en el proceso
    y se separa por ``thread_id`` (mismo id = misma conversación).

    Args:
        estructurado: Si es True, el agente devuelve además un objeto ``Receta``
            en ``response["structured_response"]`` (``response_format``).

    Returns:
        El agente creado con ``create_agent``.
    """
    opciones = dict(
        model=MODELO,                    # modelo ya inicializado (Lección 1.4, forma 1)
        tools=[web_search],              # lista de herramientas (Lección 2.3)
        system_prompt=SYSTEM_PROMPT,     # rol del agente (Lección 1.8)
        checkpointer=InMemorySaver(),    # memoria a corto plazo (Lección 3.2)
    )
    if estructurado:
        opciones["response_format"] = Receta   # salida estructurada (Lección 1.11)
    return create_agent(**opciones)


# =============================================================================
# 5. UTILIDADES (invocar, inspeccionar, streaming, multimodal)
# =============================================================================
def config_hilo(thread_id: str) -> dict:
    """Construye el ``config`` que identifica la conversación (Lección 3.2).

    Args:
        thread_id: Identificador del hilo de conversación.
    """
    return {"configurable": {"thread_id": thread_id}}


def imagen_a_mensaje(texto: str, ruta_imagen: Optional[str] = None) -> HumanMessage:
    """Crea un ``HumanMessage`` de texto o multimodal (texto + imagen en Base64).

    Aplica la Lección 4: el ``content`` es una lista de bloques; la imagen va
    codificada en Base64 y acompañada de su ``mime_type``.

    Args:
        texto: Pregunta o instrucción para el agente.
        ruta_imagen: Ruta opcional de una imagen .png/.jpg/.jpeg.

    Returns:
        Mensaje humano listo para enviar al agente.

    Raises:
        ValueError: Si la extensión de la imagen no es PNG ni JPEG.
    """
    bloques: List[dict] = [{"type": "text", "text": texto}]

    if ruta_imagen:
        tipos = {".png": "image/png", ".jpg": "image/jpeg", ".jpeg": "image/jpeg"}
        ruta = Path(ruta_imagen)
        mime = tipos.get(ruta.suffix.lower())
        if mime is None:
            raise ValueError(f"Formato de imagen no soportado en este ejemplo: {ruta.suffix}")
        imagen_b64 = base64.b64encode(ruta.read_bytes()).decode("utf-8")
        bloques.append({"type": "image", "base64": imagen_b64, "mime_type": mime})

    return HumanMessage(content=bloques)


def preguntar(agent, mensaje: HumanMessage, thread_id: str) -> dict:
    """Invoca al agente dentro de un hilo y devuelve la respuesta completa.

    Args:
        agent: Agente creado con ``create_agent``.
        mensaje: Mensaje humano (de texto o multimodal).
        thread_id: Hilo de conversación que da memoria al agente.

    Returns:
        Diccionario con ``messages`` (y ``structured_response`` si aplica).
    """
    return agent.invoke({"messages": [mensaje]}, config_hilo(thread_id))


def ver_mensajes(response: dict) -> None:
    """Imprime cada mensaje de la conversación, incluidas las llamadas a tools.

    Muestra la secuencia Human → AI(tool_calls) → Tool → AI (Lección 2.4).

    Args:
        response: Resultado de ``agent.invoke``.
    """
    for mensaje in response["messages"]:
        contenido = str(mensaje.content)
        print(f"--- {type(mensaje).__name__} ---")
        print(contenido[:200] + ("..." if len(contenido) > 200 else ""))
        if getattr(mensaje, "tool_calls", None):
            print("tool_calls:", mensaje.tool_calls)


def stream_respuesta(agent, texto: str, thread_id: str) -> None:
    """Imprime la respuesta del agente token a token (Lección 1.7).

    Args:
        agent: Agente creado con ``create_agent``.
        texto: Pregunta del usuario.
        thread_id: Hilo de conversación.
    """
    for token, metadata in agent.stream(
        {"messages": [HumanMessage(content=texto)]},
        config_hilo(thread_id),
        stream_mode="messages",          # emite (token, metadata)
    ):
        # Solo los tokens que produce el modelo (nodo "model") y con contenido.
        if metadata.get("langgraph_node") == "model" and token.content:
            print(token.content, end="", flush=True)
    print()  # salto de línea final


# =============================================================================
# 6. DEMOSTRACIONES
# =============================================================================
def demo_modelo_directo() -> None:
    """Lección 1.1: invocar el modelo sin agente y ver ``AIMessage``."""
    print("\n===== 1) Modelo directo =====")
    respuesta = MODELO.invoke("¿Cuál es la capital de la Luna? Responde en español de España.")
    print(respuesta.content)
    pprint(respuesta.response_metadata)   # uso de tokens, modelo, etc.


def demo_tool_directa() -> None:
    """Lección 2.2: invocar una herramienta a mano, igual que hará el agente."""
    print("\n===== 2) Tool invocada directamente =====")
    print("Nombre de la tool:", web_search.name)
    resultados = web_search.invoke({"query": "recetas fáciles con pollo y arroz"})
    print("Claves devueltas por Tavily:", list(resultados.keys()))


def demo_memoria(chef) -> None:
    """Lecciones 2.4 y 3.2: tools + memoria + aislamiento entre hilos."""
    print("\n===== 3) Chat con herramientas y memoria =====")
    hilo = "cocina-1"

    r1 = preguntar(
        chef,
        HumanMessage(content="Me han sobrado pollo y arroz. ¿Qué puedo cocinar?"),
        hilo,
    )
    ver_mensajes(r1)                       # se ve tool_calls y ToolMessage
    print("\nRESPUESTA:", r1["messages"][-1].content)

    # Seguimiento en el MISMO hilo: entiende "la primera receta" gracias a la memoria.
    r2 = preguntar(
        chef,
        HumanMessage(content="Dame las instrucciones completas de la primera receta"),
        hilo,
    )
    print("\nSEGUIMIENTO:", r2["messages"][-1].content)

    # Hilo distinto = conversación distinta: no conoce lo anterior.
    r3 = preguntar(chef, HumanMessage(content="¿Qué te he preguntado antes?"), "cocina-2")
    print("\nOTRO HILO:", r3["messages"][-1].content)


def demo_streaming(chef) -> None:
    """Lección 1.7: respuesta en streaming."""
    print("\n===== 4) Streaming =====")
    stream_respuesta(chef, "Sugiéreme un postre muy sencillo con arroz sobrante", "cocina-3")


def demo_estructurada(chef_estructurado) -> None:
    """Lección 1.11: salida estructurada con ``response_format``."""
    print("\n===== 5) Salida estructurada =====")
    response = preguntar(
        chef_estructurado,
        HumanMessage(content="Tengo huevos, tomates y pan. Dame una receta."),
        "cocina-4",
    )
    receta: Receta = response["structured_response"]   # objeto tipado
    print(f"Receta: {receta.nombre} ({receta.tiempo_aproximado})")
    print("Usa:", ", ".join(receta.ingredientes_usados))
    for numero, paso in enumerate(receta.pasos, start=1):
        print(f"  {numero}. {paso}")


def demo_imagen(chef, ruta_imagen: str) -> None:
    """Lección 4 + reto de la Lección 5: receta a partir de una foto."""
    print("\n===== 6) Entrada multimodal (imagen) =====")
    mensaje = imagen_a_mensaje(
        "Estos son los ingredientes que tengo. Sugiéreme una receta.", ruta_imagen
    )
    response = preguntar(chef, mensaje, "cocina-5")
    print(response["messages"][-1].content)


def main() -> None:
    """Punto de entrada: ejecuta las demos en orden."""
    chef = crear_chef()
    chef_estructurado = crear_chef(estructurado=True)

    demo_modelo_directo()
    demo_tool_directa()
    demo_memoria(chef)
    demo_streaming(chef)
    demo_estructurada(chef_estructurado)

    # La demo con imagen es opcional: python script.py ruta/a/imagen.png
    # Sin argumento se usa la foto por defecto de la carpeta img/ (si existe).
    ruta = Path(sys.argv[1]) if len(sys.argv) > 1 else RUTA_IMAGEN
    if ruta.exists():
        demo_imagen(chef, str(ruta))
    else:
        print(f"\n(Demo de imagen omitida: no existe {ruta})")


if __name__ == "__main__":
    main()

# =====================================================================
# 1. IMPORTACIONES Y CONFIGURACIÓN INICIAL -
# =====================================================================

# dotenv se usa para cargar variables de entorno (como las API Keys) desde el archivo .env
# Esto evita tener que escribir las contraseñas directamente en el código.
from dotenv import load_dotenv

load_dotenv()

import os
import base64
from typing import Dict, Any
from pprint import pprint

# Tavily es el buscador web optimizado para IA (nos dará los datos de internet)
from tavily import TavilyClient

# Componentes de LangChain
from langchain.tools import tool
from langchain.agents import create_agent
from langchain.messages import HumanMessage

# =====================================================================
# 2. DEFINICIÓN DE HERRAMIENTAS (TOOLS)
# =====================================================================

# Inicializamos el cliente de Tavily (lee la API Key TAVILY_API_KEY del .env)
tavily_client = TavilyClient()


# El decorador @tool convierte esta función normal de Python en una "Herramienta"
# que el agente de IA puede entender, decidir usar y ejecutar por sí mismo.
@tool
def web_search(query: str) -> Dict[str, Any]:
    """Search the web for information"""
    # NOTA: El texto de arriba (el docstring) es CRUCIAL. La IA lee esta descripción
    # para saber que esta herramienta sirve para buscar en internet.

    return tavily_client.search(query)


# =====================================================================
# 3. CONFIGURACIÓN DEL AGENTE
# =====================================================================

# El System Prompt define la "personalidad" y las instrucciones base del agente.
system_prompt = """Eres un chef personal. El usuario te dará una lista de los ingredientes que le sobran en su casa.
Usando la herramienta de búsqueda web, busca en internet recetas que se puedan preparar con los ingredientes que tiene.
Devuelve sugerencias de recetas y, si te lo solicita, las instrucciones de la receta."""

# Creamos el agente uniendo el modelo (el cerebro), las herramientas (sus manos) y el prompt (sus instrucciones).
agent = create_agent(
    model="gpt-5-nano",  # El modelo de lenguaje que hará el razonamiento
    tools=[web_search],  # Lista de herramientas disponibles
    system_prompt=system_prompt
)

# =====================================================================
# 4. PROCESAMIENTO DE LA IMAGEN LOCAL
# =====================================================================

# Definimos la ruta de la imagen. Al estar el script en la misma carpeta que 'img',
# usamos una ruta relativa para que funcione sin importar la ruta absoluta del sistema.
image_path = "img/IMG_20261022_121441.jpg"

print(f"📸 Leyendo la imagen desde: {image_path} ...")

# Verificamos que el archivo realmente exista para evitar que el programa falle.
if not os.path.exists(image_path):
    print(f"❌ Error: No se encuentra la imagen en la ruta '{image_path}'.")
else:
    # Abrimos la imagen en modo lectura binaria ("rb" = read binary)
    with open(image_path, "rb") as image_file:
        img_bytes = image_file.read()

        # La IA no entiende archivos binarios directamente, así que los codificamos en Base64.
        # Base64 convierte la imagen en una cadena de texto larga que la API puede transmitir.
        img_b64 = base64.b64encode(img_bytes).decode("utf-8")

    # =====================================================================
    # 5. CREACIÓN DEL MENSAJE MULTIMODAL
    # =====================================================================

    # Creamos un mensaje que contiene DOS partes:
    # 1. Un texto indicando lo que queremos que haga.
    # 2. La imagen codificada (usando el formato estándar 'image_url' que espera OpenAI).
    multimodal_question = HumanMessage(content=[
        {"type": "text",
         "text": "Haz una receta con los ingredientes que ves en esta imagen. Busca en internet si es necesario."},
        {
            "type": "image_url",
            # El formato "data:image/jpeg;base64," le dice a la IA que el texto que sigue es una imagen.
            "image_url": {"url": f"data:image/jpeg;base64,{img_b64}"}
        }
    ])

    print("🤖 Enviando la imagen a la IA (esto puede tardar unos segundos)...\n")

    # =====================================================================
    # 6. EJECUCIÓN DEL AGENTE Y RESPUESTA
    # =====================================================================

    # El thread_id es el identificador de la memoria (checkpointer).
    # Al darle un ID único, el agente guarda esta conversación en su "memoria a corto plazo"
    # (InMemorySaver) y no la mezcla con otras ejecuciones.
    config_imagen = {"configurable": {"thread_id": "receta_imagen_1"}}

    try:
        # Invocamos al agente pasándole el mensaje multimodal.
        response_img = agent.invoke(
            {"messages": [multimodal_question]},
            config_imagen
        )

        print("=== RESPUESTA DEL CHEF ===")
        # La respuesta viene en una lista de mensajes. El último mensaje [-1]
        # es la respuesta final que el agente ha generado para el usuario.
        print(response_img['messages'][-1].content)

        # (Opcional) Si quieres ver TODO el proceso interno (herramientas usadas, etc.):
        # pprint(response_img)

    except Exception as e:
        print(f"❌ Ocurrió un error al contactar con la IA: {e}")
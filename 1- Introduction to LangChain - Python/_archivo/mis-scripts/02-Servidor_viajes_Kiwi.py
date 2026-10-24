# =====================================================================
# 1. IMPORTACIONES Y CONFIGURACIÓN INICIAL
# =====================================================================

# dotenv carga las variables de entorno (API Keys) desde el archivo .env
# para no tener contraseñas escritas directamente en el código.
from dotenv import load_dotenv

load_dotenv()

# asyncio es la librería nativa de Python para programación asíncrona.
# Nos permite ejecutar tareas "en paralelo" (como esperar respuestas de internet)
# sin bloquear el programa principal.
import asyncio

# MultiServerMCPClient es el cliente que nos permite hablar con servidores MCP.
# MCP (Model Context Protocol) es un estándar para que los LLMs usen herramientas
# externas (como APIs de vuelos, bases de datos, etc.) de forma estandarizada.
from langchain_mcp_adapters.client import MultiServerMCPClient

# create_agent es la función de LangChain que construye el agente.
# Un agente = Modelo (cerebro) + Herramientas (manos) + Prompt (instrucciones).
from langchain.agents import create_agent

# InMemorySaver es el "checkpointer" (guardador de memoria).
# Guarda el estado de la conversación en la memoria RAM para que el agente
# recuerde lo que se dijo en mensajes anteriores.
from langgraph.checkpoint.memory import InMemorySaver

# HumanMessage es el formato estándar de LangChain para representar
# un mensaje enviado por el usuario (humano) al agente.
from langchain.messages import HumanMessage

# pprint (pretty print) sirve para imprimir diccionarios complejos
# de forma ordenada y fácil de leer en la consola.
from pprint import pprint


# =====================================================================
# 2. FUNCIÓN PRINCIPAL ASÍNCRONA (El corazón del script)
# =====================================================================
# En un archivo .py estándar, no podemos usar 'await' en el nivel principal.
# Por eso, metemos toda la lógica dentro de una función 'async def'.
async def main():
    print("⏳ Conectando al servidor MCP de Kiwi...")

    # --- A. CONFIGURACIÓN DEL CLIENTE MCP ---
    # Aquí le decimos a LangChain dónde está el servidor de herramientas.
    client = MultiServerMCPClient(
        {
            "travel_server": {  # Nombre identificativo que le damos al servidor
                # Transporte: cómo nos comunicamos. 'streamable_http' es para APIs web.
                "transport": "streamable_http",
                # La URL del servidor MCP público de Kiwi (para buscar vuelos)
                "url": "https://mcp.kiwi.com"
            }
        }
    )

    # --- B. OBTENER LAS HERRAMIENTAS ---
    # El cliente hace una petición HTTP al servidor de Kiwi y le pregunta:
    # "¿Qué herramientas tienes disponibles?".
    # El servidor responde con una lista de funciones (ej. buscar vuelos).
    # Usamos 'await' porque es una llamada por internet que tarda un tiempo.
    tools = await client.get_tools()
    print(f"🛠️ Herramientas cargadas: {[t.name for t in tools]}")

    # --- C. CREACIÓN DEL AGENTE ---
    # Aquí unimos todas las piezas: el modelo de lenguaje, las herramientas
    # que acabamos de descargar, la memoria y las instrucciones.
    agent = create_agent(
        "gpt-4o-mini",  # Modelo de OpenAI. (gpt-5-nano no existe, este es más seguro)
        tools=tools,  # Le pasamos la lista de herramientas de Kiwi
        checkpointer=InMemorySaver(),  # Memoria a corto plazo
        system_prompt="You are a travel agent. No follow up questions."
        # ^^ Instrucción para que actúe como agente de viajes y no haga preguntas extra.
    )

    # --- D. CONFIGURACIÓN DEL HILO DE CONVERSACIÓN ---
    # 'thread_id' es como el número de chat de WhatsApp.
    # Si mañana vuelves a ejecutar esto con el mismo ID, el agente recordará
    # esta conversación. Si usas otro ID, empezará de cero.
    config = {"configurable": {"thread_id": "1"}}

    print("🤖 El agente está pensando y buscando vuelos...")

    # --- E. EJECUCIÓN (INVOCACIÓN ASÍNCRONA) ---
    # 'ainvoke' es la versión asíncrona de 'invoke'.
    # Le pasamos el mensaje del usuario envuelto en un HumanMessage.
    # El agente leerá el mensaje, decidirá usar la herramienta de Kiwi,
    # esperará los resultados de la web y generará una respuesta final.
    response = await agent.ainvoke(
        {"messages": [HumanMessage(content="Get me a direct flight from San Francisco to Tokyo on March 31st 2027")]},
        config
    )

    # --- F. MOSTRAR RESULTADOS ---
    print("\n--- 1. RESULTADO COMPLETO (Para depurar) ---")
    # Imprimimos todo el diccionario de respuesta: incluye el historial de mensajes,
    # las herramientas usadas, los metadatos de tokens, etc.
    pprint(response)

    print("\n--- 2. RESPUESTA FINAL DEL AGENTE (Limpia) ---")
    # La lista 'messages' contiene toda la conversación. El último elemento [-1]
    # es la respuesta final del agente. '.content' extrae solo el texto.
    print(response["messages"][-1].content)


# =====================================================================
# 3. ARRANQUE DEL BUCLE ASÍNCRONO
# =====================================================================
# 'if __name__ == "__main__":' es una convención de Python.
# Asegura que este código solo se ejecute si lanzas el script directamente,
# no si se importa desde otro archivo.
if __name__ == "__main__":
    # asyncio.run() es el "botón de encendido". Arranca el motor asíncrono de Python
    # y ejecuta nuestra función 'main' hasta que termine.
    asyncio.run(main())

 #async / await: Cuando trabajas con agentes, siempre estás esperando a servidores externos (OpenAI, APIs de vuelos, Tavily). Si usas código síncrono normal, el programa se congela. Con asincronía, el programa puede seguir haciendo otras cosas mientras espera. En scripts .py, todo await debe estar dentro de una función async def.

#MCP (Model Context Protocol): En lugar de escribir tú mismo el código para buscar vuelos en Kiwi, te conectas a un servidor MCP (https://mcp.kiwi.com) que ya tiene esa herramienta preparada. LangChain la descarga y se la pasa al agente como un "juguete nuevo".

#thread_id: Es la identidad de la conversación. Es lo que une el concepto de "memoria" con la realidad. Sin thread_id, el checkpointer no sabría dónde guardar los recuerdos.
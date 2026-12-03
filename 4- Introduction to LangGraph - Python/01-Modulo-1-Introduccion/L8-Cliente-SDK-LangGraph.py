"""
LECCIÓN 8 · Despliegue: cliente del SDK de LangGraph
====================================================

Qué enseña este script
----------------------
Un grafo desplegado (en local con ``langgraph dev`` o en la nube) se usa a través de
una API. El SDK ``langgraph_sdk`` la envuelve con cuatro conceptos:

* **Asistentes** (``client.assistants``): un grafo con su configuración. Se eligen
  por el identificador de ``langgraph.json`` (aquí, ``"agent"``).
* **Hilos** (``client.threads``): conversaciones cuyo estado guarda el SERVIDOR.
  Por eso no hace falta ``MemorySaver`` en los grafos que se sirven.
* **Ejecuciones** (``client.runs``): una invocación del grafo en un hilo.
  ``runs.stream`` devuelve los eventos según se producen.
* Todo es **asíncrono** (``await`` / ``async for``) → ``asyncio.run``.

Antes de ejecutarlo
-------------------
En OTRA terminal, desde esta carpeta (donde está ``langgraph.json``), lanza::

    langgraph dev

Para un despliegue en la nube, pasa su URL y define ``LANGSMITH_API_KEY`` en el ``.env``.

Uso:  python L8-Cliente-SDK-LangGraph.py [URL]     (por defecto http://127.0.0.1:2024)
"""

import asyncio
import sys

from dotenv import load_dotenv
from langgraph_sdk import get_client

load_dotenv()  # LANGSMITH_API_KEY, solo necesaria para despliegues en la nube

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")


async def main(url: str) -> None:
    # 1) Cliente de la API. Si hay LANGSMITH_API_KEY en el entorno, la usa.
    client = get_client(url=url)

    # 2) ¿Qué grafos sirve el servidor? (si está apagado, avisamos y salimos)
    try:
        asistentes = await client.assistants.search()
    except Exception as error:  # servidor apagado, URL errónea, clave inválida…
        print(f"No hay servidor en {url} ({type(error).__name__}). "
              "Lanza antes «langgraph dev» en esta carpeta o pasa la URL de tu despliegue.")
        return
    print("Grafos servidos:", [a["graph_id"] for a in asistentes])

    # 3) Crear un hilo: el servidor guardará en él el estado de la conversación.
    hilo = await client.threads.create()

    # 4) Ejecutar el grafo "agent" en ese hilo y recibir el estado tras cada paso.
    #    La entrada va en JSON: los mensajes se escriben como diccionarios.
    entrada = {"messages": [{"role": "user", "content": "Multiplica 3 por 2."}]}
    async for trozo in client.runs.stream(
        hilo["thread_id"], "agent", input=entrada, stream_mode="values"
    ):
        if trozo.event == "error":  # p. ej. falta la clave del modelo en el servidor
            print("El servidor devolvió un error:", trozo.data)
            break
        if trozo.event == "values" and trozo.data.get("messages"):
            ultimo = trozo.data["messages"][-1]
            print(f"[{ultimo['type']}] {ultimo.get('content') or ultimo.get('tool_calls')}")


if __name__ == "__main__":
    url = next((a for a in sys.argv[1:] if a.startswith("http")), "http://127.0.0.1:2024")
    asyncio.run(main(url))

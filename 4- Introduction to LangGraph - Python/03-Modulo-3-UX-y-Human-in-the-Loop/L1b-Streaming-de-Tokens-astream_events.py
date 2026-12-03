"""
LECCIÓN 1 (b) · Streaming de tokens con ``astream_events``
==========================================================

Qué enseña este script
----------------------
* ``graph.astream_events(entrada, config, version="v2")`` emite TODOS los eventos
  internos del grafo: inicio y fin de cada nodo, del modelo, de las herramientas…
  y cada **token** que genera el modelo.
* Cada evento es un diccionario con:
  - ``event``: el tipo (p. ej. ``on_chat_model_stream`` = un token nuevo);
  - ``metadata["langgraph_node"]``: el nodo del que viene;
  - ``data``: el contenido (para los tokens, ``data["chunk"].content``).
* Filtrando por tipo y por nodo, mostramos solo los tokens del nodo ``assistant``.
* Es asíncrono: se recorre con ``async for`` dentro de ``asyncio.run``.

Al final se imprime un recuento de eventos por (nodo, tipo) para ver cuántos hay.

Requisitos: ``.env`` con ``DEEPSEEK_API_KEY``.
Uso:  python L1b-Streaming-de-Tokens-astream_events.py
"""

import asyncio
import sys
from collections import Counter

from langchain_core.messages import HumanMessage
from langgraph.checkpoint.memory import MemorySaver

from agente_aritmetico import construir_agente  # también hace load_dotenv()

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")


async def main() -> None:
    grafo = construir_agente(checkpointer=MemorySaver())
    config = {"configurable": {"thread_id": "tokens-1"}}
    entrada = {"messages": [HumanMessage(content="Multiplica 2 por 3 y cuéntame el resultado.")]}

    tipos: Counter = Counter()
    async for evento in grafo.astream_events(entrada, config, version="v2"):
        nodo = evento["metadata"].get("langgraph_node", "")
        tipos[(nodo, evento["event"])] += 1

        # Solo los tokens del modelo del nodo "assistant".
        if evento["event"] == "on_chat_model_stream" and nodo == "assistant":
            contenido = evento["data"]["chunk"].content
            # Las llamadas a herramienta llegan como tool_call_chunks, sin texto.
            if contenido:
                print(contenido, end="|", flush=True)  # "|" separa los tokens

    print("\n\nEventos por (nodo, tipo):")
    for (nodo, tipo), cuantos in sorted(tipos.items()):
        print(f"   {nodo or '(grafo)':<12} {tipo:<24} {cuantos}")


if __name__ == "__main__":
    asyncio.run(main())

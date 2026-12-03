"""
SDK de LangGraph · Lo visto en el Módulo 3, contra un servidor ``langgraph dev``
==============================================================================

Qué enseña este script
----------------------
Cada lección del módulo tiene su parte «con la API». Aquí se repiten todas con el
SDK (``langgraph_sdk``), sobre los grafos que sirve ``langgraph.json``:
``agent`` (agente aritmético) y ``dynamic_breakpoints`` (grafo de L4a).

* L1 · ``stream_mode="messages"``: tipos de evento de los tokens.
* L2 · ``interrupt_before`` se pasa EN CADA EJECUCIÓN (``runs.stream``), no al compilar.
* L3 · ``threads.update_state``: editar el último mensaje conservando su ``id``.
* L4 · Breakpoint dinámico y desbloqueo con ``update_state``.
* L5 · ``threads.get_history``, *replay* y *fork* pasando ``checkpoint_id``.

En la API los mensajes son DICCIONARIOS (``{"type": "human", "content": ...}``),
no objetos de LangChain. Todo es asíncrono → ``asyncio.run``.

Antes de ejecutarlo
-------------------
En OTRA terminal, desde esta carpeta (donde está ``langgraph.json``)::

    langgraph dev

Uso:  python L6-SDK-Human-in-the-Loop-contra-Servidor.py [URL]   (por defecto http://127.0.0.1:2024)
"""

import asyncio
import sys
from collections import Counter

from dotenv import load_dotenv
from langgraph_sdk import get_client

load_dotenv()  # LANGSMITH_API_KEY, solo para despliegues en la nube

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

ENTRADA = {"messages": [{"type": "human", "content": "Multiplica 2 por 3"}]}


def resumir(mensaje: dict) -> str:
    """Resume en una línea un mensaje en formato diccionario."""
    llamadas = [f"{c['name']}({c['args']})" for c in mensaje.get("tool_calls", [])]
    return f"{mensaje.get('type')}: {mensaje.get('content')!r} {llamadas or ''}".strip()


async def volcar(flujo) -> bool:
    """Imprime el último mensaje de cada evento ``values``. Devuelve False si hubo error."""
    async for trozo in flujo:
        if trozo.event == "error":
            print("   El servidor devolvió un error:", trozo.data)
            return False
        mensajes = trozo.data.get("messages", []) if isinstance(trozo.data, dict) else []
        if mensajes:
            print("  ", resumir(mensajes[-1]))
    return True


async def leccion_1(client) -> None:
    print("\n-- Lección 1 · stream_mode='messages': tipos de evento --")
    hilo = await client.threads.create()
    tipos: Counter = Counter()
    async for trozo in client.runs.stream(hilo["thread_id"], "agent", input=ENTRADA, stream_mode="messages"):
        tipos[trozo.event] += 1
    print("  ", dict(tipos))  # metadata, messages/partial, messages/complete…


async def leccion_2(client) -> None:
    print("\n-- Lección 2 · interrupt_before pasado en la ejecución --")
    id_hilo = (await client.threads.create())["thread_id"]
    if await volcar(client.runs.stream(id_hilo, "agent", input=ENTRADA, stream_mode="values",
                                       interrupt_before=["tools"])):
        print("   siguiente:", (await client.threads.get_state(id_hilo))["next"])
        print("   -- reanudando con input=None --")
        await volcar(client.runs.stream(id_hilo, "agent", input=None, stream_mode="values",
                                        interrupt_before=["tools"]))


async def leccion_3(client) -> None:
    print("\n-- Lección 3 · editar el último mensaje conservando su id --")
    id_hilo = (await client.threads.create())["thread_id"]
    if await volcar(client.runs.stream(id_hilo, "agent", input=ENTRADA, stream_mode="values",
                                       interrupt_before=["assistant"])):
        ultimo = (await client.threads.get_state(id_hilo))["values"]["messages"][-1]
        ultimo["content"] = "No, en realidad multiplica 3 por 3"  # mismo id ⇒ se sobrescribe
        await client.threads.update_state(id_hilo, {"messages": ultimo})
        await volcar(client.runs.stream(id_hilo, "agent", input=None, stream_mode="values",
                                        interrupt_before=["assistant"]))


async def leccion_4(client) -> None:
    print("\n-- Lección 4 · breakpoint dinámico --")
    id_hilo = (await client.threads.create())["thread_id"]
    async for trozo in client.runs.stream(id_hilo, "dynamic_breakpoints",
                                          input={"input": "hello world"}, stream_mode="values"):
        print("  ", trozo.event, trozo.data)
    print("   siguiente:", (await client.threads.get_state(id_hilo))["next"])
    await client.threads.update_state(id_hilo, {"input": "hi!"})
    async for trozo in client.runs.stream(id_hilo, "dynamic_breakpoints", input=None, stream_mode="values"):
        print("  ", trozo.event, trozo.data)
    print("   siguiente:", (await client.threads.get_state(id_hilo))["next"], "(vacío = terminó)")


async def leccion_5(client) -> None:
    print("\n-- Lección 5 · historial, replay y fork con checkpoint_id --")
    id_hilo = (await client.threads.create())["thread_id"]
    if not await volcar(client.runs.stream(id_hilo, "agent", input=ENTRADA, stream_mode="values")):
        return
    estados = await client.threads.get_history(id_hilo)
    print(f"   checkpoints: {len(estados)}")
    a_reproducir = estados[-2]  # el checkpoint con la entrada humana

    print("   -- replay --")
    await volcar(client.runs.stream(id_hilo, "agent", input=None, stream_mode="values",
                                    checkpoint_id=a_reproducir["checkpoint_id"]))

    print("   -- fork (se reejecuta con otra pregunta) --")
    mensaje = a_reproducir["values"]["messages"][0]
    bifurcado = await client.threads.update_state(
        id_hilo,
        {"messages": {"type": "human", "content": "Multiplica 3 por 3", "id": mensaje["id"]}},
        checkpoint_id=a_reproducir["checkpoint_id"],
    )
    await volcar(client.runs.stream(id_hilo, "agent", input=None, stream_mode="values",
                                    checkpoint_id=bifurcado["checkpoint_id"]))


async def main(url: str) -> None:
    client = get_client(url=url)
    try:
        ids = [a["graph_id"] for a in await client.assistants.search()]
    except Exception as error:  # servidor apagado, URL errónea…
        print(f"No hay servidor en {url} ({type(error).__name__}). Lanza antes «langgraph dev» en esta carpeta.")
        return
    print("Grafos servidos:", ids)

    if "agent" in ids:
        await leccion_1(client)
        await leccion_2(client)
        await leccion_3(client)
    if "dynamic_breakpoints" in ids:
        await leccion_4(client)
    if "agent" in ids:
        await leccion_5(client)


if __name__ == "__main__":
    url = next((a for a in sys.argv[1:] if a.startswith("http")), "http://127.0.0.1:2024")
    asyncio.run(main(url))

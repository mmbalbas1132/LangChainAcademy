"""
LECCIÓN 5 (b) · Agente que usa herramientas de un servidor MCP
==============================================================

Qué enseña este script
----------------------
* ``MultiServerMCPClient``: se conecta a uno o varios servidores MCP y convierte
  sus herramientas en herramientas de LangChain (``await client.get_tools()``).
* Las herramientas MCP son ASÍNCRONAS: hay que usar ``ainvoke`` (no ``invoke``)
  dentro de una función ``async`` lanzada con ``asyncio.run``.

Servidor usado
--------------
* Por defecto, el oficial del curso ``mcp-server-time`` (vía ``uvx``).
* Si no hay ``uvx`` o se pasa ``--local``, el servidor propio
  ``L5a-Servidor-MCP-Hora-Local.py`` de esta misma carpeta.

Requisitos: ``.env`` con ``DEEPSEEK_API_KEY``; opcionalmente ``uvx``.
Uso:  python L5b-Agente-con-Herramientas-MCP.py [--local]
"""

import asyncio
import shutil
import sys
import tempfile
from pathlib import Path

from dotenv import load_dotenv
from langchain.agents import create_agent
from langchain_mcp_adapters.client import MultiServerMCPClient

load_dotenv()

# En Windows la consola puede no ser UTF-8; así los acentos/emojis de la respuesta no dan error al imprimir.
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

# Los servidores MCP por stdio lanzan subprocesos; en Windows hace falta el
# ProactorEventLoop.
if sys.platform == "win32":
    asyncio.set_event_loop_policy(asyncio.WindowsProactorEventLoopPolicy())

SERVIDOR_LOCAL = Path(__file__).resolve().parent / "L5a-Servidor-MCP-Hora-Local.py"


def configurar_conexiones(local: bool) -> dict:
    """Devuelve la configuración de servidores para ``MultiServerMCPClient``.

    Args:
        local: ``True`` fuerza el servidor MCP propio (L5a).
    """
    uvx = None if local else shutil.which("uvx")
    if uvx is None:
        print("(Usando el servidor MCP propio L5a: solo get_current_time.)")
        return {
            "time": {
                "transport": "stdio",
                "command": sys.executable,       # el mismo Python que ejecuta esto
                "args": [str(SERVIDOR_LOCAL)],
            }
        }
    # Servidor oficial de hora del curso, descargado y ejecutado por uvx.
    return {
        "time": {
            "transport": "stdio",
            "command": uvx,  # ruta absoluta: evita problemas de búsqueda en Windows
            "args": [
                "--cache-dir", str(Path(tempfile.gettempdir()) / "mcp-uv-cache"),
                # mcp-server-time falla con mcp 2.x (renombró McpError):
                # https://github.com/modelcontextprotocol/servers/issues/4570
                "--with", "mcp<2",
                "mcp-server-time",
            ],
        }
    }


async def main(local: bool) -> None:
    # 1) Conectar con el servidor y pedirle sus herramientas.
    client = MultiServerMCPClient(configurar_conexiones(local))
    mcp_tools = await client.get_tools()
    print(f"Cargadas {len(mcp_tools)} herramientas MCP: {[t.name for t in mcp_tools]}")

    # 2) Crear el agente con esas herramientas, como con cualquier otra.
    agent = create_agent(
        model="deepseek-chat",
        tools=mcp_tools,
        system_prompt="Eres un asistente útil. Responde en español de España.",
    )

    # 3) ainvoke: la herramienta se ejecuta en el servidor MCP (E/S asíncrona).
    result = await agent.ainvoke(
        {"messages": [{"role": "user", "content": "¿Qué hora es ahora mismo en San Francisco?"}]}
    )
    for msg in result["messages"]:
        msg.pretty_print()


if __name__ == "__main__":
    asyncio.run(main(local="--local" in sys.argv))

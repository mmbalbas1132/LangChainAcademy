"""
LECCIÓN 5 (a) · Un servidor MCP propio (hora local)
===================================================

Qué enseña este script
----------------------
* MCP (Model Context Protocol) permite que las herramientas vivan en un
  PROCESO APARTE (un «servidor») y que cualquier agente las use.
* ``FastMCP`` crea un servidor en pocas líneas; ``@servidor.tool()`` publica una
  función como herramienta.
* ``transport="stdio"``: el cliente lanza este script como subproceso y hablan
  por la entrada/salida estándar.

Este script NO se ejecuta a mano: lo arranca ``L5b-Agente-con-Herramientas-MCP.py``
cuando no hay ``uvx`` o se le pasa ``--local``. Sustituye al servidor oficial del
curso (``mcp-server-time``). No necesita modelo ni ``load_dotenv``.

Importante: con stdio, stdout queda reservado al protocolo MCP; no uses print().
"""

from datetime import datetime
from zoneinfo import ZoneInfo

from mcp.server.fastmcp import FastMCP

servidor = FastMCP("hora-local")


@servidor.tool()
def get_current_time(timezone: str = "Europe/Madrid") -> str:
    """Devuelve la fecha y la hora actuales en la zona horaria IANA indicada.

    Args:
        timezone: Zona horaria IANA, por ejemplo ``America/Los_Angeles``.
    """
    try:
        ahora = datetime.now(ZoneInfo(timezone))
    except Exception as e:
        return f"Error: zona horaria no válida «{timezone}» ({e})"
    return f"{ahora:%Y-%m-%d %H:%M:%S} ({timezone})"


if __name__ == "__main__":
    servidor.run(transport="stdio")

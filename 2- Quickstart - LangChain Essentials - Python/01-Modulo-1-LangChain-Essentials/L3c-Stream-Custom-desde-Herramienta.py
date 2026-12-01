"""
LECCIÓN 3 (c) · Streaming de datos propios (stream_mode="custom")
=================================================================

Qué enseña este script
----------------------
* ``get_stream_writer()``: dentro de una herramienta, obtiene una función para
  emitir datos PROPIOS (p. ej. mensajes de progreso) mientras se ejecuta.
* ``stream_mode="custom"`` recibe esos datos.
* Se pueden combinar modos: ``stream_mode=["values", "custom"]``. Entonces
  cada elemento es una tupla ``(modo, contenido)``.

Requisitos: ``.env`` con ``DEEPSEEK_API_KEY`` y ``resources/Chinook.db``.
Uso:  python L3c-Stream-Custom-desde-Herramienta.py
"""

import sys
from dataclasses import dataclass
from pathlib import Path

RAIZ_CURSO = Path(__file__).resolve().parent.parent
RUTA_CHINOOK = RAIZ_CURSO / "resources" / "Chinook.db"
sys.path.insert(0, str(RAIZ_CURSO))  # para importar sql_db.py

from dotenv import load_dotenv  # noqa: E402
from langchain.agents import create_agent  # noqa: E402
from langchain.tools import tool  # noqa: E402
from langgraph.config import get_stream_writer  # noqa: E402
from langgraph.runtime import get_runtime  # noqa: E402

from sql_db import SQLDatabase  # noqa: E402

load_dotenv()


# En Windows, la consola de Python no soporta UTF-8 por defecto. Esto evita errores
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

# @dataclass es opcional, pero ayuda a que el IDE sepa qué atributos tiene el contexto de ejecución.
@dataclass
class RuntimeContext:
    """Contexto de ejecución: la base de datos que usa la herramienta."""

    db: SQLDatabase

# @tool es un decorador que registra la función como herramienta para el agente. El modelo ve su nombre, descripción y argumentos.
@tool
def contar_filas(tabla: str) -> str:
    """Cuenta las filas de una tabla de la base de datos.

    Args:
        tabla: Nombre exacto de la tabla.
    """
    escribir = get_stream_writer()           # emite al modo "custom"
    db = get_runtime(RuntimeContext).context.db

    escribir(f"Buscando datos de la tabla: {tabla}")
    # Validamos el nombre contra las tablas reales: evita inyección de SQL.
    if tabla not in db.get_usable_table_names():
        return f"Error: la tabla «{tabla}» no existe."
    resultado = db.run(f'SELECT COUNT(*) FROM "{tabla}"')   # p. ej. "[(347,)]"
    escribir(f"Datos obtenidos de la tabla: {tabla}")
    return f"Resultado de COUNT(*) en la tabla {tabla}: {resultado}"


def main() -> None:
    if not RUTA_CHINOOK.exists():
        print(f"Falta la base de datos {RUTA_CHINOOK} (ver 00-Bienvenida).")
        return
    db = SQLDatabase.from_uri(f"sqlite:///{RUTA_CHINOOK.as_posix()}")

    agent = create_agent(
        model="deepseek-chat",
        tools=[contar_filas],
        system_prompt="Eres un asistente útil. Responde en español de España.",
        context_schema=RuntimeContext,
    )

    for modo, contenido in agent.stream(
        {"messages": [{"role": "user", "content": "¿Cuántas filas tiene la tabla Album?"}]},
        context=RuntimeContext(db=db),
        stream_mode=["values", "custom"],
    ):
        if modo == "custom":
            print("[custom]", contenido)              # progreso de la herramienta
        else:
            contenido["messages"][-1].pretty_print()  # estado del agente


if __name__ == "__main__":
    main()

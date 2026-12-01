"""
LECCIÓN 8 · Prompt dinámico con middleware
==========================================

Qué enseña este script
----------------------
* Un **middleware** intercepta el agente en puntos concretos de su bucle.
* ``@dynamic_prompt``: genera el prompt de sistema JUSTO ANTES de cada llamada
  al modelo, a partir del contexto de ejecución (``request.runtime.context``).
* Mismo agente, distinto comportamiento según quién pregunta:
    - ``is_employee=False`` -> solo puede consultar tablas del catálogo musical.
    - ``is_employee=True``  -> acceso completo (incluidas facturas y clientes).

Requisitos: ``.env`` con ``DEEPSEEK_API_KEY`` y ``resources/Chinook.db``.
Uso:  python L8-Prompt-Dinamico.py
"""

import sys
from dataclasses import dataclass
from pathlib import Path

RAIZ_CURSO = Path(__file__).resolve().parent.parent
RUTA_CHINOOK = RAIZ_CURSO / "resources" / "Chinook.db"
sys.path.insert(0, str(RAIZ_CURSO))  # para importar sql_db.py

from dotenv import load_dotenv  # noqa: E402
from langchain.agents import create_agent  # noqa: E402
from langchain.agents.middleware import ModelRequest, dynamic_prompt  # noqa: E402
from langchain.tools import tool  # noqa: E402
from langgraph.runtime import get_runtime  # noqa: E402

from sql_db import SQLDatabase  # noqa: E402

load_dotenv()

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")


@dataclass
class RuntimeContext:
    """Contexto de ejecución.

    Attributes:
        db: Base de datos que usa la herramienta.
        is_employee: ``True`` si quien pregunta es empleado de la tienda.
    """

    db: SQLDatabase
    is_employee: bool = True


@tool
def execute_sql(query: str) -> str:
    """Ejecuta un comando SQLite y devuelve el resultado."""
    db = get_runtime(RuntimeContext).context.db
    try:
        return db.run(query)
    except Exception as e:
        return f"Error: {e}"


# Plantilla con un hueco {limites_tablas} que rellena el middleware.
PLANTILLA_PROMPT = """Eres un analista de SQLite cuidadoso. Responde siempre en español de España.

Reglas:
- Piensa paso a paso.
- Cuando necesites datos, llama a la herramienta `execute_sql` con UNA sola consulta SELECT.
- Solo lectura; nada de INSERT/UPDATE/DELETE/ALTER/DROP/CREATE/REPLACE/TRUNCATE.
- Limita la salida a 5 filas salvo que el usuario pida expresamente otra cosa.
{limites_tablas}
- Si la herramienta devuelve 'Error:', revisa el SQL e inténtalo de nuevo.
- Prefiere listas de columnas explícitas; evita SELECT *.
"""


@dynamic_prompt
def dynamic_system_prompt(request: ModelRequest) -> str:
    """Construye el prompt de sistema según el contexto de la invocación."""
    if not request.runtime.context.is_employee:
        limites_tablas = (
            "- Limita el acceso a estas tablas: Album, Artist, Genre, "
            "Playlist, PlaylistTrack, Track."
        )
    else:
        limites_tablas = ""
    return PLANTILLA_PROMPT.format(limites_tablas=limites_tablas)


def main() -> None:
    if not RUTA_CHINOOK.exists():
        print(f"Falta la base de datos {RUTA_CHINOOK} (ver 00-Bienvenida).")
        return
    db = SQLDatabase.from_uri(f"sqlite:///{RUTA_CHINOOK.as_posix()}")

    # Sin system_prompt: lo genera el middleware en cada llamada al modelo.
    agent = create_agent(
        model="deepseek-chat",
        tools=[execute_sql],
        middleware=[dynamic_system_prompt],
        context_schema=RuntimeContext,
    )

    pregunta = "¿Cuál es la compra más cara de Frank Harris?"
    for es_empleado in (False, True):
        print(f"\n===== is_employee={es_empleado}")
        for step in agent.stream(
            {"messages": [{"role": "user", "content": pregunta}]},
            context=RuntimeContext(db=db, is_employee=es_empleado),
            stream_mode="values",
        ):
            step["messages"][-1].pretty_print()


if __name__ == "__main__":
    main()

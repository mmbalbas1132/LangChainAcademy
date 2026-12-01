"""
LECCIÓN 9 (b) · Human-in-the-loop: el humano APRUEBA las llamadas
=================================================================

Qué enseña este script
----------------------
* Igual que ``L9a``, pero aprobando con ``{"type": "approve"}``.
* El agente puede necesitar VARIAS consultas SQL; cada una provoca una nueva
  interrupción. Por eso se usa un bucle ``while "__interrupt__" in result``.
* Al reanudar se vuelve a pasar el mismo ``config`` (thread_id) y el ``context``.

Requisitos: ``.env`` con ``DEEPSEEK_API_KEY`` y ``resources/Chinook.db``.
Uso:  python L9b-HITL-Aprobar-Llamadas.py
"""

import sys
from dataclasses import dataclass
from pathlib import Path

RAIZ_CURSO = Path(__file__).resolve().parent.parent
RUTA_CHINOOK = RAIZ_CURSO / "resources" / "Chinook.db"
sys.path.insert(0, str(RAIZ_CURSO))  # para importar sql_db.py

from dotenv import load_dotenv  # noqa: E402
from langchain.agents import create_agent  # noqa: E402
from langchain.agents.middleware import HumanInTheLoopMiddleware  # noqa: E402
from langchain.tools import tool  # noqa: E402
from langgraph.checkpoint.memory import InMemorySaver  # noqa: E402
from langgraph.runtime import get_runtime  # noqa: E402
from langgraph.types import Command  # noqa: E402

from sql_db import SQLDatabase  # noqa: E402

load_dotenv()

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")


@dataclass
class RuntimeContext:
    """Contexto de ejecución: la base de datos que usa la herramienta."""

    db: SQLDatabase


@tool
def execute_sql(query: str) -> str:
    """Ejecuta un comando SQLite y devuelve el resultado."""
    db = get_runtime(RuntimeContext).context.db
    try:
        return db.run(query)
    except Exception as e:
        return f"Error: {e}"


SYSTEM_PROMPT = """Eres un analista de SQLite cuidadoso. Responde siempre en español de España.

Reglas:
- Piensa paso a paso.
- Cuando necesites datos, llama a la herramienta `execute_sql` con UNA sola consulta SELECT.
- Solo lectura; nada de INSERT/UPDATE/DELETE/ALTER/DROP/CREATE/REPLACE/TRUNCATE.
- Limita la salida a 5 filas salvo que el usuario pida expresamente otra cosa.
- Si la herramienta devuelve 'Error:', revisa el SQL e inténtalo de nuevo.
- Prefiere listas de columnas explícitas; evita SELECT *.
"""


def imprimir_interrupcion(result: dict) -> None:
    """Muestra en rojo la acción que está esperando aprobación."""
    descripcion = result["__interrupt__"][-1].value["action_requests"][-1]["description"]
    print(f"\033[1;31m{80 * '-'}\033[0m")
    print(f"\033[1;31m Interrupción: {descripcion}\033[0m")


def main() -> None:
    if not RUTA_CHINOOK.exists():
        print(f"Falta la base de datos {RUTA_CHINOOK} (ver 00-Bienvenida).")
        return
    contexto = RuntimeContext(db=SQLDatabase.from_uri(f"sqlite:///{RUTA_CHINOOK.as_posix()}"))

    agent = create_agent(
        model="deepseek-chat",
        tools=[execute_sql],
        system_prompt=SYSTEM_PROMPT,
        context_schema=RuntimeContext,
        checkpointer=InMemorySaver(),
        middleware=[
            HumanInTheLoopMiddleware(
                interrupt_on={"execute_sql": {"allowed_decisions": ["approve", "reject"]}},
                description_prefix="La ejecución de la herramienta requiere aprobación",
            ),
        ],
    )

    config = {"configurable": {"thread_id": "1"}}
    result = agent.invoke(
        {"messages": [{"role": "user", "content": "¿Cuáles son los nombres de todos los empleados?"}]},
        config=config,
        context=contexto,
    )

    # Puede haber varias interrupciones seguidas (una por cada consulta SQL).
    while "__interrupt__" in result:
        imprimir_interrupcion(result)
        result = agent.invoke(
            Command(resume={"decisions": [{"type": "approve"}]}),
            config=config,      # mismo hilo: continúa la conversación pausada
            context=contexto,   # el contexto se vuelve a pasar al reanudar
        )

    for msg in result["messages"]:
        msg.pretty_print()


if __name__ == "__main__":
    main()

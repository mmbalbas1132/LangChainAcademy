"""
LECCIÓN 6 (a) · Agente SIN memoria: cada invocación empieza de cero
===================================================================

Qué enseña este script
----------------------
* Por defecto, un agente NO recuerda nada entre dos llamadas a ``invoke``/``stream``.
* Primera pregunta: «Soy Frank Harris. ¿Cuál fue el total de mi última factura?»
* Seguimiento:      «¿Cuáles fueron los títulos?»
  -> el agente no sabe de qué factura ni de quién hablamos.

Compáralo con ``L6b-Agente-SQL-con-Memoria.py``.

Requisitos: ``.env`` con ``DEEPSEEK_API_KEY`` y ``resources/Chinook.db``.
Uso:  python L6a-Agente-SQL-sin-Memoria.py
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
from langgraph.runtime import get_runtime  # noqa: E402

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


def preguntar(agent, pregunta: str, contexto: RuntimeContext) -> None:
    """Lanza una pregunta e imprime cada paso del agente."""
    print(f"\n===== Pregunta: {pregunta}")
    for step in agent.stream(
        {"messages": [{"role": "user", "content": pregunta}]},
        context=contexto,
        stream_mode="values",
    ):
        step["messages"][-1].pretty_print()


def main() -> None:
    if not RUTA_CHINOOK.exists():
        print(f"Falta la base de datos {RUTA_CHINOOK} (ver 00-Bienvenida).")
        return
    contexto = RuntimeContext(db=SQLDatabase.from_uri(f"sqlite:///{RUTA_CHINOOK.as_posix()}"))

    # Agente sin checkpointer: no guarda la conversación.
    agent = create_agent(
        model="deepseek-chat",
        tools=[execute_sql],
        system_prompt=SYSTEM_PROMPT,
        context_schema=RuntimeContext,
    )

    preguntar(agent, "Soy Frank Harris. ¿Cuál fue el total de mi última factura?", contexto)
    # El seguimiento llega «en blanco»: el agente no recuerda la pregunta anterior.
    preguntar(agent, "¿Cuáles fueron los títulos?", contexto)


if __name__ == "__main__":
    main()

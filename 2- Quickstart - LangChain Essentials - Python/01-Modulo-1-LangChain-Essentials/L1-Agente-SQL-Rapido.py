"""
LECCIÓN 1 · Fast Agent — agente SQL rápido
==========================================

Qué enseña este script
----------------------
* ``create_agent``: crea un agente (bucle ReAct: el modelo piensa, llama a una
  herramienta, lee el resultado y repite hasta poder responder).
* Una herramienta propia, ``execute_sql``, que ejecuta SQL sobre Chinook.db.
* Contexto de ejecución (``context_schema`` + ``get_runtime``): la base de datos
  NO es una variable global, se «inyecta» en cada invocación del agente.
* ``stream_mode="values"`` para ver cada paso del agente.

El agente NO conoce el esquema de la base de datos: lo descubre él solo
haciendo consultas y se autocorrige si una consulta falla.

Requisitos: ``.env`` con ``DEEPSEEK_API_KEY`` y ``resources/Chinook.db``.
Uso:  python L1-Agente-SQL-Rapido.py
"""

import sys
from dataclasses import dataclass
from pathlib import Path

# --- Rutas -------------------------------------------------------------------
# La raíz del curso contiene resources/Chinook.db y el módulo auxiliar sql_db.py.
# Se calcula desde la ubicación de ESTE archivo para que funcione lo ejecutes
# desde donde lo ejecutes.
RAIZ_CURSO = Path(__file__).resolve().parent.parent
RUTA_CHINOOK = RAIZ_CURSO / "resources" / "Chinook.db"
sys.path.insert(0, str(RAIZ_CURSO))  # para poder hacer «from sql_db import ...»

from dotenv import load_dotenv  # noqa: E402
from langchain.agents import create_agent  # noqa: E402
from langchain.tools import tool  # noqa: E402
from langgraph.runtime import get_runtime  # noqa: E402

from sql_db import SQLDatabase  # noqa: E402

# Carga las variables del .env (DEEPSEEK_API_KEY, LANGSMITH_*...). Busca el
# archivo .env subiendo por las carpetas padre.
load_dotenv()

# En Windows la consola puede no admitir algunos símbolos: forzamos UTF-8.
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")


# --- 1. Contexto de ejecución --------------------------------------------------
@dataclass
class RuntimeContext:
    """Datos que se pasan al agente en cada invocación (no forman parte del
    historial de mensajes y el modelo no los ve; solo las herramientas)."""

    db: SQLDatabase


# --- 2. Herramienta ------------------------------------------------------------
@tool
def execute_sql(query: str) -> str:
    """Ejecuta un comando SQLite y devuelve el resultado."""
    # get_runtime() da acceso al contexto de la invocación actual.
    db = get_runtime(RuntimeContext).context.db
    try:
        return db.run(query)
    except Exception as e:
        # Devolvemos el error al modelo (en vez de romper el programa) para que
        # lea el mensaje y corrija su SQL en el siguiente paso.
        return f"Error: {e}"


# --- 3. Prompt de sistema ------------------------------------------------------
SYSTEM_PROMPT = """Eres un analista de SQLite cuidadoso. Responde siempre en español de España.

Reglas:
- Piensa paso a paso.
- Cuando necesites datos, llama a la herramienta `execute_sql` con UNA sola consulta SELECT.
- Solo lectura; nada de INSERT/UPDATE/DELETE/ALTER/DROP/CREATE/REPLACE/TRUNCATE.
- Limita la salida a 5 filas salvo que el usuario pida expresamente otra cosa.
- Si la herramienta devuelve 'Error:', revisa el SQL e inténtalo de nuevo.
- Prefiere listas de columnas explícitas; evita SELECT *.
"""


def main() -> None:
    if not RUTA_CHINOOK.exists():
        print(f"Falta la base de datos {RUTA_CHINOOK} (ver 00-Bienvenida).")
        return

    # as_posix(): la URI de SQLAlchemy usa barras normales también en Windows.
    db = SQLDatabase.from_uri(f"sqlite:///{RUTA_CHINOOK.as_posix()}")

    # --- 4. Crear el agente ----------------------------------------------------
    agent = create_agent(
        model="deepseek-chat",          # LangChain deduce el proveedor (DeepSeek)
        tools=[execute_sql],            # herramientas que el modelo puede llamar
        system_prompt=SYSTEM_PROMPT,
        context_schema=RuntimeContext,  # tipo del contexto que recibirá
    )

    # --- 5. Preguntar ----------------------------------------------------------
    preguntas = [
        "¿Qué tabla tiene el mayor número de registros?",
        "¿Qué género tiene de media las pistas más largas?",
    ]
    for pregunta in preguntas:
        print(f"\n===== Pregunta: {pregunta}")
        # stream_mode="values": tras cada paso recibimos el estado completo;
        # imprimimos solo el último mensaje para ver la evolución.
        for step in agent.stream(
            {"messages": [{"role": "user", "content": pregunta}]},
            context=RuntimeContext(db=db),   # aquí se inyecta la base de datos
            stream_mode="values",
        ):
            step["messages"][-1].pretty_print()


if __name__ == "__main__":
    main()

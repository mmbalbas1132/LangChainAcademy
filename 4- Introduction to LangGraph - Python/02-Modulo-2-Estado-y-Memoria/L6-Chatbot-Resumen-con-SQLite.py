"""
LECCIÓN 6 · Chatbot con resumen y memoria externa (``SqliteSaver``)
==================================================================

Qué enseña este script
----------------------
* El MISMO chatbot de la Lección 5; solo cambia el *checkpointer*.
* ``SqliteSaver`` guarda los checkpoints en un archivo SQLite: el estado
  **sobrevive** entre ejecuciones del programa.
* Se simulan dos «sesiones»: se abre la base de datos, se conversa, se cierra, y
  se vuelve a abrir con un grafo NUEVO. El hilo sigue ahí.
* Ejecútalo varias veces: el número de «mensajes ya guardados» irá creciendo
  (y, al superar 6, se generará un resumen).

Archivo: ``state_db/tutor.db``, en la carpeta del curso. Para empezar de cero,
bórralo o cambia el ``thread_id``.

Notas
-----
* ``check_same_thread=False``: permite usar la conexión desde otros hilos; es
  seguro porque ``SqliteSaver`` usa un cerrojo interno.
* ``SqliteSaver`` está pensado para demos y proyectos pequeños. En producción se
  usa, p. ej., ``PostgresSaver``.

Requisitos: ``.env`` con ``DEEPSEEK_API_KEY`` y el paquete
``langgraph-checkpoint-sqlite``.
Uso:  python L6-Chatbot-Resumen-con-SQLite.py
"""

import sqlite3
import sys
from pathlib import Path

from langchain_core.messages import HumanMessage
from langgraph.checkpoint.sqlite import SqliteSaver

from chatbot_con_resumen import construir_chatbot  # también hace load_dotenv()

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

# Ruta fija respecto a ESTE archivo: no depende de la carpeta desde la que lo lances.
RAIZ_CURSO = Path(__file__).resolve().parent.parent
RUTA_BD = RAIZ_CURSO / "state_db" / "tutor.db"


def abrir_checkpointer(ruta: Path) -> tuple[sqlite3.Connection, SqliteSaver]:
    """Abre (o crea) la base de datos y devuelve la conexión y el SqliteSaver."""
    ruta.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(ruta), check_same_thread=False)
    return conn, SqliteSaver(conn)


def main() -> None:
    config = {"configurable": {"thread_id": "tutor-sqlite"}}

    # «Sesión» 1: abrimos la base de datos y conversamos.
    conn, memoria = abrir_checkpointer(RUTA_BD)
    chatbot = construir_chatbot(checkpointer=memoria)
    previos = len(chatbot.get_state(config).values.get("messages", []))
    print(f"Base de datos: {RUTA_BD}")
    print(f"Mensajes ya guardados en el hilo (de ejecuciones anteriores): {previos}")

    texto = "Hola, soy Manuel. ¿Qué recuerdas de mí?"
    print(f"\n> Tú: {texto}")
    chatbot.invoke({"messages": [HumanMessage(content=texto)]}, config)["messages"][-1].pretty_print()
    conn.close()

    # «Sesión» 2: conexión y grafo NUEVOS (como tras reiniciar). El estado sigue en disco.
    conn, memoria = abrir_checkpointer(RUTA_BD)
    chatbot = construir_chatbot(checkpointer=memoria)
    estado = chatbot.get_state(config).values
    print(f"\nTras «reiniciar»: el hilo conserva {len(estado['messages'])} mensajes; "
          f"resumen: {estado.get('summary', '') or '—'}")
    conn.close()


if __name__ == "__main__":
    main()

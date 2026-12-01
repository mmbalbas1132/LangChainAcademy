"""
LECCIÓN 2 (b) · Formatos alternativos de mensaje
================================================

Qué enseña este script
----------------------
Además de objetos (``HumanMessage``), LangChain acepta atajos más cómodos:

* Una **cadena** en ``"messages"``  -> se interpreta como un ``HumanMessage``.
* Un **diccionario** ``{"role": "user", "content": ...}`` -> también.

Los tres formatos son equivalentes; usa el que te resulte más legible.

Requisitos: ``.env`` con ``DEEPSEEK_API_KEY``.
Uso:  python L2b-Formatos-de-Mensaje.py
"""

import sys

from dotenv import load_dotenv
from langchain.agents import create_agent

load_dotenv()

# En Windows, la consola no soporta UTF-8 por defecto. Esto fuerza a Python a usar UTF-8 en la salida estándar.
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

# main es la función principal del script. Crea un agente y lo invoca con distintos formatos de mensaje.
def main() -> None:
    agent = create_agent(
        model="deepseek-chat",
        system_prompt="Eres un poeta deportivo muy escueto. Responde en español de España.",
    )

    # Formato 1: una simple cadena de texto.
    result = agent.invoke({"messages": "Háblame del béisbol"})
    print("Con cadena:\n", result["messages"][-1].content)

    # Formato 2: un diccionario con rol y contenido (estilo OpenAI).
    result = agent.invoke(
        {"messages": {"role": "user", "content": "Escribe un haiku sobre los velocistas"}}
    )
    print("\nCon diccionario:\n", result["messages"][-1].content)


if __name__ == "__main__":
    main()

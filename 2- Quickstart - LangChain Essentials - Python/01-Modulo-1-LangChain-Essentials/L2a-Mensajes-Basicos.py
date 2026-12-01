"""
LECCIÓN 2 (a) · Modelos y mensajes — lo básico
==============================================

Qué enseña este script
----------------------
* Un agente sin herramientas es simplemente «modelo + prompt de sistema».
* La entrada es una lista de mensajes; aquí usamos un ``HumanMessage``.
* La salida es el estado del agente: ``result["messages"]`` contiene TODO el
  historial (mensaje humano + respuesta de la IA). El último es un ``AIMessage``.

Requisitos: ``.env`` con ``DEEPSEEK_API_KEY``.
Uso:  python L2a-Mensajes-Basicos.py
"""

import sys

from dotenv import load_dotenv
from langchain.agents import create_agent
from langchain_core.messages import HumanMessage

load_dotenv()  # carga DEEPSEEK_API_KEY desde el .env


# En Windows, la salida estándar no es UTF-8 por defecto. Esto puede causar errores
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")


def main() -> None:
    # El system_prompt (una cadena) se convierte internamente en un SystemMessage.
    agent = create_agent(
        model="deepseek-chat",
        system_prompt="Eres un comediante full stack. Responde en español de España.",
    )

    # Enviamos el mensaje del usuario como OBJETO HumanMessage.
    result = agent.invoke({"messages": [HumanMessage("Hola, ¿qué tal estás?")]})

    # La respuesta final es el último mensaje de la lista.
    ultimo = result["messages"][-1]
    print("Respuesta:", ultimo.content)
    print("Tipo del último mensaje:", type(ultimo).__name__)  # -> AIMessage

    # Recorremos el historial completo: verás 'human' y 'ai'.
    print("\nHistorial completo:")
    for msg in result["messages"]:
        print(f"  {msg.type}: {msg.content}")


if __name__ == "__main__":
    main()

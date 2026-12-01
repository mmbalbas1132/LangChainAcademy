"""
LECCIÓN 3 (b) · Streaming token a token (stream_mode="messages")
================================================================

Qué enseña este script
----------------------
* ``stream_mode="messages"`` emite la respuesta del modelo TOKEN A TOKEN, según
  se genera. Es lo que da la sensación de «escritura en directo» en un chatbot
  y minimiza la latencia percibida.
* Cada elemento es una tupla ``(token, metadata)``: ``token.content`` es el
  trozo de texto y ``metadata`` indica de qué nodo del grafo viene.

Requisitos: ``.env`` con ``DEEPSEEK_API_KEY``.
Uso:  python L3b-Stream-Messages-Token-a-Token.py
"""

import sys

from dotenv import load_dotenv
from langchain.agents import create_agent

load_dotenv()

#En Windows, la consola no soporta UTF-8 por defecto. Esto evita errores de codificación.
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

# main: crea un agente y lo ejecuta en modo streaming token a token.
def main() -> None:
    agent = create_agent(
        model="deepseek-chat",
        system_prompt="Eres un comediante full stack. Responde en español de España.",
    )

    for token, metadata in agent.stream(
        {"messages": [{"role": "user", "content": "Escribe un poema apto para toda la familia."}]},
        stream_mode="messages",
    ):
        # end="" y flush=True: imprimimos cada trozo en cuanto llega, sin saltos.
        print(token.content, end="", flush=True)
    print()


if __name__ == "__main__":
    main()

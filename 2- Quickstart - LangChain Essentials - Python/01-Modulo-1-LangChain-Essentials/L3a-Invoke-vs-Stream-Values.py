"""
LECCIÓN 3 (a) · Streaming: invoke frente a stream_mode="values"
===============================================================

Qué enseña este script
----------------------
* ``invoke``: esperas a que el agente termine y recibes el resultado de golpe.
* ``stream(..., stream_mode="values")``: recibes el ESTADO COMPLETO del agente
  después de cada paso del bucle (útil para ver cómo avanza).

Requisitos: ``.env`` con ``DEEPSEEK_API_KEY``.
Uso:  python L3a-Invoke-vs-Stream-Values.py
"""

import sys

from dotenv import load_dotenv
from langchain.agents import create_agent

load_dotenv()

# En Windows, la consola no soporta UTF-8 por defecto. Esto evita errores de codificación.
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")


def main() -> None:
    agent = create_agent(
        model="deepseek-chat",
        system_prompt="Eres un comediante full stack. Responde en español de España.",
    )

    # 1) invoke: sin streaming, todo llega al final.
    resultado = agent.invoke({"messages": [{"role": "user", "content": "Cuéntame un chiste"}]})
    print("invoke (de golpe):\n", resultado["messages"][-1].content)

    # 2) stream con "values": un estado completo por cada paso.
    #    Imprimimos solo el último mensaje de cada estado.
    print("\n--- stream_mode='values'")
    for step in agent.stream(
        {"messages": [{"role": "user", "content": "Cuéntame un chiste de padres"}]},
        stream_mode="values",
    ):
        step["messages"][-1].pretty_print()


if __name__ == "__main__":
    main()

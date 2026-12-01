"""
LECCIÓN 2 (c) · ToolMessage y metadatos de la respuesta
=======================================================

Qué enseña este script
----------------------
* Cuando el agente usa una herramienta aparecen dos mensajes nuevos:
    - un ``AIMessage`` con ``tool_calls`` (el modelo PIDE ejecutar la herramienta),
    - un ``ToolMessage`` con el resultado de la herramienta.
* Metadatos del ``AIMessage`` final:
    - ``usage_metadata``: tokens de entrada/salida consumidos.
    - ``response_metadata``: datos del proveedor (modelo, motivo de fin...).

Requisitos: ``.env`` con ``DEEPSEEK_API_KEY``.
Uso:  python L2c-ToolMessage-y-Metadatos.py
"""

import sys

from dotenv import load_dotenv
from langchain.agents import create_agent
from langchain.tools import tool

load_dotenv()

# En Windows, la consola no soporta UTF-8 por defecto. Esto evita errores de codificación.
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

# Definimos una herramienta que comprueba si un haiku tiene exactamente 3 líneas.
@tool
def check_haiku_lines(text: str) -> str:
    """Comprueba si el texto del haiku tiene exactamente 3 líneas.

    Args:
        text: El haiku completo, con un salto de línea entre versos.

    Returns:
        Un mensaje que indica si el haiku es correcto o cuántas líneas tiene.
    """
    # Partimos el texto en líneas, ignorando espacios y líneas vacías.
    lines = [line.strip() for line in text.strip().splitlines() if line.strip()]
    print(f"[herramienta] Comprobando el haiku, tiene {len(lines)} líneas:\n{text}")

    if len(lines) != 3:
        return f"¡Incorrecto! Este haiku tiene {len(lines)} líneas. Un haiku debe tener exactamente 3."
    return "Correcto, este haiku tiene 3 líneas."


def main() -> None:
    agent = create_agent(
        model="deepseek-chat",
        tools=[check_haiku_lines],
        system_prompt=(
            "Eres un poeta deportivo que solo escribe haikus. Siempre revisas tu "
            "trabajo con la herramienta antes de responder. Responde en español de España."
        ),
    )
    result = agent.invoke({"messages": "Escríbeme un poema, por favor"})

    # Verás: human -> ai (tool_calls) -> tool -> ai (respuesta final)...
    print("\nTotal de mensajes:", len(result["messages"]))
    for msg in result["messages"]:
        msg.pretty_print()

    # Metadatos del último mensaje de la IA.
    ultimo = result["messages"][-1]
    print("\nusage_metadata:", ultimo.usage_metadata)
    print("response_metadata:", ultimo.response_metadata)

# Punto de entrada del script
if __name__ == "__main__":
    main()

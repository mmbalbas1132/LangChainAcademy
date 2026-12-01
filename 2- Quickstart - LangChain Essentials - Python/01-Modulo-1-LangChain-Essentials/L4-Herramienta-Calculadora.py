"""
LECCIÓN 4 · Herramientas: nombre, descripción y argumentos
==========================================================

Qué enseña este script
----------------------
* El modelo decide si usar una herramienta SOLO por lo que ve de ella:
  su **nombre**, su **descripción** y sus **argumentos** (tipos y descripciones).
* ``@tool("calculator", ...)``: cambia el nombre que ve el modelo.
* ``parse_docstring=True``: extrae del docstring (formato Google) la
  descripción de cada argumento.
* ``description=...``: sobrescribe la descripción. Aquí se usa para forzar que
  el modelo use la calculadora incluso con números enteros sencillos.

Requisitos: ``.env`` con ``DEEPSEEK_API_KEY``.
Uso:  python L4-Herramienta-Calculadora.py
"""

import sys
from typing import Literal

from dotenv import load_dotenv
from langchain.agents import create_agent
from langchain.tools import tool

load_dotenv()

# En Windows, la consola de Python no soporta UTF-8 por defecto. Esto evita errores
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")


@tool(
    "calculator",
    parse_docstring=True,
    description=(
        "Realiza operaciones aritméticas básicas con dos números reales. "
        "Úsala siempre que haya operaciones con cualquier número, aunque sean enteros."
    ),
)
def real_number_calculator(
    a: float, b: float, operation: Literal["add", "subtract", "multiply", "divide"]
) -> float:
    """Realiza operaciones aritméticas básicas con dos números reales.

    Args:
        a (float): El primer número.
        b (float): El segundo número.
        operation (Literal["add", "subtract", "multiply", "divide"]):
            La operación aritmética que se realizará.

            - `"add"`: devuelve la suma de `a` y `b`.
            - `"subtract"`: devuelve el resultado de `a - b`.
            - `"multiply"`: devuelve el producto de `a` y `b`.
            - `"divide"`: devuelve el resultado de `a / b`. Falla si `b` es cero.

    Returns:
        float: El resultado numérico de la operación indicada.

    Raises:
        ValueError: Si la operación no es válida o se intenta dividir entre cero.
    """
    # Este print demuestra si el modelo ha llamado realmente a la herramienta.
    print("   [herramienta] Invocando la calculadora")
    if operation == "add":
        return a + b
    if operation == "subtract":
        return a - b
    if operation == "multiply":
        return a * b
    if operation == "divide":
        if b == 0:
            raise ValueError("No se permite dividir entre cero.")
        return a / b
    raise ValueError(f"Operación no válida: {operation}")


def main() -> None:
    # 1) Esto es exactamente lo que el modelo «ve» de la herramienta.
    print("Nombre:", real_number_calculator.name)
    print("Descripción:", real_number_calculator.description)
    print("Argumentos:", real_number_calculator.args)

    # 2) Probamos con decimales y con enteros.
    agent = create_agent(
        model="deepseek-chat",
        tools=[real_number_calculator],
        system_prompt="Eres un asistente útil. Responde en español de España.",
    )
    for operacion in ("3.1125 * 4.1234", "3 * 4", "3.0 * 4.0"):
        print(f"\n¿Cuánto es {operacion}?")
        result = agent.invoke(
            {"messages": [{"role": "user", "content": f"¿Cuánto es {operacion}?"}]}
        )
        print("->", result["messages"][-1].content)


if __name__ == "__main__":
    main()

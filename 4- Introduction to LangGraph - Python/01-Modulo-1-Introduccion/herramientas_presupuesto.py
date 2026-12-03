"""
Herramientas compartidas del Módulo 1 · Asistente de presupuestos
=================================================================

Módulo auxiliar (NO se ejecuta por sí solo). Los scripts ``L4b``, ``L4d``, ``L5``,
``L6`` y ``L7`` lo importan con ``from herramientas_presupuesto import ...``.
Funciona porque Python añade a ``sys.path`` la carpeta del script que se ejecuta.

Por qué basta con funciones normales
------------------------------------
* ``bind_tools`` y ``ToolNode`` aceptan funciones de Python tal cual, sin ``@tool``.
* El modelo decide cuándo y cómo llamarlas leyendo su **nombre**, los **tipos** de
  sus argumentos y el **docstring**. Por eso hay que escribirlos con cuidado.
* Los nombres se dejan en inglés, como en el curso: son identificadores técnicos.
"""


def multiply(a: int, b: int) -> int:
    """Multiplica a por b.

    Args:
        a: primer entero.
        b: segundo entero.
    """
    return a * b


def add(a: int, b: int) -> int:
    """Suma a y b.

    Args:
        a: primer entero.
        b: segundo entero.
    """
    return a + b


def divide(a: int, b: int) -> float:
    """Divide a entre b.

    Args:
        a: dividendo.
        b: divisor (no puede ser 0).
    """
    # Si b es 0 se lanza ZeroDivisionError; ToolNode lo captura y se lo devuelve
    # al modelo como un ToolMessage de error, en lugar de romper el grafo.
    return a / b


# Lista con las tres herramientas, para el agente de las Lecciones 6 y 7.
TOOLS = [add, multiply, divide]

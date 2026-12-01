"""
LECCIÓN 7 (a) · Salida estructurada con TypedDict
=================================================

Qué enseña este script
----------------------
* ``response_format=<esquema>``: el agente devuelve, además de los mensajes,
  una respuesta con la forma exacta que le pidas.
* La respuesta estructurada va APARTE, en ``result["structured_response"]``.
* Con un ``TypedDict`` el resultado es un **diccionario** normal de Python.

Ejemplo: extraer los datos de contacto de una transcripción desordenada.
Versión con Pydantic: ``L7b-Salida-Estructurada-Pydantic.py``.

Requisitos: ``.env`` con ``DEEPSEEK_API_KEY``.
Uso:  python L7a-Salida-Estructurada-TypedDict.py
"""

import sys

from dotenv import load_dotenv
from langchain.agents import create_agent
from typing_extensions import TypedDict

load_dotenv()

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")


class ContactInfo(TypedDict):
    """Datos de contacto de una persona."""

    name: str
    email: str
    phone: str


CONVERSACION = (
    "Hemos hablado con John Doe. Trabaja en Example. Su número es, a ver, "
    "cinco, cinco, cinco, uno dos tres, cuatro, cinco, seis siete. ¿Lo has "
    "pillado? Y su correo era john arroba example.com. Quería pedir 50 cajas "
    "de cereales Captain Crunch."
)


def main() -> None:
    agent = create_agent(model="deepseek-chat", response_format=ContactInfo)
    result = agent.invoke({"messages": [{"role": "user", "content": CONVERSACION}]})

    respuesta = result["structured_response"]
    print("Tipo:", type(respuesta).__name__)   # -> dict
    print("Respuesta:", respuesta)
    print("Solo el correo:", respuesta["email"])  # acceso como diccionario


if __name__ == "__main__":
    main()

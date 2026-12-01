"""
LECCIÓN 7 (b) · Salida estructurada con Pydantic
================================================

Qué enseña este script
----------------------
* Igual que ``L7a``, pero el esquema es un ``BaseModel`` de Pydantic.
* El resultado es una **instancia validada** del modelo: se accede con
  atributos (``respuesta.email``) y Pydantic comprueba los tipos.

Requisitos: ``.env`` con ``DEEPSEEK_API_KEY``.
Uso:  python L7b-Salida-Estructurada-Pydantic.py
"""

import sys

from dotenv import load_dotenv
from langchain.agents import create_agent
from pydantic import BaseModel

load_dotenv()

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")


class ContactInfo(BaseModel):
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
    print("Tipo:", type(respuesta).__name__)   # -> ContactInfo
    print("Respuesta:", respuesta)
    print("Solo el correo:", respuesta.email)  # acceso como atributo


if __name__ == "__main__":
    main()

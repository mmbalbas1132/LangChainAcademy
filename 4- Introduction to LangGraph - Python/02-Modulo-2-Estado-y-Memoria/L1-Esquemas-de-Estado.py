"""
LECCIÓN 1 · State Schema: TypedDict, dataclass y Pydantic
=========================================================

Qué enseña este script
----------------------
El **esquema de estado** define qué claves tiene el estado y de qué tipo son.
LangGraph admite tres formas de declararlo:

* ``TypedDict``: un diccionario con tipos. Se accede con ``state["name"]``.
  Los tipos son solo «pistas» para el IDE: NO se comprueban en ejecución.
* ``dataclass``: sintaxis concisa, acceso con ``state.name``. Tampoco valida.
* **Pydantic** (``BaseModel``): SÍ valida. Un valor inválido lanza ``ValidationError``,
  tanto al crear el objeto como al invocar el grafo con una entrada incorrecta.

Se usa el mismo grafo de juguete con los tres esquemas:
``START → node_1 → (node_2 | node_3) → END``.

No usa ningún modelo: NO necesita clave de API.
Uso:  python L1-Esquemas-de-Estado.py
"""

import random
import sys
from dataclasses import dataclass
from typing import Literal

from langgraph.graph import END, START, StateGraph
from pydantic import BaseModel, ValidationError, field_validator
from typing_extensions import TypedDict

# En Windows la consola puede no ser UTF-8; así los acentos no dan error al imprimir.
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")


# 1) TypedDict: Literal indica los valores esperados, pero nadie lo comprueba.
class EstadoTypedDict(TypedDict):
    name: str
    mood: Literal["contento", "triste"]


# 2) dataclass: igual de permisiva, pero con acceso por atributo (state.name).
@dataclass
class EstadoDataclass:
    name: str
    mood: Literal["contento", "triste"]


# 3) Pydantic: un validador rechaza cualquier ánimo que no sea de los permitidos.
class EstadoPydantic(BaseModel):
    name: str
    mood: str  # «contento» o «triste»

    @field_validator("mood")
    @classmethod
    def validar_mood(cls, valor: str) -> str:
        if valor not in ("contento", "triste"):
            raise ValueError("El ánimo debe ser «contento» o «triste»")
        return valor


# Arista condicional de juguete: reparte al 50 % entre node_2 y node_3.
def decidir_animo(state) -> Literal["node_2", "node_3"]:
    return "node_2" if random.random() < 0.5 else "node_3"


def construir_grafo(esquema, acceso_por_atributo: bool):
    """Construye el grafo de juguete para cualquiera de los tres esquemas.

    Args:
        esquema: la clase de estado (TypedDict, dataclass o Pydantic).
        acceso_por_atributo: True para dataclass/Pydantic (state.name);
            False para TypedDict (state["name"]).
    """

    def node_1(state) -> dict:
        nombre = state.name if acceso_por_atributo else state["name"]
        return {"name": nombre + " está ..."}

    builder = StateGraph(esquema)
    builder.add_node("node_1", node_1)
    builder.add_node("node_2", lambda state: {"mood": "contento"})
    builder.add_node("node_3", lambda state: {"mood": "triste"})
    builder.add_edge(START, "node_1")
    builder.add_conditional_edges("node_1", decidir_animo)
    builder.add_edge("node_2", END)
    builder.add_edge("node_3", END)
    return builder.compile()


def main() -> None:
    # 1) TypedDict y dataclass funcionan igual; cambia cómo se lee el estado.
    print("TypedDict →", construir_grafo(EstadoTypedDict, False).invoke({"name": "Manuel"}))
    print("dataclass →", construir_grafo(EstadoDataclass, True).invoke(EstadoDataclass("Manuel", "triste")))

    # 2) El problema: ni TypedDict ni dataclass validan. «enfadado» pasa sin error.
    print("dataclass con valor inválido (¡sin error!):", EstadoDataclass(name="Manuel", mood="enfadado"))

    # 3) La solución: Pydantic rechaza el valor inválido al crear el objeto...
    try:
        EstadoPydantic(name="Manuel", mood="enfadado")
    except ValidationError as error:
        print("Pydantic rechaza «enfadado»:", error.errors()[0]["msg"])

    # 4) ...y también cuando llega como ENTRADA del grafo.
    grafo = construir_grafo(EstadoPydantic, True)
    print("Pydantic válido →", grafo.invoke(EstadoPydantic(name="Manuel", mood="triste")))
    try:
        grafo.invoke({"name": "Manuel", "mood": "enfadado"})
    except ValidationError:
        print("El grafo también rechaza una entrada inválida.")

    # Detalle: la SALIDA del grafo es un diccionario, no una instancia del modelo Pydantic.


if __name__ == "__main__":
    main()

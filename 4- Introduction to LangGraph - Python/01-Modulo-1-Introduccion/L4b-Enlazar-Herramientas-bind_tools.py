"""
LECCIÓN 4 (b) · Enlazar herramientas al modelo (``bind_tools``)
===============================================================

Qué enseña este script
----------------------
* ``llm.bind_tools([multiply])`` le describe al modelo la herramienta (nombre,
  argumentos y docstring) en cada llamada.
* Si la pregunta lo requiere, el modelo NO devuelve texto: devuelve un ``AIMessage``
  con ``tool_calls``, es decir, el **nombre** de la herramienta y los **argumentos**.
* Importante: el modelo solo PIDE la llamada; NO ejecuta la herramienta. Ejecutarla
  es trabajo nuestro (o de ``ToolNode``, en la Lección 5).

Requisitos: ``.env`` con ``DEEPSEEK_API_KEY``.
Uso:  python L4b-Enlazar-Herramientas-bind_tools.py
"""

import sys

from dotenv import load_dotenv
from langchain.chat_models import init_chat_model
from langchain_core.messages import HumanMessage

from herramientas_presupuesto import multiply

load_dotenv()

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")


def main() -> None:
    llm = init_chat_model(model="deepseek-chat", temperature=0)
    llm_con_herramientas = llm.bind_tools([multiply])

    # 1) Pregunta que encaja con la herramienta → tool_calls con los argumentos.
    llamada = llm_con_herramientas.invoke([HumanMessage(content="¿Cuánto es 2 multiplicado por 3?")])
    print("content   :", repr(llamada.content))  # normalmente vacío
    print("tool_calls:", llamada.tool_calls)
    # → [{'name': 'multiply', 'args': {'a': 2, 'b': 3}, 'id': '…', 'type': 'tool_call'}]

    # 2) Ejecutamos NOSOTROS la herramienta con los argumentos que eligió el modelo.
    args = llamada.tool_calls[0]["args"] if llamada.tool_calls else {}
    if args:
        print("Resultado de multiply(**args):", multiply(**args))

    # 3) Pregunta que no necesita la herramienta → respuesta normal en texto.
    saludo = llm_con_herramientas.invoke([HumanMessage(content="¡Hola! ¿Qué tal?")])
    print("\ncontent   :", saludo.content)
    print("tool_calls:", saludo.tool_calls)  # lista vacía

    llamada2 = llm_con_herramientas.invoke([HumanMessage(content="Dame una receta con pollo y arroz")])
    print("\ncontent   :", llamada2.content)

if __name__ == "__main__":
    main()

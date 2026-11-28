"""
Verificador del entorno · Project: Deep Research with LangGraph
================================================================

Comprueba, sin gastar ni un token, que todo está listo para ejecutar los
ejemplos de esta carpeta:

  1. Versión de Python (3.11 a 3.13, como pide el curso).
  2. Que estás dentro de un entorno virtual.
  3. Que los paquetes necesarios están instalados (y su versión).
  4. Que existe el archivo ``.env`` (en esta carpeta o en una superior) y que las claves obligatorias tienen valor
     (nunca se imprime el valor de una clave, solo si está o no).
  5. Que no hay conflictos entre variables del sistema y las del ``.env``.
  6. Que existen los programas externos: ``node``/``npx`` (Módulo 4, MCP) y, opcionalmente, ``langgraph``.
  7. Que existe el recurso ``resources/files/coffee_shops_sf.md`` (Módulo 4).

Uso (desde cualquier carpeta)::

    python verificar_entorno.py

Código de salida: 0 si no hay errores, 1 si hay algún error (los avisos no
cuentan como error).
"""

import importlib.metadata as metadata
import os
import shutil
import sys
from pathlib import Path
from typing import List, Optional

# En Windows la consola puede no admitir los emojis o símbolos que a veces
# devuelve el modelo: forzamos UTF-8 (y sustituimos lo imposible) para no fallar.
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

# Carpeta raíz del curso = carpeta donde está este archivo.
RAIZ = Path(__file__).resolve().parent

# Paquetes imprescindibles: (nombre de distribución en pip, para qué sirve).
PAQUETES_OBLIGATORIOS = [
    ("langchain", "init_chat_model y mensajes"),
    ("langchain-core", "herramientas y mensajes"),
    ("langgraph", "StateGraph, Command, Send y subgrafos"),
    ("pydantic", "esquemas de salida estructurada"),
    ("python-dotenv", "carga del .env"),
    ("langchain-openai", "modelos de OpenAI (scoping, resumen, compresión, informe)"),
    ("langchain-anthropic", "modelos de Anthropic (supervisor e investigadores)"),
    ("tavily-python", "búsqueda web con Tavily"),
]
# Cada uno pertenece a un módulo concreto: si falta, solo fallará ese módulo.
PAQUETES_POR_MODULO = [
    ("langchain-mcp-adapters", "cliente MCP (Módulo 4)"),
    ("langsmith", "evaluaciones en LangSmith (Módulos 2, 3 y 5)"),
    ("langgraph-cli", "servidor local «langgraph dev» (Módulo 6)"),
    ("langgraph-api", "servidor en memoria de «langgraph dev» (extra [inmem], Módulo 6)"),
]
PAQUETES_OPCIONALES = [
    ("langchain-deepseek", "solo si cambias el modelo a DeepSeek (sugerencia, sin probar)"),
]
CLAVES_OBLIGATORIAS = [
    ("OPENAI_API_KEY", "scoping, resumen, compresión, informe y jueces"),
    ("ANTHROPIC_API_KEY", "supervisor e investigadores"),
    ("TAVILY_API_KEY", "búsqueda web"),
]
CLAVES_OPCIONALES = [
    ("LANGSMITH_API_KEY", "opcional: evaluaciones y trazas"),
    ("DEEPSEEK_API_KEY", "solo si cambias el modelo a DeepSeek"),
]
# Programas externos: (nombre del ejecutable, para qué sirve, ¿imprescindible para algún módulo?).
PROGRAMAS = [
    ("node", "Node.js: lo necesita el servidor MCP del Módulo 4", True),
    ("npx", "npx (incluido con Node.js): lanza el servidor MCP del Módulo 4", True),
    ("langgraph", "CLI de LangGraph: «langgraph dev» (pip install -U \"langgraph-cli[inmem]\")", False),
]
# Recursos del curso (relativos a esta carpeta).
RECURSOS = [("resources/files/coffee_shops_sf.md", "documento de ejemplo para el Módulo 4 (MCP)")]

errores: List[str] = []
avisos: List[str] = []


def ok(texto: str) -> None:
    """Imprime una comprobación superada."""
    print(f"  ✅ {texto}")


def aviso(texto: str) -> None:
    """Imprime un aviso (no impide ejecutar) y lo registra."""
    avisos.append(texto)
    print(f"  ⚠️  {texto}")


def error(texto: str) -> None:
    """Imprime un error (impide ejecutar) y lo registra."""
    errores.append(texto)
    print(f"  ❌ {texto}")


def version_paquete(nombre: str) -> Optional[str]:
    """Devuelve la versión instalada de un paquete, o ``None`` si no está.

    Args:
        nombre: nombre de la distribución en pip.

    Returns:
        La versión instalada o ``None``.
    """
    try:
        return metadata.version(nombre)
    except metadata.PackageNotFoundError:
        return None


def comprobar_python() -> None:
    """Valida versión de Python y que haya un entorno virtual activo."""
    print("\n1) Python")
    v = sys.version_info
    texto = f"Python {v.major}.{v.minor}.{v.micro} ({sys.executable})"
    if (3, 11) <= (v.major, v.minor) < (3, 14):
        ok(texto)
    else:
        aviso(
            f"{texto}: el curso pide Python 3.11, 3.12 o 3.13. Puede funcionar, pero no está garantizado "
            "(los ejemplos se probaron en 3.13; ver la Bienvenida, 4.1)"
        )
    en_venv = sys.prefix != getattr(sys, "base_prefix", sys.prefix)
    if en_venv:
        ok("Entorno virtual activo")
    else:
        aviso("No estás en un entorno virtual (recomendado: python -m venv .venv)")


def comprobar_paquetes() -> None:
    """Comprueba que los paquetes obligatorios, los de cada módulo y los opcionales están instalados."""
    print("\n2) Paquetes")
    for nombre, para in PAQUETES_OBLIGATORIOS:
        ver = version_paquete(nombre)
        if ver:
            ok(f"{nombre} {ver}  ({para})")
        else:
            error(f"Falta {nombre}  ({para})  ->  pip install -r requirements.txt")
    for nombre, para in PAQUETES_POR_MODULO:
        ver = version_paquete(nombre)
        if ver:
            ok(f"{nombre} {ver}  ({para})")
        else:
            aviso(f"Sin instalar: {nombre}  ({para})  ->  pip install -r requirements.txt")
    for nombre, para in PAQUETES_OPCIONALES:
        ver = version_paquete(nombre)
        if ver:
            ok(f"{nombre} {ver}  ({para})")
        else:
            aviso(f"Opcional sin instalar: {nombre}  ({para})")


def leer_env(ruta: Path) -> dict:
    """Lee un ``.env`` sencillo (CLAVE=valor) sin dependencias externas.

    Args:
        ruta: Ruta del archivo ``.env``.

    Returns:
        Diccionario clave -> valor (sin comillas). Ignora comentarios y vacíos.
    """
    datos = {}
    for linea in ruta.read_text(encoding="utf-8").splitlines():
        linea = linea.strip()
        if not linea or linea.startswith("#") or "=" not in linea:
            continue
        clave, valor = linea.split("=", 1)
        datos[clave.strip()] = valor.strip().strip("'\"")
    return datos


def es_marcador(valor: str) -> bool:
    """Indica si un valor sigue siendo el texto de la plantilla (sin rellenar).

    Args:
        valor: valor leído del ``.env``.

    Returns:
        ``True`` si está vacío o es el texto de la plantilla.
    """
    return not valor or valor.startswith("tu_clave") or valor.startswith("your_")


def comprobar_env() -> None:
    """Valida el ``.env``, las claves y los conflictos con variables del sistema."""
    print("\n3) Claves de API (.env)")
    # Igual que load_dotenv(): busca el .env en la carpeta raíz y, si no está, hacia arriba.
    ruta = next((c / ".env" for c in [RAIZ, *RAIZ.parents] if (c / ".env").exists()), None)
    if ruta is None:
        error("No existe .env en la carpeta raíz ni en las superiores  ->  copia .env.example como .env y rellénalo")
        return
    ok(f"Encontrado {ruta}")
    datos = leer_env(ruta)
    for clave, para in CLAVES_OBLIGATORIAS:
        if es_marcador(datos.get(clave, "")):
            error(f"{clave} sin rellenar en el .env ({para})")
        else:
            ok(f"{clave} definida")
    for clave, para in CLAVES_OPCIONALES:
        if es_marcador(datos.get(clave, "")):
            aviso(f"{clave} sin rellenar ({para})")
        else:
            ok(f"{clave} definida")
    tracing = datos.get("LANGSMITH_TRACING", datos.get("LANGSMITH_TRACING_V2", "")).lower() == "true"
    if tracing and es_marcador(datos.get("LANGSMITH_API_KEY", "")):
        error("El tracing de LangSmith está activado pero falta LANGSMITH_API_KEY")
    # load_dotenv() NO pisa variables que ya existan en el sistema: si difieren, gana el sistema.
    for clave, valor in datos.items():
        if clave.endswith("_API_KEY") and clave in os.environ and os.environ[clave] != valor and not es_marcador(valor):
            aviso(f"{clave} está definida en el sistema con OTRO valor: load_dotenv() no la sobrescribirá")


def comprobar_programas() -> None:
    """Comprueba que están en el ``PATH`` los programas externos."""
    print("\n4) Programas de línea de comandos")
    for nombre, para, necesario in PROGRAMAS:
        if shutil.which(nombre):
            ok(f"{nombre} encontrado  ({para})")
        elif necesario:
            aviso(f"{nombre} no está en el PATH  ({para}); sin él fallan solo las demos de MCP")
        else:
            aviso(f"{nombre} no está en el PATH  ({para})")


def comprobar_recursos() -> None:
    """Comprueba que existen los archivos de recursos del curso."""
    print("\n5) Recursos")
    for relativa, para in RECURSOS:
        if (RAIZ / relativa).is_file():
            ok(f"{relativa}  ({para})")
        else:
            error(f"Falta {relativa}  ({para})")


def main() -> int:
    """Ejecuta todas las comprobaciones y devuelve el código de salida.

    Returns:
        0 si no hay errores y 1 si hay alguno (los avisos no cuentan).
    """
    print("Verificando el entorno de", RAIZ)
    comprobar_python()
    comprobar_paquetes()
    comprobar_env()
    comprobar_programas()
    comprobar_recursos()
    print("\n" + "=" * 60)
    print(f"Resultado: {len(errores)} error(es), {len(avisos)} aviso(s)")
    if errores:
        print("Corrige los errores (❌) antes de ejecutar los ejemplos.")
        return 1
    print("Todo listo para ejecutar los ejemplos. ✅")
    return 0


if __name__ == "__main__":
    sys.exit(main())

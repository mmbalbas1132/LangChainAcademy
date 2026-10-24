"""
Verificador del entorno · Quickstart - LangChain Essentials - Python
=====================================================================

Comprueba, sin gastar ni un token, que todo está listo para ejecutar los
ejemplos de esta carpeta:

  1. Versión de Python (>=3.11 y <3.14, como pide el curso).
  2. Que estás dentro de un entorno virtual.
  3. Que los paquetes necesarios están instalados (y su versión).
  4. Que existe el archivo ``.env`` (en esta carpeta o en una superior) y que la
     clave obligatoria tiene valor (nunca se imprime el valor de una clave).
  5. Que no hay conflictos entre variables del sistema y las del ``.env``.
  6. Que existen ``sql_db.py`` y ``resources/Chinook.db``, y que ``uvx`` está
     disponible para la Lección 5 (MCP).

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
    ("langchain", "create_agent, mensajes, middleware"),
    ("langchain-core", "herramientas y mensajes"),
    ("langchain-openai", "modelos de OpenAI"),
    ("langgraph", "checkpointer, Command, interrupciones, runtime"),
    ("sqlalchemy", "base de datos SQL (sql_db.py)"),
    ("langchain-mcp-adapters", "cliente MCP (Lección 5)"),
    ("mcp", "servidor MCP propio (FastMCP)"),
    ("python-dotenv", "carga del .env"),
]
PAQUETES_OPCIONALES = [
    ("langchain-anthropic", "modelo Claude (alternativa, opcional)"),
    ("langchain-deepseek", "modelo DeepSeek (tu alternativa habitual)"),
    ("langgraph-cli", "Studio (langgraph dev)"),
    ("langsmith", "trazas"),
]
CLAVES_OBLIGATORIAS = ["OPENAI_API_KEY"]
CLAVES_OPCIONALES = ["LANGSMITH_API_KEY", "ANTHROPIC_API_KEY", "DEEPSEEK_API_KEY"]
# (ruta relativa, para qué sirve, ¿es un error que falte?)
RECURSOS = [
    ("sql_db.py", "módulo auxiliar oficial (SQLDatabase) de las Lecciones 1, 6, 8 y 9", True),
    ("resources/Chinook.db", "base de datos de ejemplo de las Lecciones 1, 6, 8 y 9", False),
]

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
    """Devuelve la versión instalada de un paquete, o ``None`` si no está."""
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
        aviso(f"{texto}: el curso pide >=3.11 y <3.14 (puede funcionar, pero no está garantizado)")
    en_venv = sys.prefix != getattr(sys, "base_prefix", sys.prefix)
    if en_venv:
        ok("Entorno virtual activo")
    else:
        aviso("No estás en un entorno virtual (recomendado: python -m venv .venv)")


def comprobar_paquetes() -> None:
    """Comprueba que los paquetes obligatorios y opcionales están instalados."""
    print("\n2) Paquetes")
    for nombre, para in PAQUETES_OBLIGATORIOS:
        ver = version_paquete(nombre)
        if ver:
            ok(f"{nombre} {ver}  ({para})")
        else:
            error(f"Falta {nombre}  ({para})  ->  pip install -r requirements.txt")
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
    """Indica si un valor sigue siendo el texto de la plantilla (sin rellenar)."""
    return not valor or valor.startswith("tu_clave") or valor.startswith("your_")


def comprobar_env() -> None:
    """Valida el ``.env``, las claves y los conflictos con variables del sistema."""
    print("\n3) Claves de API (.env)")
    # Igual que load_dotenv(): busca el .env en la carpeta raíz y, si no está, hacia arriba.
    ruta = next((c / ".env" for c in [RAIZ, *RAIZ.parents] if (c / ".env").exists()), None)
    if ruta is None:
        error("No existe .env en la carpeta raíz  ->  copia .env.example como .env y rellénalo")
        return
    ok(f"Encontrado {ruta}")
    datos = leer_env(ruta)
    for clave in CLAVES_OBLIGATORIAS:
        if es_marcador(datos.get(clave, "")):
            error(f"{clave} sin rellenar en el .env")
        else:
            ok(f"{clave} definida")
    for clave in CLAVES_OPCIONALES:
        if es_marcador(datos.get(clave, "")):
            aviso(f"{clave} sin rellenar (opcional)")
        else:
            ok(f"{clave} definida")
    if datos.get("LANGSMITH_TRACING", "").lower() == "true" and es_marcador(datos.get("LANGSMITH_API_KEY", "")):
        error("LANGSMITH_TRACING=true pero falta LANGSMITH_API_KEY")
    # load_dotenv() NO pisa variables que ya existan en el sistema: si difieren, gana el sistema.
    for clave, valor in datos.items():
        if clave.endswith("_API_KEY") and clave in os.environ and os.environ[clave] != valor and not es_marcador(valor):
            aviso(f"{clave} está definida en el sistema con OTRO valor: load_dotenv() no la sobrescribirá")


def comprobar_recursos() -> None:
    """Comprueba ``sql_db.py``, ``resources/Chinook.db`` y la herramienta ``uvx``."""
    print("\n4) Recursos")
    for relativa, para, obligatorio in RECURSOS:
        if (RAIZ / relativa).exists():
            ok(f"{relativa}  ({para})")
        elif obligatorio:
            error(f"Falta {relativa}  ({para})")
        else:
            aviso(f"Falta {relativa}  ({para}); las demos correspondientes se omitirán")
    if shutil.which("uvx"):
        ok("uvx disponible  (Lección 5: servidor MCP de hora del curso)")
    else:
        aviso("uvx no encontrado: la demo 'mcp' usará el servidor MCP propio (instala uv para usar el del curso)")


def main() -> int:
    """Ejecuta todas las comprobaciones y devuelve el código de salida."""
    print("Verificando el entorno de", RAIZ)
    comprobar_python()
    comprobar_paquetes()
    comprobar_env()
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

"""
Verificador del entorno · Introduction to Deep Agents
=====================================================

Comprueba, sin gastar ni un token, que todo está listo para ejecutar los
ejemplos de esta carpeta:

  1. Versión de Python (3.11 o superior; ver el aviso sobre 3.14) y entorno virtual.
  2. Que los paquetes necesarios están instalados (y su versión).
  3. Que existe el archivo ``.env`` (en esta carpeta o en una superior) y que hay al menos una clave de
     modelo con valor (nunca se imprime el valor de una clave, solo si está o no).
  4. Que no hay conflictos entre variables del sistema y las del ``.env``.
  5. Que existe ``Chinook.db`` (aquí o en la carpeta ``resources/`` del curso 1).
  6. Que existen las herramientas de línea de comandos opcionales (``langgraph`` y ``mda``).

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
    ("deepagents", "create_deep_agent (el curso fija la 0.7.0; los ejemplos se probaron con la 0.7.32)"),
    ("langchain", "init_chat_model, middleware y mensajes"),
    ("langgraph", "checkpointers, Command, servidor"),
    ("python-dotenv", "carga del .env"),
]
# Cada uno pertenece a un módulo concreto: si falta, solo fallará ese módulo.
PAQUETES_POR_MODULO = [
    ("langchain-anthropic", "modelo por defecto del curso (Anthropic)"),
    ("langchain-mcp-adapters", "MCP (Módulos 1 y 5)"),
    ("mcp", "servidor MCP propio de los ejemplos (Módulos 1 y 5)"),
    ("langchain-quickjs", "intérprete «eval» (Módulos 2, 4 y 5; en beta)"),
    ("langgraph-sdk", "cliente del servidor local (Módulo 5)"),
    ("langgraph-cli", "servidor local «langgraph dev» (Módulo 5)"),
    ("langsmith", "sandboxes de LangSmith y trazas (Módulo 2, opcional)"),
    ("tavily-python", "búsqueda web (Módulos 4 y 5, opcional)"),
    ("matplotlib", "gráficos del asistente (Módulo 5)"),
    ("markdown", "boletín en HTML (Módulos 4 y 5)"),
    ("nh3", "limpieza del HTML del boletín (Módulos 4 y 5)"),
]
PAQUETES_OPCIONALES = [
    ("managed-deepagents", "Módulo 6: SDK y comando «mda» (beta)"),
    ("langchain-deepseek", "otro proveedor: DeepSeek"),
    ("langchain-ollama", "otro proveedor: modelos locales con Ollama"),
]
# Claves de modelo: basta con UNA (la que use la constante MODELO de los ejemplos y de models.py).
CLAVES_MODELO = [
    ("ANTHROPIC_API_KEY", "por defecto en los ejemplos"),
    ("DEEPSEEK_API_KEY", "si cambias MODELO a deepseek:deepseek-chat"),
    ("OPENAI_API_KEY", "si cambias MODELO a un modelo de OpenAI"),
]
CLAVES_OPCIONALES = [
    ("TAVILY_API_KEY", "solo Módulos 4 y 5 (investigación web); sin ella esas demos se omiten"),
    ("LANGSMITH_API_KEY", "trazas, sandboxes (Módulo 2) y Managed Deep Agents (Módulo 6)"),
]
# Candidatas de Chinook.db (igual que buscan los ejemplos): en este curso o en el curso 1.
CANDIDATAS_CHINOOK = [
    RAIZ / "resources" / "Chinook.db",
    RAIZ / "resources" / "chinook.db",
    RAIZ.parent / "1- Introduction to LangChain - Python" / "resources" / "Chinook.db",
]
# Programas externos: (nombre del ejecutable, para qué sirve).
PROGRAMAS_OPCIONALES = [
    ("langgraph", "CLI de LangGraph (pip install -U \"langgraph-cli[inmem]\"); el Módulo 5 usa «python -m langgraph_cli»"),
    ("mda", "Módulo 6: CLI de Managed Deep Agents (pip install managed-deepagents==0.8.3)"),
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
    """Valida versión de Python, el sistema (WSL) y que haya un entorno virtual activo."""
    print("\n1) Python")
    v = sys.version_info
    texto = f"Python {v.major}.{v.minor}.{v.micro} ({sys.executable})"
    if (v.major, v.minor) < (3, 11):
        error(f"{texto}: el curso pide Python 3.11 o superior")
    elif (v.major, v.minor) >= (3, 14):
        aviso(
            f"{texto}: el curso admite hasta 3.14, pero los ejemplos se probaron con Python 3.13 "
            "(el intérprete langchain-quickjs no se ha probado en 3.14; ver la Bienvenida, 4.1)"
        )
    else:
        ok(texto)
    if os.name == "nt":
        aviso("Estás en Windows nativo: el curso se ejecuta desde WSL (Linux). Algunos ejemplos lanzan procesos "
              "(servidor local, MCP) que se probaron en Linux")
    elif "microsoft" in os.uname().release.lower():
        ok("Estás en WSL")
    en_venv = sys.prefix != getattr(sys, "base_prefix", sys.prefix)
    if en_venv:
        ok("Entorno virtual activo")
        if (Path(sys.prefix) / "Scripts").exists() and os.name != "nt":
            aviso("Este entorno virtual parece creado en Windows (tiene «Scripts/»): desde WSL necesitas uno de Linux")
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
    return not valor or valor.startswith("tu_clave") or valor.startswith("your_") or valor.startswith("sk-...")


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
    # Una clave cuenta si está en el .env o ya definida en el sistema (load_dotenv() no pisa el sistema).
    definidas = [c for c, _ in CLAVES_MODELO if not es_marcador(datos.get(c, "")) or os.environ.get(c)]
    for clave, para in CLAVES_MODELO:
        if clave in definidas:
            ok(f"{clave} definida  ({para})")
        else:
            aviso(f"{clave} sin rellenar o comentada con «#»  ({para})")
    if not definidas:
        error("Ninguna clave de modelo definida: rellena al menos ANTHROPIC_API_KEY (descoméntala si está con «#»)")
    elif "ANTHROPIC_API_KEY" not in definidas:
        aviso("Sin ANTHROPIC_API_KEY: los ejemplos usan Anthropic por defecto; cambia MODELO y models.py a tu proveedor")
    for clave, para in CLAVES_OPCIONALES:
        if es_marcador(datos.get(clave, "")) and not os.environ.get(clave):
            aviso(f"{clave} sin rellenar ({para})")
        else:
            ok(f"{clave} definida")
    tracing = datos.get("LANGSMITH_TRACING", datos.get("LANGSMITH_TRACING_V2", "")).lower() == "true"
    if tracing and es_marcador(datos.get("LANGSMITH_API_KEY", "")) and not os.environ.get("LANGSMITH_API_KEY"):
        error("El tracing de LangSmith está activado pero falta LANGSMITH_API_KEY")
    # load_dotenv() NO pisa variables que ya existan en el sistema: si difieren, gana el sistema.
    print("\n4) Conflictos con variables del sistema")
    conflictos = 0
    for clave, valor in datos.items():
        if clave.endswith("_API_KEY") and clave in os.environ and os.environ[clave] != valor and not es_marcador(valor):
            conflictos += 1
            aviso(f"{clave} está definida en el sistema con OTRO valor: load_dotenv() no la sobrescribirá")
    if not conflictos:
        ok("Sin conflictos")


def comprobar_recursos() -> None:
    """Comprueba que existe ``Chinook.db`` (en este curso o en el curso 1)."""
    print("\n5) Recursos")
    ruta = next((c for c in CANDIDATAS_CHINOOK if c.exists()), None)
    if ruta:
        ok(f"Chinook.db encontrada en {ruta}")
    else:
        aviso("Falta Chinook.db: las demos de SQL (Módulos 1, 2, 4 y 5) se omitirán. "
              "Copia la del curso 1 a resources/ o déjala donde está")


def comprobar_programas() -> None:
    """Comprueba que están disponibles los programas externos opcionales."""
    print("\n6) Programas de línea de comandos")
    for nombre, para in PROGRAMAS_OPCIONALES:
        ruta = shutil.which(nombre) or (str(Path(sys.executable).parent / nombre)
                                        if (Path(sys.executable).parent / nombre).exists() else None)
        if ruta:
            ok(f"{nombre} encontrado  ({para})")
        else:
            aviso(f"{nombre} no está disponible  ({para})")


def main() -> int:
    """Ejecuta todas las comprobaciones y devuelve el código de salida.

    Returns:
        0 si no hay errores y 1 si hay alguno (los avisos no cuentan).
    """
    print("Verificando el entorno de", RAIZ)
    comprobar_python()
    comprobar_paquetes()
    comprobar_env()
    comprobar_recursos()
    comprobar_programas()
    print("\n" + "=" * 60)
    print(f"Resultado: {len(errores)} error(es), {len(avisos)} aviso(s)")
    if errores:
        print("Corrige los errores (❌) antes de ejecutar los ejemplos.")
        return 1
    print("Todo listo para ejecutar los ejemplos. ✅")
    return 0


if __name__ == "__main__":
    sys.exit(main())

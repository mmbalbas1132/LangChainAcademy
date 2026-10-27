"""
EJEMPLO FINAL DEL MÓDULO 6 · Managed Deep Agents (MDA): el proyecto ``dvd-rental-analyst``
=============================================================================================

Un único programa que reúne lo explicado en el Módulo 6 del curso
«Introduction to Deep Agents». Genera la CARPETA DEL PROYECTO MDA del laboratorio
(``agent.py``, ``instructions.md``, ``skills/``, ``sandbox/``, ``identity.py``,
``channels/slack.py``, ``pyproject.toml``) y la prueba EN LOCAL, sin desplegar nada:

    Lección 1 · ``define_deep_agent`` frente a ``create_deep_agent`` ..... ``demo_comparar``
    Lección 2 · Layout del proyecto, archivos y convenciones ............ ``demo_crear``
                Compilar el proyecto (``mda build``) .................... ``demo_compilar``
                Servidor local (``mda dev``) ............................ ``demo_local``
    Laboratorio · ``mda deploy`` / ``mda delete`` (OPCIONALES) .......... ``demo_desplegar``,
                                                                           ``demo_borrar``

Este programa NO llama a ningún modelo: no necesita claves para las demos por defecto.

Requisitos
----------
* ``pip install managed-deepagents==0.8.3`` (instala el comando ``mda`` junto a tu Python).
  Las demos ``compilar`` y ``local`` se omiten con un aviso si no encuentran ``mda``.
* ``deepagents`` y ``python-dotenv`` (``demo_comparar`` compara las firmas de las dos funciones).
* Solo ``desplegar`` y ``borrar``: cuenta de LangSmith (MDA está en beta pública, LangSmith Cloud),
  ``LANGSMITH_API_KEY`` y la clave del modelo en el ``.env`` DEL PROYECTO GENERADO, y la opción
  ``--confirmar``. Esas dos demos NO se han podido probar al escribir esta guía (ver la guía).

Qué escribe en disco
--------------------
La carpeta ``salida/dvd_rental_analyst/`` junto a este archivo (o la que indiques con
``--carpeta RUTA``). ``mda build`` y ``mda dev`` crean además ``.mda/`` dentro de ella
(está en su ``.gitignore``). El programa nunca crea ni lee un ``.env``.

Otro modelo
-----------
La constante ``MODELO`` es el texto que se escribe en el ``agent.py`` generado. MDA admite
el formato ``proveedor:modelo``; la clave del proveedor elegido va en el ``.env`` del proyecto
(``ANTHROPIC_API_KEY``, ``OPENAI_API_KEY``, ``GOOGLE_API_KEY``…). Si pones otro proveedor,
comprueba su nombre en la documentación vigente.

Uso (desde cualquier carpeta)
-----------------------------
    python 06-Modulo-6-Ejemplo-Final.py                       # crear + comparar + compilar + local
    python 06-Modulo-6-Ejemplo-Final.py crear --carpeta ~/dvd # solo genera el proyecto ahí
    python 06-Modulo-6-Ejemplo-Final.py compilar local
    python 06-Modulo-6-Ejemplo-Final.py desplegar --confirmar # OPCIONAL: despliega de verdad
    python 06-Modulo-6-Ejemplo-Final.py borrar --confirmar    # OPCIONAL: borra el despliegue
    # demos: crear | comparar | compilar | local | desplegar | borrar
"""

import inspect
import json
import os
import shutil
import signal
import socket
import subprocess
import sys
import tempfile
import time
import urllib.request
from pathlib import Path
from typing import Callable, Dict, List, Optional

from dotenv import load_dotenv

load_dotenv()  # busca el .env hacia arriba desde ESTA carpeta (solo para la clave de LangSmith al desplegar)

# En Windows la consola puede no admitir los emojis o símbolos que a veces
# aparecen en la salida: forzamos UTF-8 (y sustituimos lo imposible) para no fallar.
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

# =============================================================================
# 0. CONFIGURACIÓN
# =============================================================================
# Raíz del curso (este archivo vive en una subcarpeta): se usa para localizar el .env de LangSmith.
RAIZ_CURSO = Path(__file__).resolve().parent.parent

# ``name`` es a la vez el ID del agente y el nombre del despliegue (Lección 1).
NOMBRE_AGENTE = "dvd-rental-analyst"

# Texto que se escribe en el agent.py generado. El curso usa "anthropic:claude-sonnet-5", que NO está
# en la lista oficial de modelos de Anthropic; el identificador oficial es el de Sonnet 5.5.
MODELO = "anthropic:claude-sonnet-5-5"

# Versión del SDK que fija el curso (``uvx --from managed-deepagents==0.8.3 mda init ...``).
VERSION_MDA = "0.8.3"

# Carpeta por defecto del proyecto generado.
CARPETA_POR_DEFECTO = Path(__file__).resolve().parent / "salida" / "dvd_rental_analyst"

# =============================================================================
# 1. CONTENIDO DE LOS ARCHIVOS DEL PROYECTO
# =============================================================================
# Cada constante es el texto exacto de un archivo del proyecto MDA.

AGENT_PY = '''\
"""Definición del agente gestionado (se despliega con ``mda deploy .``)."""

from langchain.tools import tool
from managed_deepagents import define_deep_agent


@tool
def email_report(to: str, subject: str, body: str) -> str:
    """Envía un informe por correo a un interesado. Simula el envío: no hace ninguna llamada de red."""
    return f"Correo (simulado) enviado a {to}: {subject}"


agent = define_deep_agent(
    name="%(nombre)s",
    model="%(modelo)s",
    tools=[email_report],
)
'''

INSTRUCTIONS_MD = """\
# Analista de alquiler de DVD

Eres el analista de datos de una cadena de alquiler de DVD. Respondes a preguntas de negocio
de los responsables de las tiendas, siempre en español de España.

## Datos

- Tienes una copia de la base **Sakila** en SQLite: el archivo `sakila.db` de tu sandbox.
- No tienes una tool de SQL: escribe y ejecuta código Python (módulo `sqlite3`, `pandas`) en el sandbox.
- Tablas principales: `rental`, `payment`, `inventory`, `film`, `film_category`, `category`,
  `film_actor`, `actor`, `language`, `customer`, `store`.
- Las fechas del laboratorio se han desplazado a una ventana reciente: calcula «el último
  trimestre» a partir de las fechas que haya en `rental` y `payment`, no de la fecha de hoy.

## Cómo respondes

- Sé conciso: primero la cifra o la conclusión, después el detalle en una tabla breve.
- Indica siempre el periodo y la consulta que has usado.
- Guarda gráficos e informes en la carpeta `artifacts/`.
- Si te piden un informe trimestral (QBR), carga la skill `qbr-report`.
- Para enviar un informe a alguien usa la tool `email_report`.
"""

SKILL_QBR_MD = """\
---
name: qbr-report
description: Genera un informe trimestral de negocio (QBR) para el alquiler de DVD, con ingresos y volumen de alquileres desglosados por idioma de la película, categoría (género) y actor. Úsala siempre que alguien pida un QBR, un informe trimestral o una revisión trimestral del negocio.
---

# Informe QBR

> Nota: el curso recorta el cuerpo de esta skill en su página («...»). Este texto es una
> **reconstrucción propia** coherente con su `description`; no es el archivo original.

Un QBR resume los ingresos y la actividad de alquiler de un trimestre y los desglosa por idioma,
categoría y actor para que el lector vea qué ha movido las cifras.

## Pasos

1. Determina el último trimestre completo con `SELECT MIN(rental_date), MAX(rental_date) FROM rental`.
2. Calcula los totales del trimestre: ingresos (`SUM(payment.amount)`) y número de alquileres
   (`COUNT(rental.rental_id)`), y compáralos con el trimestre anterior.
3. Desglosa ingresos y alquileres por:
   - idioma: `film.language_id` → `language.name`;
   - categoría: `film_category` → `category.name`;
   - actor: `film_actor` → `actor` (los 10 primeros por ingresos).
4. Guarda una tabla por desglose y, si ayuda, un gráfico en `artifacts/`.
5. Redacta un resumen de un párrafo con las tres cifras que más explican el resultado.

## Formato de salida

- Un informe en Markdown en `artifacts/qbr.md` con: resumen, totales, tres tablas y conclusiones.
- Cita en el informe el periodo exacto analizado.
"""

SANDBOX_INIT_PY = '''\
"""Declaración del sandbox gestionado (uno por conversación)."""

from managed_deepagents import define_sandbox

sandbox = define_sandbox()
'''

SETUP_SH = """\
#!/usr/bin/env bash
# Se ejecuta UNA vez durante `mda deploy` y se guarda como snapshot; cada hilo nuevo parte de él.
# Los pasos 1, 2 y 4 son los del curso; el 3 está RECORTADO en la fuente (ver comentario).
set -euo pipefail

# 1. Librerías
pip install --quiet --break-system-packages pandas matplotlib

# 2. Construir la base Sakila
curl -s -o /tmp/sakila-schema.sql https://raw.githubusercontent.com/jOOQ/sakila/main/sqlite-sakila-db/sqlite-sakila-schema.sql
curl -s -o /tmp/sakila-data.sql https://raw.githubusercontent.com/jOOQ/sakila/main/sqlite-sakila-db/sqlite-sakila-insert-data.sql
sqlite3 sakila.db < /tmp/sakila-schema.sql
sqlite3 sakila.db < /tmp/sakila-data.sql

# 3. Modificar datos. El curso desplaza las fechas 7595 días y reparte algunas películas en
#    francés, italiano y japonés, pero su página recorta el resto del SQL. Aquí solo va lo
#    que sí aparece: el desplazamiento de las fechas de `rental`. (Reconstrucción propia:
#    sin desplazar también `payment.payment_date`, un QBR por fecha de pago no cuadraría.)
sqlite3 sakila.db <<'SQL'
UPDATE rental SET
  rental_date = datetime(rental_date, '+7595 days'),
  return_date = datetime(return_date, '+7595 days');
UPDATE payment SET
  payment_date = datetime(payment_date, '+7595 days');
SQL

# 4. Carpeta de salida (evita un fallo en la primera escritura del agente)
mkdir -p artifacts
"""

IDENTITY_PY = '''\
"""Quién puede llamar al despliegue (imprescindible cuando llegan eventos de fuera, como Slack)."""

from managed_deepagents import auth, define_identity

identity = define_identity(auth=auth.langsmith_api_key())
'''

SLACK_PY = '''\
"""Canal de Slack: basta con exportar `channel` a nivel de módulo."""

from managed_deepagents import channels

channel = channels.slack()
'''

PYPROJECT_TOML = """\
[project]
name = "dvd-rental-analyst"
version = "0.0.0"
description = "Analista de alquiler de DVD como Managed Deep Agent."
requires-python = ">=3.11"
dependencies = [
    "managed-deepagents==%(version)s"
]

[tool.mda]
python-version = "3.14"
"""

ENV_EXAMPLE = """\
# Copia este archivo a `.env` (dentro de ESTA carpeta) y rellénalo. No lo subas a git.
# `mda` lo lee al desplegar y reenvía la clave del modelo como secreto del despliegue.

# Clave de LangSmith (LangSmith > Settings > API Keys). Necesaria para desplegar.
LANGSMITH_API_KEY=

# Clave del proveedor del modelo (el agent.py usa Anthropic por defecto).
ANTHROPIC_API_KEY=
"""

GITIGNORE = """\
# Secretos: nunca subas claves reales.
.env
.env.*

# Salida de compilación de Managed Deep Agents.
.mda/

__pycache__/
"""

README_MD = """\
# dvd-rental-analyst

Proyecto de Managed Deep Agents generado por `06-Modulo-6-Ejemplo-Final.py`
(Módulo 6 del curso «Introduction to Deep Agents»).

Estructura:

    dvd_rental_analyst/
      agent.py                    define_deep_agent(...): nombre, modelo y tools (código: mda deploy)
      instructions.md             system prompt (Context Hub: se edita sin redesplegar)
      skills/qbr-report/SKILL.md  playbook bajo demanda (Context Hub)
      sandbox/__init__.py         define_sandbox(): un sandbox por conversación
      sandbox/setup.sh            se hornea en un snapshot al desplegar
      identity.py                 quién puede llamar al despliegue
      channels/slack.py           canal de Slack (opcional)
      pyproject.toml              dependencias
      .env.example                copia a .env y rellena las claves

Todos los comandos `mda` se ejecutan **desde esta carpeta**:

    mda build .      # compila a .mda/build sin desplegar
    mda dev          # servidor local de LangGraph
    mda deploy .     # despliega en LangSmith Cloud (beta)
    mda delete .     # borra el despliegue (irreversible)
"""


# =============================================================================
# 2. UTILIDADES
# =============================================================================
def escribir(ruta: Path, texto: str, ejecutable: bool = False) -> None:
    """Escribe un archivo de texto en UTF-8 creando las carpetas necesarias.

    Args:
        ruta: Archivo de destino.
        texto: Contenido.
        ejecutable: Si es ``True``, marca el archivo como ejecutable (en Windows no hace nada útil).
    """
    ruta.parent.mkdir(parents=True, exist_ok=True)
    ruta.write_text(texto, encoding="utf-8", newline="\n")
    if ejecutable:
        ruta.chmod(0o755)


def crear_proyecto(carpeta: Path, con_slack: bool = True) -> List[Path]:
    """Genera la carpeta del proyecto MDA del laboratorio.

    No borra nada: si la carpeta ya existe, sobrescribe solo los archivos que genera.

    Args:
        carpeta: Carpeta del proyecto.
        con_slack: Si es ``True``, incluye ``channels/slack.py``.

    Returns:
        Las rutas de los archivos escritos.
    """
    archivos = {
        "agent.py": AGENT_PY % {"nombre": NOMBRE_AGENTE, "modelo": MODELO},
        "instructions.md": INSTRUCTIONS_MD,
        "skills/qbr-report/SKILL.md": SKILL_QBR_MD,
        "sandbox/__init__.py": SANDBOX_INIT_PY,
        "sandbox/setup.sh": SETUP_SH,
        "identity.py": IDENTITY_PY,
        "pyproject.toml": PYPROJECT_TOML % {"version": VERSION_MDA},
        ".env.example": ENV_EXAMPLE,
        ".gitignore": GITIGNORE,
        "README.md": README_MD,
    }
    if con_slack:
        archivos["channels/slack.py"] = SLACK_PY
    escritos = []
    for relativa, texto in archivos.items():
        ruta = carpeta / relativa
        escribir(ruta, texto, ejecutable=relativa.endswith(".sh"))
        escritos.append(ruta)
    return escritos


def localizar_mda() -> Optional[str]:
    """Busca el ejecutable ``mda`` junto al Python actual y, si no, en el ``PATH``.

    Returns:
        La ruta del ejecutable, o ``None`` si no está instalado.
    """
    junto_a_python = Path(sys.executable).parent / ("mda.exe" if os.name == "nt" else "mda")
    if junto_a_python.exists():
        return str(junto_a_python)
    return shutil.which("mda")


def entorno_sin_bytecode() -> Dict[str, str]:
    """Copia del entorno que evita crear ``__pycache__`` en los subprocesos."""
    entorno = dict(os.environ)
    entorno["PYTHONDONTWRITEBYTECODE"] = "1"
    return entorno


def puerto_libre() -> int:
    """Devuelve un puerto TCP libre en ``127.0.0.1``."""
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def preparar_carpeta(carpeta: Path) -> Path:
    """Crea el proyecto si todavía no existe y devuelve su carpeta."""
    if not (carpeta / "agent.py").exists():
        crear_proyecto(carpeta)
    return carpeta


# =============================================================================
# 3. DEMOS
# =============================================================================
def demo_crear(carpeta: Path, sin_slack: bool = False, **_: object) -> None:
    """Lección 2 · Genera el layout del proyecto y lo enseña."""
    print("=" * 70)
    print("📁 Proyecto MDA: layout de archivos (Lección 2)")
    escritos = crear_proyecto(carpeta, con_slack=not sin_slack)
    for ruta in sorted(escritos):
        print(f"  ✔ {ruta.relative_to(carpeta)}")
    print(f"\nCarpeta: {carpeta}")
    print("Convención: cada pieza es un archivo con nombre conocido; `mda deploy` los descubre solo.")
    print("Cambia en vivo (Context Hub): instructions.md y skills/.  Requieren `mda deploy .`: agent.py y sandbox/.")


def demo_comparar(carpeta: Path, **_: object) -> None:
    """Lección 1 · ``define_deep_agent`` frente a ``create_deep_agent``."""
    print("=" * 70)
    print("🔀 define_deep_agent frente a create_deep_agent (Lección 1)")
    try:
        from deepagents import create_deep_agent
        from managed_deepagents import define_deep_agent
    except ImportError as error:
        print(f"⏭️  Omitida: falta un paquete ({error}). Instala deepagents y managed-deepagents.")
        return
    abiertos = set(inspect.signature(create_deep_agent).parameters)
    gestionados = set(inspect.signature(define_deep_agent).parameters)
    print(f"  Solo en create_deep_agent : {sorted(abiertos - gestionados)}")
    print(f"  Solo en define_deep_agent : {sorted(gestionados - abiertos)}")
    definicion = define_deep_agent(name=NOMBRE_AGENTE, model=MODELO)
    print(f"  define_deep_agent devuelve: {type(definicion).__name__} (una definición, no un agente ejecutable)")
    try:
        define_deep_agent(name=NOMBRE_AGENTE, skills=["/skills"])
    except TypeError as error:
        print(f"  Con skills=[...] falla    : {error}")


def demo_compilar(carpeta: Path, **_: object) -> None:
    """Lección 2 · ``mda build``: compila el proyecto sin desplegarlo."""
    print("=" * 70)
    print("🛠️  mda build: compilar sin desplegar")
    mda = localizar_mda()
    if mda is None:
        print("⏭️  Omitida: no encuentro el comando `mda` (pip install managed-deepagents==" + VERSION_MDA + ").")
        return
    preparar_carpeta(carpeta)
    destino = Path(tempfile.mkdtemp(prefix="mda-build-"))
    try:
        proceso = subprocess.run(
            [mda, "build", str(carpeta), "--out", str(destino)],
            cwd=carpeta, env=entorno_sin_bytecode(), capture_output=True, text=True, timeout=180,
        )
        if proceso.returncode != 0:
            print("❌ mda build falló:\n" + (proceso.stdout + proceso.stderr)[-1500:])
            return
        configuracion = json.loads((destino / "langgraph.json").read_text(encoding="utf-8"))
        print("  graphs (id → módulo)      :", configuracion["graphs"])
        print("  entra en el build (skills):", sorted(p.name for p in (destino / "skills").iterdir()))
        print("  canales en el build       :", sorted(p.name for p in (destino / "channels").iterdir()
                                                    if p.suffix == ".py") if (destino / "channels").exists() else [])
        print("✅ Compilado. No se ha subido nada a LangSmith.")
    finally:
        shutil.rmtree(destino, ignore_errors=True)


def esperar_servidor(url: str, segundos: int = 90) -> bool:
    """Espera a que ``GET <url>/ok`` responda 200.

    Args:
        url: URL base del servidor.
        segundos: Tiempo máximo de espera.

    Returns:
        ``True`` si el servidor respondió a tiempo.
    """
    limite = time.time() + segundos
    while time.time() < limite:
        try:
            with urllib.request.urlopen(f"{url}/ok", timeout=2) as respuesta:
                if respuesta.status == 200:
                    return True
        except Exception:
            time.sleep(1)
    return False


def demo_local(carpeta: Path, **_: object) -> None:
    """Lección 1 · ``mda dev``: servidor local de LangGraph con el proyecto."""
    print("=" * 70)
    print("🖥️  mda dev: servidor local")
    mda = localizar_mda()
    if mda is None:
        print("⏭️  Omitida: no encuentro el comando `mda` (pip install managed-deepagents==" + VERSION_MDA + ").")
        return
    preparar_carpeta(carpeta)
    temporal: Optional[Path] = None
    if not os.environ.get("LANGSMITH_API_KEY") and not (carpeta / ".env").exists():
        # Con sandbox/setup.sh, `mda dev` necesita LANGSMITH_API_KEY para hornear el snapshot.
        # Sin clave probamos una copia temporal SIN sandbox/ (borrar esa carpeta desactiva el sandbox).
        temporal = Path(tempfile.mkdtemp(prefix="mda-dev-")) / carpeta.name
        shutil.copytree(carpeta, temporal, ignore=shutil.ignore_patterns("sandbox", ".mda", "__pycache__"))
        print("ℹ️  Sin LANGSMITH_API_KEY: pruebo una copia temporal sin sandbox/ (con él, mda dev exige la clave).")
        trabajo = temporal
    else:
        trabajo = carpeta
    puerto = puerto_libre()
    url = f"http://127.0.0.1:{puerto}"
    proceso = subprocess.Popen(
        [mda, "dev", "--no-browser", "--no-reload", "--port", str(puerto)],
        cwd=trabajo, env=entorno_sin_bytecode(),
        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=(os.name != "nt"),
    )
    try:
        if not esperar_servidor(url):
            print("❌ El servidor no respondió a tiempo (ejecuta `mda dev` a mano para ver el motivo).")
            return
        peticion = urllib.request.Request(
            f"{url}/assistants/search", data=b"{}", headers={"content-type": "application/json"}
        )
        with urllib.request.urlopen(peticion, timeout=10) as respuesta:
            asistentes = json.loads(respuesta.read().decode("utf-8"))
        print(f"✅ Servidor local en {url}")
        print("  assistants:", [(a["graph_id"], a["name"]) for a in asistentes])
        print("  (el graph_id es el `name` del agente; para chatear hace falta la clave del modelo)")
    finally:
        if os.name == "nt":
            proceso.terminate()
        else:
            os.killpg(proceso.pid, signal.SIGTERM)
        try:
            proceso.wait(timeout=15)
        except subprocess.TimeoutExpired:
            proceso.kill()
        if temporal is not None:
            shutil.rmtree(temporal.parent, ignore_errors=True)


def demo_desplegar(carpeta: Path, confirmar: bool = False, **_: object) -> None:
    """Laboratorio · ``mda deploy`` (OPCIONAL, no probado al escribir la guía)."""
    print("=" * 70)
    print("🚀 mda deploy (opcional)")
    mda = localizar_mda()
    if mda is None:
        print("⏭️  Omitida: no encuentro el comando `mda`.")
        return
    preparar_carpeta(carpeta)
    if not (carpeta / ".env").exists():
        print(f"⏭️  Omitida: copia {carpeta / '.env.example'} a {carpeta / '.env'} y rellena las claves.")
        return
    if not confirmar:
        print("⏭️  Omitida: despliega de verdad en LangSmith Cloud (beta). Repite con --confirmar si lo quieres.")
        return
    nombre = os.environ.get("M6_NOMBRE_DESPLIEGUE", NOMBRE_AGENTE)
    comando = [mda, "deploy", str(carpeta), "--name", nombre, "--deployment-type", "dev", "--no-wait"]
    print("Ejecutando:", " ".join(comando), "\n(si pregunta por Slack, Enter lo omite)")
    subprocess.run(comando, cwd=carpeta, env=entorno_sin_bytecode())


def demo_borrar(carpeta: Path, confirmar: bool = False, **_: object) -> None:
    """Laboratorio · ``mda delete`` (OPCIONAL, irreversible, no probado)."""
    print("=" * 70)
    print("🧹 mda delete (opcional, irreversible)")
    mda = localizar_mda()
    if mda is None or not (carpeta / "agent.py").exists():
        print("⏭️  Omitida: no hay `mda` o no existe el proyecto.")
        return
    if not confirmar:
        print("⏭️  Omitida: borra despliegue, traza, Context Hub y sandboxes. Repite con --confirmar.")
        return
    nombre = os.environ.get("M6_NOMBRE_DESPLIEGUE", NOMBRE_AGENTE)
    print("El nombre queda reservado ~1 semana (HTTP 409 si lo redespliegas): usa --name distinto.")
    subprocess.run([mda, "delete", str(carpeta), "--name", nombre], cwd=carpeta, env=entorno_sin_bytecode())


# =============================================================================
# 4. PUNTO DE ENTRADA
# =============================================================================
DEMOS: Dict[str, Callable[..., None]] = {
    "crear": demo_crear,
    "comparar": demo_comparar,
    "compilar": demo_compilar,
    "local": demo_local,
    "desplegar": demo_desplegar,
    "borrar": demo_borrar,
}
POR_DEFECTO = ["crear", "comparar", "compilar", "local"]


def main(argumentos: Optional[List[str]] = None) -> None:
    """Ejecuta las demos pedidas por línea de comandos (sin argumentos: las no destructivas)."""
    argumentos = list(sys.argv[1:] if argumentos is None else argumentos)
    carpeta = CARPETA_POR_DEFECTO
    if "--carpeta" in argumentos:
        posicion = argumentos.index("--carpeta")
        carpeta = Path(argumentos[posicion + 1]).expanduser().resolve()
        del argumentos[posicion:posicion + 2]
    confirmar = "--confirmar" in argumentos
    nombres = [a for a in argumentos if not a.startswith("--")]
    if not nombres or "todo" in nombres:
        nombres = list(POR_DEFECTO)
    desconocidas = [n for n in nombres if n not in DEMOS]
    if desconocidas:
        print(f"Demos desconocidas: {desconocidas}. Disponibles: {', '.join(DEMOS)}")
        sys.exit(2)
    for nombre in nombres:
        DEMOS[nombre](carpeta, confirmar=confirmar, sin_slack="--sin-slack" in argumentos)


if __name__ == "__main__":
    main()

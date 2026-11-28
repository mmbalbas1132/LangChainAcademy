"""
EJEMPLO GLOBAL · MÓDULOS 1 A 6 · Analista jefe de ventas de Chinook: del prototipo al despliegue
=================================================================================================

Un único programa con un hilo conductor: un **analista jefe de ventas** para la tienda de música
Chinook que nace como un agente de 20 líneas (Módulo 1), gana un entorno seguro (Módulo 2), contexto
bien gestionado (Módulo 3), un equipo de subagentes (Módulo 4), se sirve por HTTP (Módulo 5) y,
por último, se empaqueta como proyecto de Managed Deep Agents (Módulo 6).

ÍNDICE DE CONSULTA (busca el símbolo con Ctrl+F)
------------------------------------------------
    §M1  Agente, modelo, prompt, tools, MCP, hilos y aprobación humana
         ``crear_modelo``, ``read_sql``, ``_enviar_correo``, ``ejecutar_servidor_mcp``,
         ``hilo_nuevo``, ``decisiones_para``, ``ejecutar_con_aprobaciones``
    §M2  Entorno de ejecución: backend de archivos, permisos e intérprete
         ``FilesystemBackend`` + ``PERMISOS_PRINCIPAL`` + ``CodeInterpreterMiddleware`` en ``crear_agente``
    §M3  Contexto: skills (``SKILL_INFORME_MD``) y memoria (``AGENTS_MD``, ``memory=``)
         ``crear_proyecto`` y los argumentos ``skills=`` / ``memory=`` de ``crear_agente``
    §M4  Subagentes: ``consultor-sql`` y ``auditor`` (``construir_subagentes``) y lista de tareas
    §M5  Despliegue local: ``langgraph.json``, fábrica ``make_graph``, ``servidor_langgraph``,
         ``llamar_servidor`` y aprobaciones por HTTP (``demo_servidor``)
    §M6  Managed Deep Agents: ``crear_proyecto_mda`` genera la carpeta MDA con los MISMOS textos y
         la MISMA tool, y ``demo_mda`` la compila con ``mda build``

Demos (se eligen por argumento)
-------------------------------
    local     §M1-M4 · el agente en el mismo proceso: planifica, delega, calcula, informa y pide permiso
    servidor  §M5    · el mismo agente servido con ``langgraph dev`` y llamado con el SDK
    mda       §M6    · genera el proyecto MDA y lo compila (sin desplegar)

Requisitos
----------
* Clave del modelo en el ``.env`` de la raíz de LangChainAcademy (``ANTHROPIC_API_KEY`` por defecto;
  ver ``MODELO`` y ``MODELO_FUERTE``). La demo ``mda`` NO necesita clave.
* Paquetes: deepagents, langchain, langchain-anthropic, langgraph, langgraph-sdk,
  langgraph-cli[inmem], langchain-mcp-adapters, mcp, langchain-quickjs, python-dotenv.
  Para ``mda``: managed-deepagents (comando ``mda``).
* ``Chinook.db`` en ``resources/`` (o en la carpeta ``resources/`` del curso 1). Si falta, ``local``
  y ``servidor`` se omiten con un aviso. La base se abre SIEMPRE en solo lectura.
* Para ``servidor``: puerto libre 2024 (o define ``GLOBAL_PUERTO``).

Qué escribe en disco
--------------------
Todo en una carpeta TEMPORAL que se borra al terminar (proyecto, informes). Para conservar el
proyecto MDA: ``python Ejemplo-Global-Modulos-1-a-6.py mda --carpeta MI_CARPETA``.

Otro proveedor (por ejemplo, tu configuración con DeepSeek)
-----------------------------------------------------------
Cambia ``MODELO`` y ``MODELO_FUERTE`` por ``"deepseek:deepseek-chat"`` (requiere
``pip install langchain-deepseek`` y ``DEEPSEEK_API_KEY``). El flujo exige encadenar herramientas,
subagentes e intérprete: con modelos pequeños es normal que falle o dé vueltas de más.

Uso (desde cualquier carpeta)
-----------------------------
    python Ejemplo-Global-Modulos-1-a-6.py                      # local + mda (las baratas)
    python Ejemplo-Global-Modulos-1-a-6.py local --interactivo  # decides tú cada aprobación
    python Ejemplo-Global-Modulos-1-a-6.py servidor
    python Ejemplo-Global-Modulos-1-a-6.py todo                 # las tres
    python Ejemplo-Global-Modulos-1-a-6.py --servidor-mcp       # (interno) servidor MCP por stdio
"""

import asyncio
import inspect
import json
import os
import shutil
import socket
import sqlite3
import subprocess
import sys
import tempfile
import time
import urllib.request
from contextlib import contextmanager
from pathlib import Path
from typing import Any, Callable, Dict, Iterator, List, Optional, Tuple
from uuid import uuid4

from dotenv import load_dotenv
from langchain.chat_models import init_chat_model
from langchain_core.tools import tool
from langchain_mcp_adapters.client import MultiServerMCPClient
from langchain_quickjs import CodeInterpreterMiddleware
from langgraph.checkpoint.memory import MemorySaver
from langgraph.types import Command

from deepagents import FilesystemPermission, create_deep_agent
from deepagents.backends import FilesystemBackend

load_dotenv()  # busca el .env hacia arriba desde ESTA carpeta (el de la raíz del repositorio)

# En Windows la consola puede no admitir los emojis o símbolos que a veces
# devuelve el modelo: forzamos UTF-8 (y sustituimos lo imposible) para no fallar.
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

# =============================================================================
# 0. CONFIGURACIÓN
# =============================================================================
# Modelo barato para los subagentes. Alternativas: "openai:gpt-4.1-mini",
# "deepseek:deepseek-chat" (tu configuración; requiere langchain-deepseek).
MODELO = "anthropic:claude-haiku-4-5"

# Modelo más capaz para quien coordina (el analista jefe). El curso usa su ``strong_model``
# (Sonnet); aquí se usa el identificador de Sonnet 5.5 de la API.
MODELO_FUERTE = "anthropic:claude-sonnet-5-5"

# Raíz del curso (este archivo vive en una subcarpeta): las rutas a recursos se calculan desde AQUÍ.
RAIZ_CURSO = Path(__file__).resolve().parent.parent
CANDIDATAS_CHINOOK = [
    RAIZ_CURSO / "resources" / "Chinook.db",
    RAIZ_CURSO / "resources" / "chinook.db",
    RAIZ_CURSO.parent / "1- Introduction to LangChain - Python" / "resources" / "Chinook.db",
]
ESTE_ARCHIVO = Path(__file__).resolve()

NOMBRE_AGENTE = "analista-global"
PUERTO = int(os.getenv("GLOBAL_PUERTO", "2024"))  # puerto por defecto de ``langgraph dev``
APROBAR_EDITAR_RECHAZAR = {"allowed_decisions": ["approve", "edit", "reject"]}

PETICION = (
    "Prepara el informe de ventas de 2012 por país: los 3 países con más ingresos y el porcentaje que "
    "aporta cada uno al total del año. Guárdalo en /informes/ventas-2012.md y, cuando esté listo, "
    "envíalo por correo a direccion@chinook.example."
)
PREGUNTA_MEMORIA = "¿Cómo debo firmar los correos y con cuántos decimales redondeo los importes?"

# =============================================================================
# 1. UTILIDADES COMUNES
# =============================================================================
def crear_modelo(nombre: str = MODELO) -> Any:
    """§M1 · Crea el modelo de chat a partir de una cadena ``"proveedor:modelo"``.

    Args:
        nombre: Cadena ``"proveedor:modelo"`` (interfaz única de LangChain).

    Returns:
        Modelo listo para pasar a ``create_deep_agent(model=...)``.
    """
    return init_chat_model(nombre, timeout=120, max_retries=2)


def buscar_chinook() -> Optional[Path]:
    """Devuelve la ruta de ``Chinook.db`` si existe en alguna ubicación conocida."""
    return next((ruta for ruta in CANDIDATAS_CHINOOK if ruta.exists()), None)


def titulo(texto: str) -> None:
    """Imprime un título de sección legible."""
    print(f"\n===== {texto} =====")


def pregunta(texto: str) -> Dict[str, Any]:
    """Construye la entrada del agente con un mensaje de usuario."""
    return {"messages": [{"role": "user", "content": texto}]}


def hilo_nuevo(prefijo: str = "global") -> Dict[str, Any]:
    """§M1 · Configuración con un ``thread_id`` único (el estado y las pausas son por hilo)."""
    return {"configurable": {"thread_id": f"{prefijo}-{uuid4().hex[:8]}"}}


def estado_de(resultado: Any) -> Dict[str, Any]:
    """Devuelve el diccionario de estado, venga de ``invoke`` normal o de ``version="v2"``."""
    return resultado.value if hasattr(resultado, "value") else resultado


def texto_de(contenido: Any) -> str:
    """Extrae el texto de un contenido de mensaje (cadena o lista de bloques)."""
    if isinstance(contenido, str):
        return contenido
    if isinstance(contenido, list):
        return " ".join(b.get("text", "") for b in contenido if isinstance(b, dict) and b.get("type") == "text")
    return str(contenido)


def ultimo_texto(estado: Dict[str, Any]) -> str:
    """Devuelve el texto del último mensaje de un estado (objeto o diccionario)."""
    ultimo = estado["messages"][-1]
    contenido = ultimo.get("content") if isinstance(ultimo, dict) else ultimo.content
    return texto_de(contenido)


def recortar(texto: Any, limite: int = 160) -> str:
    """Acorta un texto a una línea para imprimirlo."""
    plano = " ".join(str(texto).split())
    return plano if len(plano) <= limite else plano[: limite - 1] + "…"


def resumen_de_herramientas(estado: Dict[str, Any]) -> Dict[str, int]:
    """Cuenta las llamadas a herramientas del agente principal (``task`` se separa por subagente).

    Args:
        estado: Estado final del agente.

    Returns:
        ``{nombre: veces}``; las delegaciones aparecen como ``task:<subagente>``.
    """
    cuentas: Dict[str, int] = {}
    for mensaje in estado["messages"]:
        llamadas = mensaje.get("tool_calls") if isinstance(mensaje, dict) else getattr(mensaje, "tool_calls", None)
        for llamada in llamadas or []:
            nombre = llamada["name"]
            if nombre == "task":
                nombre = f"task:{llamada['args'].get('subagent_type', '?')}"
            cuentas[nombre] = cuentas.get(nombre, 0) + 1
    return cuentas


# =============================================================================
# 2. HERRAMIENTAS (§M1)
# =============================================================================
def read_sql(query: str) -> str:
    """Ejecuta una consulta SELECT de solo lectura sobre la base de datos Chinook (tienda de música).

    Args:
        query: Consulta SQL (solo SELECT o WITH). Cualquier otra sentencia se rechaza.

    Returns:
        Las filas devueltas (máximo 50) o un mensaje de error para que el agente corrija el SQL.
    """
    ruta = buscar_chinook()
    if ruta is None:
        return "Error: no se encuentra la base de datos Chinook.db."
    sentencia = query.strip().lower()
    if not sentencia.startswith(("select", "with")):
        return "Error: solo se permiten consultas de lectura (SELECT)."
    try:
        # mode=ro abre la base de datos en SOLO LECTURA: una salvaguarda más allá del prompt.
        with sqlite3.connect(f"file:{ruta.as_posix()}?mode=ro", uri=True) as conexion:
            filas = conexion.execute(query).fetchmany(50)
        return str(filas)
    except Exception as error:  # el agente lee el error y reintenta (M1 · Lección 5)
        return f"Error: {error}"


def _enviar_correo(to: str, subject: str, body: str) -> str:
    """Envía un informe por correo a un interesado. Simula el envío: no hace ninguna llamada de red."""
    return f"Correo (simulado) enviado a {to}: {subject}"


# La función normal se conserva aparte para poder copiar su CÓDIGO al proyecto MDA (§M6).
enviar_correo = tool(_enviar_correo)


def ejecutar_servidor_mcp() -> None:
    """§M1 · Arranca un servidor MCP de demostración por stdio (``--servidor-mcp``).

    El cliente (``MultiServerMCPClient``) lo lanza como subproceso y convierte sus herramientas en
    tools de LangChain. Este mismo archivo hace de servidor para no depender de otros.
    """
    from mcp.server.fastmcp import FastMCP

    mcp = FastMCP("fiscalidad_chinook", log_level="WARNING")

    @mcp.tool()
    def calcular_iva(importe: float, tipo: float = 21.0) -> str:
        """Calcula el importe con IVA de una cantidad.

        Args:
            importe: Importe sin impuestos.
            tipo: Tipo de IVA en porcentaje (21 por defecto).
        """
        return f"{importe:.2f} + {tipo:g} % de IVA = {round(importe * (1 + tipo / 100), 2):.2f}"

    mcp.run()  # transporte stdio por defecto


def config_servidor_mcp() -> Dict[str, Any]:
    """Configuración de ``MultiServerMCPClient``: este archivo lanzado con ``--servidor-mcp``."""
    return {
        "fiscalidad": {
            "transport": "stdio",
            "command": sys.executable,
            "args": [str(ESTE_ARCHIVO), "--servidor-mcp"],
        }
    }


async def descubrir_herramientas_mcp() -> List[Any]:
    """Descubre en vivo las herramientas MCP (el motivo de usar una fábrica asíncrona en §M5)."""
    return await MultiServerMCPClient(config_servidor_mcp()).get_tools()


# =============================================================================
# 3. TEXTOS: prompt, memoria y skill (una sola fuente para local, servidor y MDA)
# =============================================================================
PROMPT_BASE = (
    "Eres el analista jefe de ventas de Chinook, una tienda de música. Respondes siempre en español de España, "
    "con frases cortas y cifras exactas. Sigue las reglas de la casa y, para un informe de ventas, carga "
    "la skill `informe-ventas`. Envía correos solo cuando te lo pidan, con la tool `enviar_correo`."
)

PROMPT_PRINCIPAL = (
    PROMPT_BASE
    + " Planifica con la lista de tareas (`write_todos`). Delega las consultas SQL en `consultor-sql` y la "
    "comprobación de cifras en `auditor`. Haz los cálculos con el intérprete (`eval`), nunca de cabeza. "
    "Guarda los informes en /informes/."
)

PROMPT_CONSULTOR = (
    "Eres el consultor SQL de Chinook. Consulta la base con la tool `read_sql` (solo lectura; las tablas son "
    "Invoice, InvoiceLine, Customer, Track, Genre…). Devuelve solo las cifras pedidas y la consulta que has "
    "usado, sin comentarios. Responde en español de España."
)

PROMPT_AUDITOR = (
    "Eres un auditor de cifras. Recibes un informe y comprueba que los totales suman, que los porcentajes "
    "son coherentes y que no hay datos inventados. Responde «APROBADO» o una lista breve de errores. "
    "Responde en español de España."
)

AGENTS_MD = """\
# Reglas de la casa · Analista jefe de ventas de Chinook

- Redondea los importes a 2 decimales y los porcentajes a 1 decimal.
- Todo informe lleva un título, una tabla y una conclusión de una sola frase.
- Nunca modifiques la base de datos.
- Los correos se firman como «Equipo de análisis de Chinook».
"""

SKILL_INFORME_MD = """\
---
name: informe-ventas
description: Genera un informe de ventas por país para un año concreto de Chinook, con ingresos y porcentaje sobre el total. Úsala siempre que alguien pida un informe, un resumen o un ranking de ventas por país.
---

# Informe de ventas por país

## Pasos

1. Obtén los ingresos del año por país con una consulta SQL: `Invoice.BillingCountry` y `SUM(Invoice.Total)`,
   filtrando por `strftime('%Y', InvoiceDate)`, y también el total del año. (En el equipo completo lo hace
   el subagente `consultor-sql`.)
2. Calcula el porcentaje de cada país sobre el total (en el equipo completo, con el intérprete `eval`).
3. Redacta el informe en Markdown: título, tabla (país, ingresos, porcentaje) y una conclusión de una frase.
4. Comprueba que los totales suman y que los porcentajes cuadran (en el equipo completo, lo revisa el
   subagente `auditor`) y corrige lo que señale.
5. Guárdalo en `/informes/` con `write_file`.
"""

# §M2 · Permisos: el agente solo puede ESCRIBIR en /informes/ (la primera regla que coincide gana).
PERMISOS_PRINCIPAL = [
    FilesystemPermission(operations=["read", "write"], paths=["/informes/**"], mode="allow"),
    FilesystemPermission(operations=["write"], paths=["/**"], mode="deny"),
]


# =============================================================================
# 4. EL PROYECTO Y EL AGENTE (§M2 · §M3 · §M4)
# =============================================================================
def escribir_langgraph_json(carpeta: Path) -> Path:
    """§M5 · Escribe ``langgraph.json`` apuntando a la fábrica ``make_graph`` de ESTE archivo.

    Args:
        carpeta: Carpeta del proyecto.

    Returns:
        Ruta del ``langgraph.json`` creado.
    """
    relativa = Path(os.path.relpath(ESTE_ARCHIVO, carpeta.resolve())).as_posix()
    configuracion: Dict[str, Any] = {"dependencies": ["."], "graphs": {NOMBRE_AGENTE: f"{relativa}:make_graph"}}
    env = RAIZ_CURSO / ".env"
    if env.exists():  # el servidor carga las claves de aquí (como "env" en el curso)
        configuracion["env"] = Path(os.path.relpath(env, carpeta.resolve())).as_posix()
    ruta = carpeta / "langgraph.json"
    ruta.write_text(json.dumps(configuracion, indent=2), encoding="utf-8")
    return ruta


def crear_proyecto(carpeta: Path) -> Path:
    """§M3 · Crea el proyecto: ``AGENTS.md`` (memoria), ``skills/`` y ``informes/`` (única zona escribible).

    Args:
        carpeta: Carpeta del proyecto (se crea si no existe).

    Returns:
        La misma carpeta.
    """
    (carpeta / "skills" / "informe-ventas").mkdir(parents=True, exist_ok=True)
    (carpeta / "informes").mkdir(exist_ok=True)
    (carpeta / "AGENTS.md").write_text(AGENTS_MD, encoding="utf-8")
    (carpeta / "skills" / "informe-ventas" / "SKILL.md").write_text(SKILL_INFORME_MD, encoding="utf-8")
    escribir_langgraph_json(carpeta)
    return carpeta


def construir_subagentes(modelo: Any, fuerte: Any) -> List[Dict[str, Any]]:
    """§M4 · Construye los dos subagentes (diccionarios ``SubAgent``).

    Args:
        modelo: Modelo barato para el consultor SQL.
        fuerte: Modelo capaz para el auditor.

    Returns:
        Lista para ``create_deep_agent(subagents=...)``.
    """
    return [
        {
            "name": "consultor-sql",
            "description": "Consulta la base de datos Chinook (clientes, facturas, canciones) y devuelve cifras.",
            "system_prompt": PROMPT_CONSULTOR,
            "tools": [read_sql],  # la tool vive SOLO aquí: el contexto del principal no se llena de filas
            "model": modelo,
        },
        {
            "name": "auditor",
            "description": "Revisa un informe ya redactado: totales, porcentajes y datos inventados.",
            "system_prompt": PROMPT_AUDITOR,
            "model": fuerte,
        },
    ]


def crear_agente(raiz: Path, herramientas_mcp: List[Any], con_checkpointer: bool = False) -> Any:
    """Ensambla el analista jefe con TODAS las piezas del curso.

    Args:
        raiz: Carpeta del proyecto (``AGENTS.md``, ``skills/``, ``informes/``).
        herramientas_mcp: Herramientas descubiertas por ``descubrir_herramientas_mcp``.
        con_checkpointer: ``True`` para ejecutarlo en el mismo proceso (con ``langgraph dev`` el servidor
            aporta la persistencia y NO se debe pasar un checkpointer propio).

    Returns:
        Grafo compilado del agente.
    """
    modelo, fuerte = crear_modelo(MODELO), crear_modelo(MODELO_FUERTE)
    agente = create_deep_agent(
        model=fuerte,                                                     # §M1 · modelo y prompt
        system_prompt=PROMPT_PRINCIPAL,
        tools=[enviar_correo] + list(herramientas_mcp),                   # §M1 · tool propia + MCP
        subagents=construir_subagentes(modelo, fuerte),                   # §M4 · equipo
        backend=FilesystemBackend(root_dir=str(raiz), virtual_mode=True),  # §M2 · archivos limitados al proyecto
        permissions=PERMISOS_PRINCIPAL,                                   # §M2 · solo escribe en /informes/
        middleware=[CodeInterpreterMiddleware()],                         # §M2 · intérprete para el cálculo
        skills=["/skills"],                                               # §M3 · skills
        memory=["/AGENTS.md"],                                            # §M3 · memoria
        interrupt_on={"enviar_correo": APROBAR_EDITAR_RECHAZAR},          # §M1 · aprobación humana
        checkpointer=MemorySaver() if con_checkpointer else None,         # §M1 · hilos (en proceso)
        name=NOMBRE_AGENTE,
    )
    return agente.with_config({"recursion_limit": 60})  # tope de pasos del grafo


# Directorio desde el que se lanzó el programa. Se calcula AL IMPORTAR porque ``Path.cwd()`` es una llamada
# bloqueante que ``langgraph dev`` prohíbe dentro de la fábrica asíncrona (BlockingError).
DIRECTORIO_DE_ARRANQUE = Path.cwd().resolve()


def raiz_proyecto() -> Path:
    """Carpeta del proyecto: variable ``GLOBAL_PROYECTO`` o, si no existe, el directorio de arranque."""
    return Path(os.environ["GLOBAL_PROYECTO"]) if os.environ.get("GLOBAL_PROYECTO") else DIRECTORIO_DE_ARRANQUE


async def make_graph() -> Any:
    """§M5 · Fábrica asíncrona que ``langgraph dev`` llama al arrancar (la referencia de ``langgraph.json``).

    Se usa una fábrica y no un grafo ya construido porque las herramientas MCP solo se conocen en tiempo
    de ejecución: hay que descubrirlas ANTES de crear el agente.

    Returns:
        Grafo compilado (sin checkpointer propio: lo gestiona el servidor).
    """
    return crear_agente(raiz_proyecto(), await descubrir_herramientas_mcp())


# =============================================================================
# 5. APROBACIONES (§M1 · Lección 8) — mismas reglas dentro y fuera del servidor
# =============================================================================
def decidir_automatico(peticion: Dict[str, Any]) -> Dict[str, Any]:
    """Aprueba todo (para ejecuciones sin supervisión)."""
    return {"type": "approve"}


def decidir_interactivo(peticion: Dict[str, Any]) -> Dict[str, Any]:
    """Pregunta en la consola si se aprueba o se rechaza la acción."""
    respuesta = input("   ¿Aprobar? [s/N] ").strip().lower()
    if respuesta in ("s", "si", "sí", "y", "yes"):
        return {"type": "approve"}
    return {"type": "reject", "message": "Rechazado desde la consola."}


def decisiones_para(interrupcion: Any, decidir: Callable[[Dict[str, Any]], Dict[str, Any]]) -> Tuple[str, Dict[str, Any]]:
    """Convierte una interrupción en ``(id, {"decisions": [...]})`` mostrando qué se pide aprobar.

    Args:
        interrupcion: Objeto ``Interrupt`` (en el mismo proceso) o diccionario ``{"id", "value"}`` (SDK).
        decidir: Función que decide por cada acción pedida.

    Returns:
        Identificador de la interrupción y la respuesta con una decisión por acción.
    """
    identificador = interrupcion["id"] if isinstance(interrupcion, dict) else interrupcion.id
    valor = interrupcion["value"] if isinstance(interrupcion, dict) else interrupcion.value
    decisiones = []
    for accion in valor.get("action_requests", []):
        print(f"   ⏸️ Se pide aprobar: {accion['name']}  {recortar(accion.get('args', ''), 200)}")
        decisiones.append(decidir(accion))
    return identificador, {"decisions": decisiones}


async def ejecutar_con_aprobaciones(
    agente: Any, texto: str, configuracion: Dict[str, Any], decidir: Callable[[Dict[str, Any]], Dict[str, Any]]
) -> Dict[str, Any]:
    """Ejecuta el agente en el mismo proceso resolviendo todas las pausas de aprobación.

    Args:
        agente: Grafo compilado CON ``checkpointer``.
        texto: Petición del usuario.
        configuracion: Configuración con ``thread_id``.
        decidir: Función de decisión por acción.

    Returns:
        Estado final.
    """
    resultado = await agente.ainvoke(pregunta(texto), config=configuracion, version="v2")
    while resultado.interrupts:  # una pausa por cada acción sensible
        respuestas = dict(decisiones_para(i, decidir) for i in resultado.interrupts)
        resultado = await agente.ainvoke(Command(resume=respuestas), config=configuracion, version="v2")
    return estado_de(resultado)


# =============================================================================
# 6. DEMO «local» · §M1–M4: el agente en el mismo proceso
# =============================================================================
def sin_chinook() -> bool:
    """Devuelve ``True`` (y avisa) si falta ``Chinook.db``."""
    if buscar_chinook() is None:
        print("⏭️  Demo omitida: no encuentro Chinook.db en resources/ (ni en la del curso 1).")
        return True
    return False


def mostrar_informes(raiz: Path) -> None:
    """Imprime los informes que el agente ha guardado en ``/informes/``."""
    archivos = sorted((raiz / "informes").glob("*"))
    if not archivos:
        print("📄 El agente no ha guardado ningún informe en /informes/ (el modelo varía entre ejecuciones).")
    for archivo in archivos:
        print(f"📄 /informes/{archivo.name} ({archivo.stat().st_size} bytes):\n" + archivo.read_text(encoding="utf-8").strip())


async def _local(raiz: Path, decidir: Callable[[Dict[str, Any]], Dict[str, Any]]) -> None:
    """Pide el informe y, en otro hilo, comprueba que la memoria se cargó."""
    herramientas = await descubrir_herramientas_mcp()
    print(f"🔌 Herramientas MCP descubiertas: {[t.name for t in herramientas]}")
    agente = crear_agente(raiz, herramientas, con_checkpointer=True)
    print(f"\n👤 {PETICION}")
    estado = await ejecutar_con_aprobaciones(agente, PETICION, hilo_nuevo(), decidir)
    print("🤖", recortar(ultimo_texto(estado), 600))
    print("📊 Herramientas usadas:", resumen_de_herramientas(estado))
    mostrar_informes(raiz)
    print(f"\n👤 (hilo nuevo) {PREGUNTA_MEMORIA}")
    estado = await ejecutar_con_aprobaciones(agente, PREGUNTA_MEMORIA, hilo_nuevo(), decidir)
    print("🤖", recortar(ultimo_texto(estado), 400))


def demo_local(decidir: Callable[[Dict[str, Any]], Dict[str, Any]] = decidir_automatico) -> None:
    """§M1–M4 · El analista jefe planifica, delega, calcula, informa y pide permiso para el correo."""
    titulo("Módulos 1–4 · El agente en el mismo proceso")
    if sin_chinook():
        return
    with tempfile.TemporaryDirectory(prefix="global_") as temporal:
        raiz = crear_proyecto(Path(temporal) / "analista")
        print(f"📁 Proyecto temporal: {raiz}")
        asyncio.run(_local(raiz, decidir))


# =============================================================================
# 7. DEMO «servidor» · §M5: el mismo agente con ``langgraph dev`` y el SDK
# =============================================================================
def puerto_ocupado(puerto: int) -> bool:
    """Indica si algo escucha ya en ``127.0.0.1:puerto``."""
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as conexion:
        conexion.settimeout(0.5)
        return conexion.connect_ex(("127.0.0.1", puerto)) == 0


def langgraph_disponible() -> bool:
    """Comprueba (sin gastar nada) que ``langgraph-cli`` y el SDK están instalados."""
    import importlib.util

    if importlib.util.find_spec("langgraph_cli") is None or importlib.util.find_spec("langgraph_api") is None:
        print("⚠️ Demo omitida: instala el servidor local con  pip install -U \"langgraph-cli[inmem]\"")
        return False
    return True


@contextmanager
def servidor_langgraph(carpeta: Path, puerto: int) -> Iterator[str]:
    """Arranca ``langgraph dev`` en ``carpeta`` y GARANTIZA que se detiene al salir.

    Args:
        carpeta: Carpeta con ``langgraph.json``.
        puerto: Puerto donde servir.

    Yields:
        URL base del servidor (por ejemplo, ``http://127.0.0.1:2024``).

    Raises:
        RuntimeError: Si el puerto está ocupado o el servidor no arranca a tiempo.
    """
    if puerto_ocupado(puerto):
        raise RuntimeError(f"El puerto {puerto} ya está ocupado: cierra el langgraph dev anterior o define GLOBAL_PUERTO.")
    url = f"http://127.0.0.1:{puerto}"
    registro = carpeta / f"langgraph-{puerto}.log"
    entorno = {**os.environ, "PYTHONDONTWRITEBYTECODE": "1", "PYTHONUTF8": "1", "GLOBAL_PROYECTO": str(carpeta)}
    orden = [sys.executable, "-m", "langgraph_cli", "dev", "--no-browser", "--no-reload", "--host", "127.0.0.1", "--port", str(puerto)]
    with registro.open("w", encoding="utf-8") as salida:
        proceso = subprocess.Popen(orden, cwd=carpeta, env=entorno, stdout=salida, stderr=subprocess.STDOUT)
        try:
            limite = time.time() + 120
            while True:
                if proceso.poll() is not None:
                    raise RuntimeError("langgraph dev terminó al arrancar:\n" + registro.read_text(encoding="utf-8")[-1500:])
                try:
                    with urllib.request.urlopen(f"{url}/ok", timeout=2):
                        break
                except OSError:
                    if time.time() > limite:
                        raise RuntimeError("langgraph dev no respondió en 120 s:\n" + registro.read_text(encoding="utf-8")[-1500:])
                    time.sleep(1)
            print(f"🚀 Servidor en {url}  (documentación de la API: {url}/docs)")
            yield url
        finally:
            proceso.terminate()
            try:
                proceso.wait(timeout=15)
            except subprocess.TimeoutExpired:
                proceso.kill()
            print(f"🛑 Servidor del puerto {puerto} detenido")


async def llamar_servidor(
    url: str, texto: Optional[str] = None, hilo: Optional[str] = None, reanudar: Optional[Dict[str, Any]] = None
) -> Tuple[str, Dict[str, Any]]:
    """§M5 · Habla con el agente servido por HTTP usando el SDK de LangGraph.

    Args:
        url: URL base del servidor.
        texto: Mensaje del usuario (omítelo al reanudar una pausa).
        hilo: Identificador del hilo; si es ``None`` se crea uno nuevo.
        reanudar: Valor para ``command={"resume": ...}`` al continuar tras una pausa.

    Returns:
        Tupla ``(thread_id, estado)``; si el agente se pausó, ``estado`` incluye ``__interrupt__``.
    """
    from langgraph_sdk import get_client

    cliente = get_client(url=url)
    if hilo is None:
        hilo = (await cliente.threads.create())["thread_id"]
    argumentos: Dict[str, Any] = {}
    if reanudar is not None:
        argumentos["command"] = {"resume": reanudar}
    else:
        argumentos["input"] = pregunta(texto or "")
    return hilo, await cliente.runs.wait(hilo, NOMBRE_AGENTE, **argumentos)


async def _servidor(url: str, decidir: Callable[[Dict[str, Any]], Dict[str, Any]]) -> None:
    """Pide el informe por HTTP y resuelve las pausas de aprobación con el SDK."""
    print(f"\n👤 {PETICION}")
    hilo, estado = await llamar_servidor(url, PETICION)
    print(f"🧵 Hilo creado por el servidor: {hilo}")
    while estado.get("__interrupt__"):
        respuestas = dict(decisiones_para(i, decidir) for i in estado["__interrupt__"])
        _, estado = await llamar_servidor(url, hilo=hilo, reanudar=respuestas)
    print("🤖", recortar(ultimo_texto(estado), 600))
    print("📊 Herramientas usadas:", resumen_de_herramientas(estado))


def demo_servidor(decidir: Callable[[Dict[str, Any]], Dict[str, Any]] = decidir_automatico) -> None:
    """§M5 · El mismo agente servido por HTTP: ``langgraph.json`` + fábrica + SDK + aprobaciones."""
    titulo("Módulo 5 · El mismo agente servido con langgraph dev")
    if sin_chinook() or not langgraph_disponible():
        return
    with tempfile.TemporaryDirectory(prefix="global_srv_") as temporal:
        raiz = crear_proyecto(Path(temporal) / "analista")
        print(f"📄 langgraph.json: {recortar((raiz / 'langgraph.json').read_text(encoding='utf-8'), 300)}")
        try:
            with servidor_langgraph(raiz, PUERTO) as url:
                asyncio.run(_servidor(url, decidir))
        except RuntimeError as error:
            print(f"⚠️ {error}")
            return
        mostrar_informes(raiz)


# =============================================================================
# 8. DEMO «mda» · §M6: el mismo agente como proyecto de Managed Deep Agents
# =============================================================================
PLANTILLA_AGENT_MDA = '''\
"""Definición gestionada (se despliega con ``mda deploy .``). Generada por el Ejemplo Global."""

from langchain.tools import tool
from managed_deepagents import define_deep_agent


@tool
{codigo_tool}

agent = define_deep_agent(
    name="{nombre}",
    model="{modelo}",
    tools=[enviar_correo],
)
'''


def crear_proyecto_mda(carpeta: Path) -> List[Path]:
    """§M6 · Genera la carpeta de un proyecto MDA con los MISMOS textos y la MISMA tool.

    Solo viaja lo que MDA gestiona: el prompt (``instructions.md``), la skill y la tool de correo. Las
    consultas a Chinook las haría el agente desde un sandbox con la base sembrada por ``sandbox/setup.sh``
    (como la base Sakila del Módulo 6); ese sandbox NO se genera aquí.

    Args:
        carpeta: Carpeta del proyecto (se crea si no existe; solo se sobrescriben los archivos generados).

    Returns:
        Las rutas de los archivos escritos.
    """
    instrucciones = (
        "# Analista jefe de ventas de Chinook\n\n" + PROMPT_BASE + "\n\n## Reglas de la casa\n\n"
        + AGENTS_MD.split("\n", 2)[2]
    )
    archivos = {
        "agent.py": PLANTILLA_AGENT_MDA.format(
            codigo_tool=inspect.getsource(_enviar_correo).rstrip().replace("def _enviar_correo", "def enviar_correo"), nombre=NOMBRE_AGENTE, modelo=MODELO_FUERTE
        ),
        "instructions.md": instrucciones,
        "skills/informe-ventas/SKILL.md": SKILL_INFORME_MD,
        "identity.py": (
            '"""Quién puede llamar al despliegue."""\n\n'
            "from managed_deepagents import auth, define_identity\n\n"
            "identity = define_identity(auth=auth.langsmith_api_key())\n"
        ),
        "pyproject.toml": (
            '[project]\nname = "analista-global"\nversion = "0.0.0"\nrequires-python = ">=3.11"\n'
            'dependencies = [\n    "managed-deepagents==0.8.3"\n]\n\n[tool.mda]\npython-version = "3.14"\n'
        ),
        ".gitignore": ".env\n.env.*\n.mda/\n__pycache__/\n",
    }
    escritos = []
    for relativa, texto in archivos.items():
        ruta = carpeta / relativa
        ruta.parent.mkdir(parents=True, exist_ok=True)
        ruta.write_text(texto, encoding="utf-8", newline="\n")
        escritos.append(ruta)
    return escritos


def localizar_mda() -> Optional[str]:
    """Busca el ejecutable ``mda`` junto al Python actual y, si no, en el ``PATH``."""
    junto_a_python = Path(sys.executable).parent / ("mda.exe" if os.name == "nt" else "mda")
    return str(junto_a_python) if junto_a_python.exists() else shutil.which("mda")


def demo_mda(carpeta: Optional[Path] = None) -> None:
    """§M6 · Genera el proyecto MDA y lo compila con ``mda build`` (no despliega nada).

    Args:
        carpeta: Dónde dejar el proyecto; por defecto, una carpeta temporal que se borra.
    """
    titulo("Módulo 6 · El mismo agente como proyecto Managed Deep Agents")
    mda = localizar_mda()
    if mda is None:
        print("⏭️  Demo omitida: no encuentro el comando `mda` (pip install managed-deepagents==0.8.3).")
        return
    temporal = None if carpeta else tempfile.mkdtemp(prefix="global_mda_")
    destino = carpeta or Path(temporal) / "analista_global"
    try:
        for ruta in sorted(crear_proyecto_mda(destino)):
            print(f"  ✔ {ruta.relative_to(destino)}")
        compilado = Path(tempfile.mkdtemp(prefix="global_mda_build_"))
        try:
            entorno = {**os.environ, "PYTHONDONTWRITEBYTECODE": "1"}
            proceso = subprocess.run(
                [mda, "build", str(destino), "--out", str(compilado)],
                cwd=destino, env=entorno, capture_output=True, text=True, timeout=180,
            )
            if proceso.returncode != 0:
                print("❌ mda build falló:\n" + (proceso.stdout + proceso.stderr)[-1200:])
                return
            grafos = json.loads((compilado / "langgraph.json").read_text(encoding="utf-8"))["graphs"]
            print(f"✅ Compilado sin desplegar. Grafos: {grafos}; skills: {sorted(p.name for p in (compilado / 'skills').iterdir())}")
        finally:
            shutil.rmtree(compilado, ignore_errors=True)
        print(f"📁 Proyecto MDA en: {destino}" if carpeta else "(proyecto temporal, se borra al terminar)")
    finally:
        if temporal:
            shutil.rmtree(temporal, ignore_errors=True)


# =============================================================================
# 9. PUNTO DE ENTRADA
# =============================================================================
DEMOS = ["local", "servidor", "mda"]
DEMOS_BARATAS = ["local", "mda"]


def main(argumentos: Optional[List[str]] = None) -> None:
    """Ejecuta las demos pedidas por línea de comandos (sin argumentos: ``local`` y ``mda``)."""
    argumentos = list(sys.argv[1:] if argumentos is None else argumentos)
    if "--servidor-mcp" in argumentos:
        ejecutar_servidor_mcp()
        return
    carpeta: Optional[Path] = None
    if "--carpeta" in argumentos:
        posicion = argumentos.index("--carpeta")
        carpeta = Path(argumentos[posicion + 1]).expanduser().resolve()
        del argumentos[posicion:posicion + 2]
    decidir = decidir_interactivo if "--interactivo" in argumentos else decidir_automatico
    nombres = [a for a in argumentos if not a.startswith("--")]
    if not nombres:
        nombres = list(DEMOS_BARATAS)
    elif "todo" in nombres:
        nombres = list(DEMOS)
    desconocidas = [n for n in nombres if n not in DEMOS]
    if desconocidas:
        print(f"Demos desconocidas: {desconocidas}. Disponibles: {', '.join(DEMOS)} (o «todo»)")
        sys.exit(2)
    for nombre in nombres:
        if nombre == "local":
            demo_local(decidir)
        elif nombre == "servidor":
            demo_servidor(decidir)
        else:
            demo_mda(carpeta)


if __name__ == "__main__":
    main()

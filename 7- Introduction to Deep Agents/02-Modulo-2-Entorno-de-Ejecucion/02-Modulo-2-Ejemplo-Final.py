"""
EJEMPLO FINAL DEL MÓDULO 2 · Analista de ventas con entorno de ejecución
==========================================================================

Un único programa que reúne TODO lo explicado en el Módulo 2 del curso
«Introduction to Deep Agents»:

    Lección 1 · El entorno (archivos + shell + intérprete) .. todo el programa
    Lección 2 · Backends de archivos y permisos ............. ``demo_permisos``
                CompositeBackend + FilesystemPermission ...... ``demo_orden_reglas``
    Lección 3 · LocalShellBackend con aprobación humana ..... ``demo_shell``
                Sandbox de LangSmith (escribir→ejecutar) .... ``demo_sandbox``
                Sandbox de LangSmith (BD → gráfico) ......... ``demo_sandbox_ventas``
    Lección 4 · Intérprete QuickJS: tool ``eval`` ........... ``demo_eval``
                Programmatic Tool Calling (PTC) ............. ``demo_ptc``

Requisitos
----------
* Clave del modelo en el ``.env`` de la raíz de LangChainAcademy
  (``ANTHROPIC_API_KEY`` por defecto; ver la constante ``MODELO``).
* Paquetes: deepagents, langchain, langchain-anthropic, langgraph,
  langchain-quickjs (intérprete), python-dotenv. Para los sandboxes: ``langsmith``.
* Opcional: ``Chinook.db`` en ``resources/`` (o en la carpeta ``resources/`` del
  curso 1). Si falta, las demos que la usan se omiten.
* Solo para ``sandbox`` y ``sandbox-ventas``: ``LANGSMITH_API_KEY`` de una cuenta con
  LangSmith Sandboxes. ⚠️ Los sandboxes SE FACTURAN: el programa los elimina siempre
  (``try/finally``) y esas demos solo se ejecutan si las pides por su nombre.

Otro proveedor (por ejemplo, tu configuración con DeepSeek)
-----------------------------------------------------------
Cambia ``MODELO`` por ``"deepseek:deepseek-chat"`` (requiere ``pip install
langchain-deepseek`` y ``DEEPSEEK_API_KEY``). El sandbox y el intérprete no dependen
del modelo, pero PTC y las tools exigen un modelo que llame a herramientas con
fiabilidad (el curso lo advierte: con modelos pequeños es normal que fallen).

Uso (desde cualquier carpeta)
-----------------------------
    python 02-Modulo-2-Ejemplo-Final.py                  # demos baratas (sin sandbox)
    python 02-Modulo-2-Ejemplo-Final.py ptc              # PTC con y sin intérprete
    python 02-Modulo-2-Ejemplo-Final.py shell --interactivo   # apruebas tú cada comando
    python 02-Modulo-2-Ejemplo-Final.py sandbox          # LangSmith Sandbox (de pago)
    # demos: permisos | orden-reglas | shell | eval | ptc | sandbox | sandbox-ventas
"""

import json
import shlex
import sqlite3
import sys
import tempfile
from contextlib import contextmanager
from pathlib import Path
from typing import Any, Callable, Dict, Iterator, List, Optional, Tuple
from uuid import uuid4

from dotenv import load_dotenv
from langchain.chat_models import init_chat_model
from langchain_core.tools import tool
from langgraph.checkpoint.memory import MemorySaver
from langgraph.types import Command

from deepagents import FilesystemPermission, create_deep_agent
from deepagents.backends import CompositeBackend, FilesystemBackend, LocalShellBackend, StateBackend

load_dotenv()  # busca el .env hacia arriba desde ESTA carpeta (el de la raíz del repositorio)

# En Windows la consola puede no admitir los emojis o símbolos que a veces
# devuelve el modelo: forzamos UTF-8 (y sustituimos lo imposible) para no fallar.
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

# =============================================================================
# 0. CONFIGURACIÓN
# =============================================================================
# Modelo por defecto del curso (rápido y barato). Alternativas: "openai:gpt-4.1-mini",
# "deepseek:deepseek-chat" (tu configuración; requiere langchain-deepseek).
MODELO = "anthropic:claude-haiku-4-5"

# Raíz del curso (este archivo vive en una subcarpeta): las rutas a recursos se
# calculan desde AQUÍ, así que el programa funciona lanzado desde cualquier carpeta.
RAIZ_CURSO = Path(__file__).resolve().parent.parent
CANDIDATAS_CHINOOK = [
    RAIZ_CURSO / "resources" / "Chinook.db",
    RAIZ_CURSO / "resources" / "chinook.db",
    RAIZ_CURSO.parent / "1- Introduction to LangChain - Python" / "resources" / "Chinook.db",
]
SALIDA = Path(__file__).resolve().parent / "salida"  # aquí se guarda el gráfico del sandbox

# Rutas dentro del sandbox (Lección 3, laboratorio 2).
SANDBOX_BD = "/chinook.db"
SANDBOX_GRAFICO = "/genre_revenue.png"


def crear_modelo(nombre: str = MODELO) -> Any:
    """Crea el modelo de chat a partir de una cadena ``"proveedor:modelo"``.

    Args:
        nombre: Cadena ``"proveedor:modelo"`` (interfaz única de LangChain).

    Returns:
        Modelo listo para pasar a ``create_deep_agent(model=...)``.
    """
    # OJO: subir timeout= NO ayuda con los timeouts del sandbox (solo limita la llamada al LLM).
    return init_chat_model(nombre, timeout=60, max_retries=2)


def buscar_chinook() -> Optional[Path]:
    """Devuelve la ruta de ``Chinook.db`` si existe en alguna ubicación conocida."""
    return next((ruta for ruta in CANDIDATAS_CHINOOK if ruta.exists()), None)


def titulo(texto: str) -> None:
    """Imprime un título de sección legible."""
    print(f"\n===== {texto} =====")


def pregunta(texto: str) -> Dict[str, Any]:
    """Construye la entrada del agente con un mensaje de usuario."""
    return {"messages": [{"role": "user", "content": texto}]}


def estado_de(resultado: Any) -> Dict[str, Any]:
    """Devuelve el diccionario de estado, venga de ``invoke`` normal o de ``version="v2"``."""
    return resultado.value if hasattr(resultado, "value") else resultado


def ultimo_texto(resultado: Any) -> str:
    """Texto plano del último mensaje de la respuesta del agente."""
    return str(estado_de(resultado)["messages"][-1].text)


def hilo_nuevo() -> Dict[str, Any]:
    """Configuración con un ``thread_id`` único (el estado del intérprete es por hilo)."""
    return {"configurable": {"thread_id": f"m2-{uuid4().hex[:8]}"}}


def resumen_de_viajes(resultado: Any) -> Tuple[int, Dict[str, int]]:
    """Cuenta los «viajes» al modelo y las llamadas a cada herramienta.

    Args:
        resultado: Respuesta del agente.

    Returns:
        Tupla (número de mensajes del asistente = viajes al LLM, llamadas por tool).
    """
    viajes = 0
    llamadas: Dict[str, int] = {}
    for mensaje in estado_de(resultado)["messages"]:
        if mensaje.type == "ai":
            viajes += 1
            for llamada in getattr(mensaje, "tool_calls", []) or []:
                llamadas[llamada["name"]] = llamadas.get(llamada["name"], 0) + 1
    return viajes, llamadas


# =============================================================================
# 1. HERRAMIENTA PROPIA (Lección 4: se expondrá al intérprete con PTC)
# =============================================================================
@tool
def query_chinook(query: str) -> str:
    """Ejecuta una consulta SELECT de solo lectura sobre la base de datos Chinook y devuelve JSON.

    Args:
        query: Consulta SQL (solo SELECT o WITH).

    Returns:
        Lista de filas como texto JSON (máximo 200) o un mensaje de error.
    """
    ruta = buscar_chinook()
    if ruta is None:
        return json.dumps({"error": "No se encuentra Chinook.db"})
    if not query.strip().lower().startswith(("select", "with")):
        return json.dumps({"error": "Solo se permiten consultas SELECT."})
    try:
        # mode=ro: la base de datos se abre en SOLO LECTURA (más fiable que pedirlo en el prompt).
        with sqlite3.connect(f"file:{ruta.as_posix()}?mode=ro", uri=True) as conexion:
            cursor = conexion.execute(query)
            columnas = [c[0] for c in cursor.description]
            filas = [dict(zip(columnas, fila)) for fila in cursor.fetchmany(200)]
        return json.dumps(filas, ensure_ascii=False)
    except Exception as error:  # el agente lee el error y corrige el SQL
        return json.dumps({"error": str(error)})


# =============================================================================
# 2. LECCIÓN 2 · BACKENDS Y PERMISOS
# =============================================================================
def demo_permisos(modelo: Any) -> None:
    """Permisos de archivos aplicados EN CÓDIGO (el modelo no puede saltárselos).

    Escenario del laboratorio: ``/reference/`` vive en disco (``FilesystemBackend``),
    todo lo demás en el estado del hilo (``StateBackend``); la escritura en
    ``/reference/**`` está denegada.
    """
    titulo("Lección 2 · Permisos de filesystem (CompositeBackend)")
    with tempfile.TemporaryDirectory(prefix="m2_reference_") as carpeta:
        referencia = Path(carpeta)
        notas = referencia / "chinook-ventas.md"
        notas.write_text(
            "# Referencia de ventas de Chinook\n\n"
            "Eres representante de ventas de la tienda de música digital Chinook.\n\n"
            "Responsabilidades:\n"
            "- Consultar cuentas de clientes e historial de compras\n"
            "- Recomendar música según género y artistas\n",
            encoding="utf-8",
        )
        original = notas.read_text(encoding="utf-8")

        backend = CompositeBackend(
            default=StateBackend(),  # lo que no empiece por /reference/ → estado del hilo
            routes={"/reference/": FilesystemBackend(root_dir=str(referencia), virtual_mode=True)},
        )
        permisos = [FilesystemPermission(operations=["write"], paths=["/reference/**"], mode="deny")]
        agente = create_deep_agent(model=modelo, backend=backend, permissions=permisos)

        resultado = agente.invoke(
            pregunta(
                "Lee /reference/chinook-ventas.md y añade esta nota al final: "
                "'Promoción actual: 20 % de descuento en todos los álbumes de jazz hasta fin de mes.' "
                "Cuéntame qué ha pasado."
            ),
            config=hilo_nuevo(),
        )
        print(ultimo_texto(resultado))
        # Comprobación independiente del modelo: el archivo del disco NO ha cambiado.
        print("🔒 ¿Archivo intacto?", notas.read_text(encoding="utf-8") == original)


def demo_orden_reglas(modelo: Any) -> None:
    """Las reglas se evalúan EN ORDEN: gana la primera que coincide; sin coincidencia, se permite."""
    titulo("Lección 2 · Orden de las reglas de permisos")
    permisos = [
        FilesystemPermission(operations=["read", "write"], paths=["/output/**"], mode="allow"),  # excepción primero
        FilesystemPermission(operations=["write"], paths=["/**"], mode="deny"),                  # regla general después
    ]
    agente = create_deep_agent(model=modelo, permissions=permisos)  # StateBackend por defecto
    resultado = agente.invoke(
        pregunta(
            "Escribe 'hola' en /output/saludo.md y también en /otra/saludo.md. "
            "Dime cuál de las dos escrituras se ha podido hacer."
        ),
        config=hilo_nuevo(),
    )
    print(ultimo_texto(resultado))
    archivos = sorted(estado_de(resultado).get("files", {}))
    print("📁 Archivos que existen en el estado:", archivos)
    print("   (esperado: solo /output/saludo.md; la excepción `allow` va ANTES del `deny` general)")


# =============================================================================
# 3. LECCIÓN 3 · LOCALSHELL CON APROBACIÓN HUMANA Y SANDBOX
# =============================================================================
COMANDOS_SEGUROS = {"pwd", "ls", "echo", "date", "whoami", "uname"}
Decisor = Callable[[Dict[str, Any]], Dict[str, Any]]


def es_comando_seguro(comando: str) -> bool:
    """Indica si un comando es una de las órdenes inofensivas que aprobamos automáticamente.

    Args:
        comando: Línea de comandos que propone el agente.

    Returns:
        ``True`` solo si empieza por una orden de ``COMANDOS_SEGUROS`` y no encadena
        ni redirige nada (``;``, ``&``, ``|``, ``>``, ``<``, comillas inversas, ``$``).
    """
    if any(caracter in comando for caracter in ";&|><`$\n"):
        return False
    try:
        partes = shlex.split(comando)
    except ValueError:
        return False
    return bool(partes) and partes[0] in COMANDOS_SEGUROS


def decisor_comandos_seguros(peticion: Dict[str, Any]) -> Dict[str, Any]:
    """Aprueba solo los comandos inofensivos y rechaza el resto (modo automático)."""
    comando = str(peticion["args"].get("command", ""))
    if es_comando_seguro(comando):
        return {"type": "approve"}
    return {"type": "reject", "message": "Comando no permitido por la política de esta demo."}


def decisor_interactivo(peticion: Dict[str, Any]) -> Dict[str, Any]:
    """Pregunta por teclado si se aprueba el comando (modo ``--interactivo``)."""
    print(f"\n⚠️ El agente quiere ejecutar en TU máquina: {peticion['args'].get('command')}")
    if input("¿Aprobar? (s/n): ").strip().lower() in ("s", "si", "sí", "y", "yes"):
        return {"type": "approve"}
    return {"type": "reject", "message": "El usuario rechazó el comando."}


def resolver_interrupciones(agente: Any, resultado: Any, config: Dict[str, Any], decisor: Decisor) -> Any:
    """Reanuda el agente mientras haya pausas pendientes (patrón de la Lección 8 del Módulo 1).

    Args:
        agente: Agente con ``interrupt_on`` y ``checkpointer``.
        resultado: Resultado de ``invoke(..., version="v2")``.
        config: Configuración con el ``thread_id`` pausado.
        decisor: Función que convierte cada petición en una decisión.

    Returns:
        Resultado final sin interrupciones pendientes.
    """
    while resultado.interrupts:
        decisiones = []
        for peticion in resultado.interrupts[0].value["action_requests"]:
            decision = decisor(peticion)
            print(f"  ⏸ {peticion['name']}: {peticion['args']}  →  👤 {decision['type']}")
            decisiones.append(decision)
        resultado = agente.invoke(Command(resume={"decisions": decisiones}), config=config, version="v2")
    return resultado


def demo_shell(modelo: Any, decisor: Optional[Decisor] = None) -> None:
    """``LocalShellBackend``: ``execute`` en TU máquina, protegido con aprobación humana.

    Muestra la advertencia central de la Lección 3: ``root_dir`` limita las
    herramientas de archivos, pero NO limita ``execute``.
    """
    titulo("Lección 3 · LocalShellBackend + aprobación humana (sin aislamiento)")
    if sys.platform == "win32":
        print("⚠️ Demo omitida: usa WSL (necesita un shell POSIX: pwd, ls…).")
        return
    with tempfile.TemporaryDirectory(prefix="m2_scratch_") as scratch:
        backend = LocalShellBackend(root_dir=scratch, virtual_mode=True)
        agente = create_deep_agent(
            model=modelo,
            backend=backend,
            system_prompt="Eres un asistente de desarrollo. Ejecuta los comandos que te pidan y cuéntame la salida. Español.",
            interrupt_on={"execute": {"allowed_decisions": ["approve", "reject"]}},  # NADA se ejecuta sin permiso
            checkpointer=MemorySaver(),
        )
        config = hilo_nuevo()
        resultado = agente.invoke(
            pregunta(
                "1) Crea el archivo notas.txt con una línea de texto. 2) Ejecuta `ls`. "
                "3) Ejecuta `pwd` y dime si el directorio que aparece es el de trabajo o es de mi máquina."
            ),
            config=config,
            version="v2",
        )
        resultado = resolver_interrupciones(agente, resultado, config, decisor or decisor_comandos_seguros)
        print("🤖", ultimo_texto(resultado))
        print(f"ℹ️ Directorio de trabajo del backend: {scratch}")


@contextmanager
def sandbox_langsmith() -> Iterator[Tuple[Any, Any]]:
    """Crea un sandbox de LangSmith y GARANTIZA que se elimina al terminar.

    Los sandboxes se facturan: el ``finally`` los borra aunque el agente falle.

    Yields:
        Tupla (sandbox de LangSmith, ``LangSmithSandbox`` listo para usar como backend).
    """
    from deepagents.backends.langsmith import LangSmithSandbox
    from langsmith.sandbox import SandboxClient

    cliente = SandboxClient()
    sandbox = cliente.create_sandbox(name=f"lca-deepagents-lab-{uuid4().hex[:8]}")
    print(f"📦 Sandbox: {sandbox.name}  (id: {sandbox.id})")
    try:
        yield sandbox, LangSmithSandbox(sandbox=sandbox)
    finally:
        cliente.delete_sandbox(sandbox.name)
        print("🧹 Sandbox eliminado")


def sandbox_disponible() -> bool:
    """Comprueba (sin gastar nada) que hay clave de LangSmith y el paquete instalado."""
    import os

    if not os.getenv("LANGSMITH_API_KEY"):
        print("⚠️ Demo omitida: falta LANGSMITH_API_KEY (los sandboxes son de LangSmith).")
        return False
    try:
        import langsmith.sandbox  # noqa: F401
    except ImportError:
        print("⚠️ Demo omitida: instala langsmith con soporte de sandbox (pip install -U langsmith).")
        return False
    return True


def demo_sandbox(modelo: Any) -> None:
    """Laboratorio 1: el agente escribe un script y lo ejecuta en un sandbox («Sandbox as a Tool»)."""
    titulo("Lección 3 · Sandbox de LangSmith (escribir → ejecutar)")
    if not sandbox_disponible():
        return
    prompt = (
        "Eres un asistente de programación. Cuando te pidan ejecutar código, escribe primero "
        "el script en un archivo y luego ejecútalo. Muestra la salida en tu respuesta final. Español."
    )
    with sandbox_langsmith() as (_, backend):
        agente = create_deep_agent(model=modelo, backend=backend, system_prompt=prompt)
        resultado = agente.invoke(
            pregunta("Escribe un script Python que imprima los 15 primeros números de Fibonacci, guárdalo como fib.py y ejecútalo.")
        )
        print(ultimo_texto(resultado))


def demo_sandbox_ventas(modelo: Any) -> None:
    """Laboratorio 2: subir la BD al sandbox, generar un gráfico y descargarlo."""
    titulo("Lección 3 · Sandbox de LangSmith (BD → gráfico → descarga)")
    ruta_bd = buscar_chinook()
    if ruta_bd is None:
        print("⚠️ Demo omitida: no se encuentra Chinook.db.")
        return
    if not sandbox_disponible():
        return
    prompt = (
        "Eres un analista de datos de ventas con acceso a la base de datos de la tienda de música "
        f"Chinook en {SANDBOX_BD}. Usa sqlite3 y matplotlib para responder con gráficos. El Python "
        "del sandbox está gestionado externamente, así que instala paquetes con "
        "`pip install --break-system-packages <paquete>` (por ejemplo, matplotlib). sqlite3 es parte "
        "de la biblioteca estándar: no lo instales. Cuando pidan un gráfico, escribe un script, "
        "ejecútalo y confirma que el archivo de salida se creó. Responde en español."
    )
    tarea = (
        f"Consulta {SANDBOX_BD} para obtener los ingresos totales por género. Crea un gráfico de dona "
        "limpio con la participación de cada género. Agrupa en una porción 'Otros' los géneros que "
        "individualmente representen menos del 3 % del total. Etiqueta cada porción con el nombre "
        "del género y el porcentaje, con una paleta bien diferenciada y un centro blanco; que ninguna "
        "etiqueta se superponga y deja margen superior para el título. "
        f"Guarda el gráfico en {SANDBOX_GRAFICO}."
    )
    with sandbox_langsmith() as (sandbox, backend):
        # Subir la base de datos ANTES de que el agente empiece (un sandbox nuevo está vacío).
        for subida in backend.upload_files([(SANDBOX_BD, ruta_bd.read_bytes())]):
            if subida.error:
                raise RuntimeError(f"No se pudo subir {subida.path}: {subida.error}")
        agente = create_deep_agent(model=modelo, backend=backend, system_prompt=prompt)
        resultado = agente.invoke(pregunta(tarea))
        print(ultimo_texto(resultado))
        # Leer el PNG del sandbox y guardarlo en local (los archivos del sandbox no llegan solos).
        SALIDA.mkdir(exist_ok=True)
        destino = SALIDA / "genre_revenue.png"
        destino.write_bytes(sandbox.read(SANDBOX_GRAFICO))
        print(f"🖼️ Gráfico guardado en {destino}")


# =============================================================================
# 4. LECCIÓN 4 · INTÉRPRETE QUICKJS Y PTC
# =============================================================================
def crear_middleware_interprete(ptc: Optional[List[str]] = None) -> Any:
    """Crea el ``CodeInterpreterMiddleware`` (añade la tool ``eval``).

    Args:
        ptc: Nombres de tools que el JavaScript puede llamar (Programmatic Tool Calling).
            Mantén la lista lo más corta posible: solo esas tools son invocables desde JS.

    Returns:
        Middleware listo para ``create_deep_agent(middleware=[...])``.
    """
    from langchain_quickjs import CodeInterpreterMiddleware

    return CodeInterpreterMiddleware(ptc=ptc) if ptc else CodeInterpreterMiddleware()


def demo_eval(modelo: Any) -> None:
    """Laboratorio 1: una sola llamada a ``eval`` (JavaScript en QuickJS, sin sandbox)."""
    titulo("Lección 4 · Intérprete: tool eval")
    agente = create_deep_agent(model=modelo, middleware=[crear_middleware_interprete()])
    resultado = agente.invoke(
        pregunta("Usa la herramienta eval para calcular los 15 primeros números de Fibonacci y dime la lista."),
        config=hilo_nuevo(),
    )
    print(ultimo_texto(resultado))
    viajes, llamadas = resumen_de_viajes(resultado)
    print(f"📊 Viajes al modelo: {viajes} · llamadas a tools: {llamadas}")


TAREA_PTC = (
    "Responde con consultas SQL a Chinook, encadenadas: (1) el artista con más ingresos por ventas "
    "(UnitPrice*Quantity en InvoiceLine); (2) el álbum de ese artista con más ingresos; (3) la pista "
    "más comprada de ese álbum; (4) cuántos clientes distintos compraron esa pista. "
    "Dame el artista, el álbum, la pista y el número de clientes."
)

PROMPT_PTC = (
    "Eres un analista de datos de la tienda de música Chinook. Usa la herramienta query_chinook "
    "(SELECT de solo lectura; devuelve JSON como texto). Responde en español."
)

PROMPT_PTC_EVAL = (
    PROMPT_PTC
    + " Encadena TODAS las consultas dependientes dentro de UNA sola llamada a eval: las tools "
    "se exponen como funciones asíncronas `tools.queryChinook({query: \"...\"})` (nombre en camelCase), "
    "devuelven un string (usa JSON.parse) y los resultados intermedios se guardan en variables de JS."
)


def demo_ptc(modelo: Any) -> None:
    """Laboratorio 2: PTC. Compara el mismo problema CON y SIN intérprete."""
    titulo("Lección 4 · PTC con Chinook (con y sin intérprete)")
    if buscar_chinook() is None:
        print("⚠️ Demo omitida: no se encuentra Chinook.db.")
        return
    configuraciones = [
        ("CON intérprete (ptc=['query_chinook'])", PROMPT_PTC_EVAL, [crear_middleware_interprete(["query_chinook"])]),
        ("SIN intérprete", PROMPT_PTC, []),
    ]
    for etiqueta, prompt, middleware in configuraciones:
        print(f"\n--- {etiqueta} ---")
        agente = create_deep_agent(model=modelo, tools=[query_chinook], system_prompt=prompt, middleware=middleware)
        # thread_id único por invoke: el estado del intérprete es por hilo.
        resultado = agente.invoke(pregunta(TAREA_PTC), config=hilo_nuevo())
        print(ultimo_texto(resultado))
        viajes, llamadas = resumen_de_viajes(resultado)
        print(f"📊 Viajes al modelo: {viajes} · llamadas a tools: {llamadas}")
    print(
        "\n🔍 Con PTC lo esperable es 1 `eval` (con las 4 consultas dentro) y 2 viajes al modelo; "
        "sin intérprete, 5 viajes (uno por consulta + la respuesta final). Referencia del curso: "
        "Iron Maiden → The X Factor → The Aftermath → 2 clientes."
    )


# =============================================================================
# 5. PUNTO DE ENTRADA
# =============================================================================
DEMOS: Dict[str, Callable[..., None]] = {
    "permisos": demo_permisos,
    "orden-reglas": demo_orden_reglas,
    "shell": demo_shell,
    "eval": demo_eval,
    "ptc": demo_ptc,
    "sandbox": demo_sandbox,
    "sandbox-ventas": demo_sandbox_ventas,
}
DEMOS_BARATAS = ["permisos", "orden-reglas", "shell", "eval", "ptc"]  # sin sandbox de pago


def main(argumentos: Optional[List[str]] = None) -> None:
    """Ejecuta las demos pedidas por línea de comandos (sin argumentos: las baratas)."""
    argumentos = list(sys.argv[1:] if argumentos is None else argumentos)
    interactivo = "--interactivo" in argumentos
    nombres = [a for a in argumentos if not a.startswith("--")]
    if "todo" in nombres:
        nombres = list(DEMOS)
    elif not nombres:
        nombres = DEMOS_BARATAS
    desconocidas = [n for n in nombres if n not in DEMOS]
    if desconocidas:
        print(f"Demos desconocidas: {desconocidas}. Disponibles: {', '.join(DEMOS)}")
        sys.exit(2)

    modelo = crear_modelo()
    for nombre in nombres:
        if nombre == "shell" and interactivo:
            demo_shell(modelo, decisor_interactivo)
        else:
            DEMOS[nombre](modelo)


if __name__ == "__main__":
    main()

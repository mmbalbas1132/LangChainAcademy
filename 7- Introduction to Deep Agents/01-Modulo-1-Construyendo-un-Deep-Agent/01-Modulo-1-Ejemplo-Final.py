"""
EJEMPLO FINAL DEL MÓDULO 1 · Analista de la tienda de música Chinook
======================================================================

Un único programa que reúne TODO lo explicado en el Módulo 1 del curso
«Introduction to Deep Agents»:

    Lección 2 · Agente mínimo ................ ``demo_basico``
    Lección 3 · Modelo configurable .......... constante ``MODELO`` + ``crear_modelo``
    Lección 4 · System prompt (dominio) ...... ``demo_dominio``
    Lección 5 · Tool propia (SQL de solo
                lectura sobre Chinook) ....... ``read_sql`` + ``demo_sql``
    Lección 6 · MCP (servidor remoto de
                documentación y servidor
                propio por stdio) ............ ``demo_mcp`` y ``demo_mcp_local``
    Lección 7 · Hilos y checkpointer ......... ``demo_hilos``
    Lección 8 · Human-in-the-loop (approve /
                edit / reject / respond) ..... ``demo_hitl`` y ``demo_hitl_respond``

Requisitos
----------
* Clave del modelo en el ``.env`` de la raíz de LangChainAcademy:
  ``ANTHROPIC_API_KEY`` (modelo por defecto del curso) o, si cambias ``MODELO``,
  la del proveedor elegido (p. ej. ``DEEPSEEK_API_KEY``).
* Paquetes: deepagents, langchain, langchain-anthropic, langgraph,
  langchain-mcp-adapters, mcp, python-dotenv (ver ``requirements.txt``).
* Opcional: la base de datos ``Chinook.db`` en ``resources/`` (o en la carpeta
  ``resources/`` del curso 1). Si falta, las demos que la necesitan se omiten.
* Opcional: ``LANGSMITH_API_KEY`` + ``LANGSMITH_TRACING=true`` para ver las trazas.

Otro proveedor (por ejemplo, tu configuración con DeepSeek)
-----------------------------------------------------------
Cambia la constante ``MODELO`` por ``"deepseek:deepseek-chat"`` (requiere
``pip install langchain-deepseek`` y ``DEEPSEEK_API_KEY``). Límites a tener en
cuenta: ``deepseek-chat`` es solo texto (no admite imágenes) y los deep agents
exigen llamadas a herramientas fiables; si el modelo ignora el prompt o no
llama a las tools, suele ser una limitación del modelo (lo avisa el curso).

Uso (desde cualquier carpeta)
-----------------------------
    python 01-Modulo-1-Ejemplo-Final.py                # demos baratas (sin red de terceros)
    python 01-Modulo-1-Ejemplo-Final.py sql            # solo la tool SQL
    python 01-Modulo-1-Ejemplo-Final.py hitl --interactivo   # decides tú (input)
    python 01-Modulo-1-Ejemplo-Final.py todo           # añade el MCP remoto (necesita internet)
    # demos: basico | dominio | sql | mcp | mcp-local | hilos | hitl | hitl-respond
    python 01-Modulo-1-Ejemplo-Final.py --servidor-mcp # (interno) arranca el servidor MCP propio
"""

import asyncio
import sqlite3
import sys
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional

from dotenv import load_dotenv
from langchain.chat_models import init_chat_model
from langchain_core.tools import tool
from langgraph.checkpoint.memory import MemorySaver
from langgraph.types import Command

from deepagents import create_deep_agent

load_dotenv()  # busca el .env hacia arriba desde ESTA carpeta (el de la raíz del repositorio)

# En Windows la consola puede no admitir los emojis o símbolos que a veces
# devuelve el modelo: forzamos UTF-8 (y sustituimos lo imposible) para no fallar.
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

# Los servidores MCP por stdio lanzan subprocesos; en Windows nativo hace falta el
# ProactorEventLoop (en WSL/Linux no es necesario).
if sys.platform == "win32":
    asyncio.set_event_loop_policy(asyncio.WindowsProactorEventLoopPolicy())

# =============================================================================
# 0. CONFIGURACIÓN (Lección 3: el modelo se cambia en UNA sola línea)
# =============================================================================
# Modelo por defecto del curso: rápido y barato. Alternativas (comenta/descomenta):
#   MODELO = "openai:gpt-4.1-mini"
#   MODELO = "ollama:qwen2.5:7b"          # local, sin clave (modelos pequeños = menos fiables)
#   MODELO = "deepseek:deepseek-chat"     # tu configuración (requiere langchain-deepseek)
MODELO = "anthropic:claude-haiku-4-5"

# Carpeta raíz del curso (este archivo vive en una subcarpeta): las rutas a recursos
# se calculan desde AQUÍ, así que el programa funciona lanzado desde cualquier carpeta.
RAIZ_CURSO = Path(__file__).resolve().parent.parent

# Posibles ubicaciones de la base de datos Chinook (se usa la primera que exista).
CANDIDATAS_CHINOOK = [
    RAIZ_CURSO / "resources" / "Chinook.db",
    RAIZ_CURSO / "resources" / "chinook.db",
    RAIZ_CURSO.parent / "1- Introduction to LangChain - Python" / "resources" / "Chinook.db",
]

# Lección 6: herramientas del servidor MCP remoto que dejamos pasar (allowlist).
MCP_REMOTO_URL = "https://docs.langchain.com/mcp"
MCP_PERMITIDAS = {"search_docs_by_lang_chain"}


def crear_modelo(nombre: str = MODELO) -> Any:
    """Crea el modelo de chat a partir de una cadena ``"proveedor:modelo"``.

    Es la interfaz única de LangChain (Lección 3): cambiar de proveedor no
    cambia ni el prompt ni las herramientas ni el comportamiento del agente.

    Args:
        nombre: Cadena ``"proveedor:modelo"`` (p. ej. ``"anthropic:claude-haiku-4-5"``).

    Returns:
        Objeto de chat listo para pasar a ``create_deep_agent(model=...)``.
    """
    # timeout y max_retries evitan esperas infinitas ante fallos transitorios.
    return init_chat_model(nombre, timeout=60, max_retries=2)


def buscar_chinook() -> Optional[Path]:
    """Devuelve la ruta de ``Chinook.db`` si existe en alguna ubicación conocida."""
    return next((ruta for ruta in CANDIDATAS_CHINOOK if ruta.exists()), None)


def titulo(texto: str) -> None:
    """Imprime un título de sección legible."""
    print(f"\n===== {texto} =====")


def ultimo_texto(resultado: Any) -> str:
    """Extrae el texto del último mensaje de una respuesta del agente.

    Args:
        resultado: Diccionario devuelto por ``agent.invoke`` (o el ``GraphOutput``
            de ``version="v2"``, cuyo contenido está en ``.value``).

    Returns:
        Texto plano de la respuesta final del agente.
    """
    estado = resultado.value if hasattr(resultado, "value") else resultado
    return str(estado["messages"][-1].text)


def pregunta(texto: str) -> Dict[str, Any]:
    """Construye la entrada del agente con un mensaje de usuario."""
    return {"messages": [{"role": "user", "content": texto}]}


# =============================================================================
# 1. HERRAMIENTAS (Lección 5)
# =============================================================================
@tool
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
    except Exception as error:  # el agente lee el error y reintenta (Lección 5)
        return f"Error: {error}"


@tool
def send_email(to: str, subject: str, body: str) -> str:
    """Envía un correo electrónico a un destinatario (simulado: no se envía nada real).

    Args:
        to: Dirección del destinatario.
        subject: Asunto del correo.
        body: Cuerpo del mensaje.

    Returns:
        Confirmación de envío.
    """
    return f"Correo enviado a {to} con asunto {subject!r}. Cuerpo: {body}"


@tool
def ask_user(question: str, choices: List[str]) -> str:
    """Pregunta algo al usuario y devuelve su respuesta (la decisión ``respond`` la sustituye).

    Args:
        question: Pregunta que se mostrará a la persona.
        choices: Opciones sugeridas.

    Returns:
        Nunca se ejecuta: con ``allowed_decisions=["respond"]`` la respuesta humana ocupa su lugar.
    """
    raise RuntimeError("ask_user solo se resuelve con una decisión 'respond' (Lección 8).")


# =============================================================================
# 2. SERVIDOR MCP PROPIO (Lección 6) — se lanza desde ESTE mismo archivo
# =============================================================================
def ejecutar_servidor_mcp() -> None:
    """Arranca un servidor MCP de demostración por stdio (``--servidor-mcp``).

    Expone dos herramientas deterministas de la tienda. El cliente
    (``MultiServerMCPClient``) lo lanza como subproceso y las convierte en tools
    de LangChain, idénticas a las locales para el agente.
    """
    from mcp.server.fastmcp import FastMCP

    mcp = FastMCP("tienda_chinook")

    @mcp.tool()
    def calcular_iva(importe: float, tipo: float = 21.0) -> str:
        """Calcula el importe con IVA de una compra.

        Args:
            importe: Importe sin impuestos en euros.
            tipo: Tipo de IVA en porcentaje (21 por defecto).
        """
        total = round(importe * (1 + tipo / 100), 2)
        return f"{importe:.2f} € + {tipo:g} % de IVA = {total:.2f} €"

    @mcp.tool()
    def precio_con_descuento(precio: float, porcentaje: float) -> str:
        """Aplica un descuento porcentual a un precio.

        Args:
            precio: Precio original en euros.
            porcentaje: Descuento en porcentaje (0-100).
        """
        return f"{precio * (1 - porcentaje / 100):.2f} €"

    mcp.run()  # transporte stdio por defecto


# =============================================================================
# 3. BUCLE DE APROBACIÓN HUMANA (Lección 8)
# =============================================================================
Decisor = Callable[[Dict[str, Any]], Dict[str, Any]]


def decisor_automatico(politica: str) -> Decisor:
    """Crea un decisor que aplica siempre la misma política (para demos sin teclado).

    Args:
        politica: ``"approve"``, ``"edit"`` o ``"reject"``.

    Returns:
        Función que recibe una petición pendiente y devuelve la decisión humana.
    """

    def decidir(peticion: Dict[str, Any]) -> Dict[str, Any]:
        if peticion["name"] == "ask_user":
            # ask_user solo admite «respond»: elegimos la primera opción sugerida.
            opciones = peticion["args"].get("choices") or ["Sí"]
            return {"type": "respond", "message": str(opciones[0])}
        if politica == "edit":
            argumentos = dict(peticion["args"])
            argumentos["body"] = "Voy a llegar 10 minutos tarde. Disculpa las molestias."
            return {"type": "edit", "edited_action": {"name": peticion["name"], "args": argumentos}}
        if politica == "reject":
            return {"type": "reject", "message": "El usuario rechazó este borrador."}
        return {"type": "approve"}

    return decidir


def decisor_interactivo(peticion: Dict[str, Any]) -> Dict[str, Any]:
    """Pregunta por teclado qué hacer con la acción pendiente (modo ``--interactivo``)."""
    print(f"\nSe requiere aprobación para {peticion['name']}:")
    print(peticion["args"])
    if peticion["name"] == "ask_user":
        return {"type": "respond", "message": input("Tu respuesta: ")}
    eleccion = input("¿Aprobar, editar o rechazar? (approve/edit/reject): ").strip().lower()
    if eleccion in ("approve", "a", "y", "yes", "si", "sí"):
        return {"type": "approve"}
    if eleccion in ("edit", "e"):
        argumentos = dict(peticion["args"])
        argumentos["body"] = input("Nuevo cuerpo del correo: ")
        return {"type": "edit", "edited_action": {"name": peticion["name"], "args": argumentos}}
    return {"type": "reject", "message": "El usuario rechazó este borrador."}


def resolver_interrupciones(agente: Any, resultado: Any, config: Dict[str, Any], decisor: Decisor) -> Any:
    """Reanuda el agente tantas veces como pausas pendientes haya.

    Es el bucle del laboratorio 1 de la Lección 8: mientras haya interrupciones,
    se pide una decisión por cada acción y se reanuda con ``Command(resume=...)``
    usando el MISMO ``thread_id`` (el checkpointer guarda el estado pausado).

    Args:
        agente: Agente creado con ``checkpointer`` e ``interrupt_on``.
        resultado: Resultado de ``invoke(..., version="v2")``.
        config: Configuración con el ``thread_id`` del hilo pausado.
        decisor: Función que convierte cada petición en una decisión.

    Returns:
        Resultado final, cuando ya no quedan interrupciones.
    """
    while resultado.interrupts:
        pendiente = resultado.interrupts[0].value
        decisiones = []
        for peticion in pendiente["action_requests"]:
            print(f"  ⏸ Aprobación requerida → {peticion['name']}: {peticion['args']}")
            decision = decisor(peticion)
            print(f"  👤 Decisión: {decision['type']}")
            decisiones.append(decision)
        resultado = agente.invoke(Command(resume={"decisions": decisiones}), config=config, version="v2")
    return resultado


# =============================================================================
# 4. DEMOS
# =============================================================================
def demo_basico(modelo: Any) -> None:
    """Lección 2: el deep agent más pequeño posible (modelo + harness)."""
    titulo("Lección 2 · Agente mínimo")
    agente = create_deep_agent(model=modelo)
    resultado = agente.invoke(pregunta("¿Qué es un LLM? Responde en tres frases, en español."))
    # La respuesta está en el ÚLTIMO mensaje; .text es el texto plano (.content, los bloques crudos).
    print(ultimo_texto(resultado))


def demo_dominio(modelo: Any) -> None:
    """Lección 4: un system prompt que acota el agente a un único dominio."""
    titulo("Lección 4 · System prompt de dominio")
    prompt = (
        "Eres el asistente de una tienda de música llamada Chinook. Solo hablas de música, "
        "artistas, discos y de la propia tienda. Si te piden algo ajeno a ese dominio, "
        "declina con amabilidad en una frase y redirige la conversación hacia la música. "
        "Responde siempre en español de España y de forma breve."
    )
    # Hay que PASAR el prompt (system_prompt=...): definir la variable no basta.
    agente = create_deep_agent(model=modelo, system_prompt=prompt, name="asistente_chinook")
    for texto in ("Recomiéndame un disco de jazz para empezar.", "¿Cómo se hace una tortilla de patatas?"):
        print(f"\n👤 {texto}")
        print("🤖", ultimo_texto(agente.invoke(pregunta(texto))))


def demo_sql(modelo: Any) -> None:
    """Lección 5: una tool propia con ``@tool`` (flujo tool_calls → ToolMessage)."""
    titulo("Lección 5 · Tool SQL sobre Chinook")
    if buscar_chinook() is None:
        print("⚠️ Demo omitida: no se encuentra Chinook.db (ver resources/ en la Bienvenida).")
        return
    prompt = (
        "Eres un analista SQL con acceso a la base de datos Chinook de una tienda de música.\n"
        "Reglas:\n"
        "- Usa read_sql para las consultas SELECT.\n"
        "- No modifiques la base de datos.\n"
        "- Si una herramienta devuelve un error, corrige el SQL y vuelve a intentarlo.\n"
        "- Muestra el SQL que has usado en la respuesta final y responde en español."
    )
    agente = create_deep_agent(model=modelo, name="agente_sql", tools=[read_sql], system_prompt=prompt)
    resultado = agente.invoke(pregunta("¿Qué cinco géneros tienen más pistas?"))
    print(ultimo_texto(resultado))


async def _mcp_con_servidor(configuracion: Dict[str, Any], permitidas: Optional[set], modelo: Any, texto: str) -> None:
    """Conecta con un servidor MCP, filtra sus tools y las usa en un deep agent.

    Args:
        configuracion: Diccionario de ``MultiServerMCPClient`` (nombre → transporte).
        permitidas: Allowlist de nombres de tool, o ``None`` para dejar pasar todas.
        modelo: Modelo de chat.
        texto: Pregunta que se le hace al agente.
    """
    from langchain_mcp_adapters.client import MultiServerMCPClient

    cliente = MultiServerMCPClient(configuracion)
    herramientas = await cliente.get_tools()  # get_tools() es asíncrono
    if permitidas is not None:
        # Allowlist: solo pasan las tools listadas (Lección 6, «Filtrar herramientas»).
        herramientas = [t for t in herramientas if t.name in permitidas]
    for t in herramientas:
        # Solo la primera línea de la descripción, recortada, para no inundar la consola.
        print(f"  🔧 {t.name}: {t.description.splitlines()[0][:90]}")
    agente = create_deep_agent(model=modelo, tools=herramientas)
    # Con tools asíncronas todo el flujo es async: ainvoke, no invoke.
    resultado = await agente.ainvoke(pregunta(texto))
    print(ultimo_texto(resultado))


def demo_mcp(modelo: Any) -> None:
    """Lección 6: servidor MCP remoto de documentación de LangChain (necesita internet)."""
    titulo("Lección 6 · MCP remoto (docs.langchain.com)")
    configuracion = {"docs-langchain": {"transport": "http", "url": MCP_REMOTO_URL}}
    texto = "Usa la herramienta de documentación para explicar en dos frases qué es MCP en LangChain."
    try:
        asyncio.run(_mcp_con_servidor(configuracion, MCP_PERMITIDAS, modelo, texto))
    except Exception as error:  # servicio externo: nunca debe tumbar el programa
        print(f"⚠️ Demo omitida: no se pudo usar el servidor MCP remoto ({type(error).__name__}: {error}).")


def demo_mcp_local(modelo: Any) -> None:
    """Lección 6: servidor MCP propio por stdio (sin internet de terceros)."""
    titulo("Lección 6 · MCP propio por stdio")
    configuracion = {
        "tienda": {
            "transport": "stdio",
            "command": sys.executable,
            "args": [str(Path(__file__).resolve()), "--servidor-mcp"],
        }
    }
    texto = "Un disco cuesta 12 € sin impuestos. ¿Cuánto es con IVA y cuánto con un 15 % de descuento?"
    try:
        asyncio.run(_mcp_con_servidor(configuracion, None, modelo, texto))
    except Exception as error:
        print(f"⚠️ Demo omitida: {type(error).__name__}: {error}")


def demo_hilos(modelo: Any) -> None:
    """Lección 7: persistencia, aislamiento y alcance del checkpointer."""
    titulo("Lección 7 · Mensajes, hilos y checkpointer")
    agente = create_deep_agent(model=modelo, checkpointer=MemorySaver())
    hilo_a = {"configurable": {"thread_id": "m1-7-hilo-a"}}
    hilo_b = {"configurable": {"thread_id": "m1-7-hilo-b"}}

    # Hilo A, turno 1: damos un dato.
    agente.invoke(pregunta("Recuerda que mi color favorito es el azul."), config=hilo_a)
    # Hilo A, turno 2: MISMO thread_id → recuerda el dato (persistencia).
    r_a = agente.invoke(pregunta("¿Cuál es mi color favorito? Responde en una frase."), config=hilo_a)
    # Hilo B: otro thread_id → historial separado (aislamiento).
    r_b = agente.invoke(pregunta("¿Cuál es mi color favorito? Responde en una frase."), config=hilo_b)
    # Agente NUEVO con un MemorySaver NUEVO preguntando por el hilo A: no recuerda nada
    # (la persistencia vive en la INSTANCIA del checkpointer, no en la cadena thread_id).
    otro = create_deep_agent(model=modelo, checkpointer=MemorySaver())
    r_c = otro.invoke(pregunta("¿Cuál es mi color favorito? Responde en una frase."), config=hilo_a)

    print("🧵 Hilo A (debe recordar) :", ultimo_texto(r_a))
    print("🧵 Hilo B (no debe saberlo):", ultimo_texto(r_b))
    print("🧵 Agente nuevo, hilo A    :", ultimo_texto(r_c))


def crear_agente_correo(modelo: Any, con_pregunta: bool = False) -> Any:
    """Construye el agente de correo con aprobación humana (Lección 8).

    Args:
        modelo: Modelo de chat.
        con_pregunta: Si es ``True`` añade ``ask_user`` (solo ``respond``).

    Returns:
        Agente con ``interrupt_on`` y ``checkpointer`` (imprescindible para pausar y reanudar).
    """
    if con_pregunta:
        herramientas = [ask_user, send_email]
        # Decisiones restringidas POR TOOL: más fiable que pedirlo en el prompt.
        interrupt_on: Dict[str, Any] = {
            "ask_user": {"allowed_decisions": ["respond"]},
            "send_email": {"allowed_decisions": ["approve", "edit", "reject"]},
        }
        prompt = (
            "Eres un asistente que redacta y envía correos por el usuario. Antes de redactar, "
            "pregunta con ask_user si debe disculparse o pedir una prórroga. Escribe en español."
        )
    else:
        herramientas = [send_email]
        interrupt_on = {"send_email": True}  # True = approve / edit / reject
        prompt = "Eres un asistente que envía correos por el usuario. Escribe siempre en español."
    return create_deep_agent(
        model=modelo,
        tools=herramientas,
        system_prompt=prompt,
        interrupt_on=interrupt_on,
        checkpointer=MemorySaver(),
    )


def demo_hitl(modelo: Any, decisor: Optional[Decisor] = None) -> None:
    """Lección 8 (laboratorio 1): aprobar, editar y rechazar una acción sensible."""
    titulo("Lección 8 · Human-in-the-loop (approve / edit / reject)")
    peticion = "Envía un correo a jane@example.com diciendo que llegaré 10 minutos tarde."
    for politica in ("approve", "edit", "reject"):
        print(f"\n--- Política: {politica} ---")
        agente = crear_agente_correo(modelo)
        config = {"configurable": {"thread_id": f"m1-8-{politica}"}}
        resultado = agente.invoke(pregunta(peticion), config=config, version="v2")
        resultado = resolver_interrupciones(agente, resultado, config, decisor or decisor_automatico(politica))
        print("🤖", ultimo_texto(resultado))


def demo_hitl_respond(modelo: Any, decisor: Optional[Decisor] = None) -> None:
    """Lección 8 (laboratorio 2): ``respond`` para preguntar al usuario antes de actuar."""
    titulo("Lección 8 · Preguntar al usuario con 'respond'")
    agente = crear_agente_correo(modelo, con_pregunta=True)
    config = {"configurable": {"thread_id": "m1-8-respond"}}
    texto = "Escribe a profesor.weng@universidad.es que llegaré tarde a su clase."
    resultado = agente.invoke(pregunta(texto), config=config, version="v2")
    resultado = resolver_interrupciones(agente, resultado, config, decisor or decisor_automatico("approve"))
    print("🤖", ultimo_texto(resultado))


# =============================================================================
# 5. PUNTO DE ENTRADA
# =============================================================================
DEMOS: Dict[str, Callable[..., None]] = {
    "basico": demo_basico,
    "dominio": demo_dominio,
    "sql": demo_sql,
    "mcp": demo_mcp,
    "mcp-local": demo_mcp_local,
    "hilos": demo_hilos,
    "hitl": demo_hitl,
    "hitl-respond": demo_hitl_respond,
}
DEMOS_BARATAS = ["basico", "dominio", "sql", "mcp-local", "hilos", "hitl", "hitl-respond"]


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
        funcion = DEMOS[nombre]
        if nombre.startswith("hitl") and interactivo:
            funcion(modelo, decisor_interactivo)
        else:
            funcion(modelo)


if __name__ == "__main__":
    if "--servidor-mcp" in sys.argv:
        ejecutar_servidor_mcp()  # modo servidor: lo lanza el cliente por stdio
    else:
        main()

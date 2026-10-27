"""
EJEMPLO FINAL DEL MÓDULO 3 · Asistente de ventas con el contexto bajo control
===============================================================================

Un único programa que reúne TODO lo explicado en el Módulo 3 del curso
«Introduction to Deep Agents»:

    Lección 1 · Sumarización (SummarizationMiddleware) ..... ``demo_sumarizacion``
                Offloading de resultados grandes ............ ``demo_offloading``
    Lección 2 · Skills (SKILL.md, divulgación progresiva) ... ``demo_skills``
    Lección 3 · Memoria (memory=[...], StoreBackend) ........ ``demo_memoria``
                Aislamiento de memoria entre usuarios ....... ``demo_aislamiento``
                Memoria compartida de equipo ................ ``demo_equipo``

Requisitos
----------
* Clave del modelo en el ``.env`` de la raíz de LangChainAcademy
  (``ANTHROPIC_API_KEY`` por defecto; ver la constante ``MODELO``).
* Paquetes: deepagents, langchain, langchain-anthropic, langgraph, python-dotenv.
* No necesita ``Chinook.db`` ni servicios de pago: los skills y la memoria semilla
  se crean en un directorio temporal que se borra al terminar.

Otro proveedor (por ejemplo, tu configuración con DeepSeek)
-----------------------------------------------------------
Cambia ``MODELO`` por ``"deepseek:deepseek-chat"`` (requiere ``pip install
langchain-deepseek`` y ``DEEPSEEK_API_KEY``). La demo de sumarización edita la ventana
de contexto declarada del modelo (``profile``): con modelos de otros proveedores
comprueba que ``modelo.profile`` es un diccionario; si no lo es, el programa lo crea.

Uso (desde cualquier carpeta)
-----------------------------
    python 03-Modulo-3-Ejemplo-Final.py                    # todas las demos
    python 03-Modulo-3-Ejemplo-Final.py sumarizacion       # solo la sumarización
    python 03-Modulo-3-Ejemplo-Final.py skills memoria     # varias
    # demos: sumarizacion | offloading | skills | memoria | aislamiento | equipo
"""

import shutil
import sys
import tempfile
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional
from uuid import uuid4

from dotenv import load_dotenv
from langchain.chat_models import init_chat_model
from langchain_core.tools import tool
from langgraph.checkpoint.memory import MemorySaver
from langgraph.store.memory import InMemoryStore

from deepagents import create_deep_agent
from deepagents.backends import CompositeBackend, FilesystemBackend, StateBackend, StoreBackend
from deepagents.backends.utils import create_file_data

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

# Raíz del curso (este archivo vive en una subcarpeta). Aquí no se necesita ningún
# recurso externo, pero se deja la constante por coherencia con el resto de módulos.
RAIZ_CURSO = Path(__file__).resolve().parent.parent

# Ventana de contexto declarada para la demo de sumarización.
# El curso usa 700 (con deepagents 0.7.0). En deepagents 0.7.32 el prompt de sistema y
# las herramientas del agente ya ocupan unos 2 800 tokens (contador aproximado), así que
# con 700 se lanza ContextOverflowError. Con ~3 600 la sumarización salta en el turno 3.
# Si cambias de versión o de mensajes y no salta (o se desborda), ajusta este valor.
VENTANA_DEMO = 3600


def crear_modelo(nombre: str = MODELO) -> Any:
    """Crea el modelo de chat a partir de una cadena ``"proveedor:modelo"``.

    Args:
        nombre: Cadena ``"proveedor:modelo"`` (interfaz única de LangChain).

    Returns:
        Modelo listo para pasar a ``create_deep_agent(model=...)``.
    """
    return init_chat_model(nombre, timeout=60, max_retries=2)


def titulo(texto: str) -> None:
    """Imprime un título de sección legible."""
    print(f"\n===== {texto} =====")


def pregunta(texto: str) -> Dict[str, Any]:
    """Construye la entrada del agente con un mensaje de usuario."""
    return {"messages": [{"role": "user", "content": texto}]}


def hilo_nuevo(prefijo: str = "m3") -> Dict[str, Any]:
    """Configuración con un ``thread_id`` único."""
    return {"configurable": {"thread_id": f"{prefijo}-{uuid4().hex[:8]}"}}


def contenido_de(archivo: Dict[str, Any]) -> str:
    """Devuelve el texto de un archivo del backend (cadena o lista de líneas heredada)."""
    contenido = archivo.get("content", "")
    return "\n".join(contenido) if isinstance(contenido, list) else str(contenido)


def herramientas_leidas(resultado: Dict[str, Any], terminacion: str) -> List[str]:
    """Rutas pasadas a ``read_file`` que terminan en ``terminacion`` (p. ej. ``SKILL.md``).

    Args:
        resultado: Respuesta del agente.
        terminacion: Final de la ruta que se busca.

    Returns:
        Lista de rutas leídas, en orden y sin repetir.
    """
    rutas: List[str] = []
    for mensaje in resultado["messages"]:
        for llamada in getattr(mensaje, "tool_calls", []) or []:
            ruta = str(llamada["args"].get("file_path", ""))
            if llamada["name"] == "read_file" and ruta.endswith(terminacion) and ruta not in rutas:
                rutas.append(ruta)
    return rutas


# =============================================================================
# 1. LECCIÓN 1 · SUMARIZACIÓN Y OFFLOADING
# =============================================================================
FRASE_RELLENO = (
    "Estoy diseñando una caché distribuida para Acme Corp con un plazo de tres meses "
    "y necesito comparar particionado y replicación. "
)

TURNOS_SUMARIZACION = [
    "Me llamo Alex, trabajo en Acme Corp y necesito una caché distribuida en tres meses. " + FRASE_RELLENO * 4,
    "Dame más detalle sobre el particionado. " + FRASE_RELLENO * 4,
    "Ahora cuéntame algo sobre la replicación. " + FRASE_RELLENO * 4,
    "¿Y qué pasa con la consistencia entre réplicas? " + FRASE_RELLENO * 4,
    "Una última pregunta: ¿qué recuerdas de mí y de mi proyecto?",
]


def demo_sumarizacion(modelo: Any) -> None:
    """Sumarización en acción: ventana artificialmente pequeña y varios turnos.

    ``state["messages"]`` NO se recorta (crece siempre): lo que cambia es lo que se
    ENVÍA al modelo. El evento queda en la clave privada ``_summarization_event``.
    """
    titulo("Lección 1 · Sumarización (SummarizationMiddleware)")
    # Se pasa el OBJETO modelo (no una cadena) para que el agente use el perfil editado.
    # Trabajamos sobre una copia para no alterar la ventana del modelo de las demás demos.
    perfil = dict(getattr(modelo, "profile", None) or {})
    perfil["max_input_tokens"] = VENTANA_DEMO
    modelo_pequeno = modelo.model_copy(update={"profile": perfil})

    agente = create_deep_agent(
        model=modelo_pequeno,
        checkpointer=MemorySaver(),
        system_prompt="Eres un asistente útil. Responde cada vez con una sola frase, en español.",
    )
    config = hilo_nuevo("sumarizacion")  # el MISMO hilo en todos los turnos
    estado: Dict[str, Any] = {}
    try:
        for numero, turno in enumerate(TURNOS_SUMARIZACION, start=1):
            resultado = agente.invoke(pregunta(turno), config=config)
            estado = agente.get_state(config).values
            evento = estado.get("_summarization_event")
            marca = f"  [SUMARIZADO: corte en el mensaje {evento['cutoff_index']}]" if evento else ""
            print(f"Turno {numero}: guardados={len(estado['messages'])} mensajes{marca}")
        print("🤖", resultado["messages"][-1].text)
    except Exception as error:  # ContextOverflowError si VENTANA_DEMO es demasiado baja
        print(f"⚠️ La demo falló ({type(error).__name__}). Sube VENTANA_DEMO (ahora {VENTANA_DEMO}).")
        return

    evento = estado.get("_summarization_event")
    if evento:
        print(f"📄 Historial completo guardado en: {evento['file_path']}")
        print("📝 Resumen que ve el modelo (inicio):", str(evento["summary_message"].content)[:160].replace("\n", " "), "…")
    else:
        print("ℹ️ No saltó la sumarización: baja VENTANA_DEMO o alarga los mensajes.")


@tool
def informe_ventas_largo() -> str:
    """Devuelve un informe de ventas larguísimo (una línea por cada operación del año)."""
    filas = [f"Operación {i:05d}; cliente C-{i % 97:03d}; importe {(i * 37) % 500 + 9}.99 EUR; estado cerrada" for i in range(1500)]
    return "\n".join(filas)


def demo_offloading(modelo: Any) -> None:
    """Offloading: un resultado de tool enorme se guarda en un archivo y el contexto recibe una vista previa."""
    titulo("Lección 1 · Offloading de resultados grandes")
    agente = create_deep_agent(
        model=modelo,
        tools=[informe_ventas_largo],
        system_prompt="Eres un analista de ventas. Responde en español y, si un resultado es largo, léelo por partes.",
    )
    resultado = agente.invoke(
        pregunta("Llama a informe_ventas_largo y dime cuántas operaciones tiene y cuál es el importe de la primera."),
        config=hilo_nuevo("offloading"),
    )
    mensaje_tool = next((m for m in resultado["messages"] if m.type == "tool" and m.name == "informe_ventas_largo"), None)
    archivos = {ruta: archivo for ruta, archivo in resultado.get("files", {}).items() if ruta.startswith("/large_tool_results/")}
    if mensaje_tool is None:
        print("ℹ️ El modelo no llamó a la tool: repite la ejecución.")
        return
    print(f"📏 Lo que recibió el modelo: {len(str(mensaje_tool.content))} caracteres (vista previa + referencia)")
    for ruta, archivo in archivos.items():
        print(f"💾 Contenido completo guardado en {ruta}: {len(contenido_de(archivo))} caracteres")
    print("🤖", resultado["messages"][-1].text)


# =============================================================================
# 2. LECCIÓN 2 · SKILLS
# =============================================================================
SKILL_CALIFICAR = """\
---
name: qualify-lead
description: Úsalo cuando el usuario quiera calificar un lead o prospecto de ventas.
---

# Calificar un lead (método BANT)

1. Pregunta o extrae del mensaje: **B**udget (presupuesto), **A**uthority (quién decide),
   **N**eed (necesidad real) y **T**imeline (plazo de decisión).
2. Clasifica el lead:
   - **Qualified**: presupuesto claro, decisor confirmado, necesidad definida y decisión en 90 días.
   - **Nurture**: falta algún dato o el plazo es mayor; programa un seguimiento en 30 días.
   - **Disqualify**: sin presupuesto, sin decisor accesible o sin necesidad.
3. Responde con un resumen en tres partes: datos BANT, clasificación y siguiente paso.
"""

SKILL_PITCH = """\
---
name: draft-pitch
description: Úsalo cuando el usuario quiera redactar un mensaje de prospección o un pitch de ventas.
---

# Redactar un pitch

1. Investiga qué hace la empresa y cuál puede ser su dolor.
2. Abre con un gancho específico (nunca un saludo genérico).
3. Propuesta de valor en una frase.
4. Prueba social breve (un cliente o un dato).
5. Cierra con una llamada a la acción de bajo esfuerzo.

Máximo **150 palabras**.
"""

PETICION_CALIFICAR = (
    "Califica este lead: una empresa de logística de 200 personas; la VP de Ventas es quien decide; "
    "tienen 45 000 € de presupuesto para un CRM; su problema es la visibilidad del pipeline; "
    "quieren implantarlo en el tercer trimestre."
)
PETICION_PITCH = "Escribe un mensaje de prospección en frío para una empresa de logística mediana."


def crear_skills(raiz: Path) -> None:
    """Crea en ``raiz/skills/`` los dos skills de la demo (un directorio por skill).

    Args:
        raiz: Directorio que hará de raíz del ``FilesystemBackend``.
    """
    for nombre, contenido in (("qualify-lead", SKILL_CALIFICAR), ("draft-pitch", SKILL_PITCH)):
        carpeta = raiz / "skills" / nombre  # el nombre del directorio debe coincidir con `name`
        carpeta.mkdir(parents=True)
        (carpeta / "SKILL.md").write_text(contenido, encoding="utf-8")


def demo_skills(modelo: Any) -> None:
    """Skills: el agente ve nombre+descripción y lee el ``SKILL.md`` solo cuando la tarea encaja."""
    titulo("Lección 2 · Skills (divulgación progresiva)")
    raiz = Path(tempfile.mkdtemp(prefix="m3_skills_"))
    try:
        crear_skills(raiz)
        agente = create_deep_agent(
            model=modelo,
            name="Sales_Assistant",
            backend=FilesystemBackend(root_dir=str(raiz), virtual_mode=True),
            skills=["/skills"],  # ruta DENTRO del backend
            system_prompt="Eres un asistente de ventas. Responde en español.",
        )
        for peticion in (PETICION_CALIFICAR, PETICION_PITCH):
            resultado = agente.invoke(pregunta(peticion), config=hilo_nuevo("skills"))
            activados = herramientas_leidas(resultado, "SKILL.md")
            print(f"\n👤 {peticion[:70]}…")
            print(f"📚 Skills activados (read_file de SKILL.md): {activados or 'ninguno'}")
            print("🤖", resultado["messages"][-1].text[:400])
    finally:
        shutil.rmtree(raiz, ignore_errors=True)


# =============================================================================
# 3. LECCIÓN 3 · MEMORIA
# =============================================================================
RUTA_MEMORIA = "/memories/AGENTS.md"

MEMORIA_SEMILLA = """\
# Guías del proyecto

## Estilo de código
- Usa anotaciones de tipo
- Prefiere pathlib.Path para operar con archivos

## Flujo de trabajo
- Ejecuta los tests con: pytest
- Linting: flake8
"""


def sembrar_memoria(store: InMemoryStore, namespace: tuple, texto: str) -> None:
    """Escribe ``/AGENTS.md`` en el almacén, bajo un namespace, como lo haría ``StoreBackend``.

    Args:
        store: Almacén en memoria (SOLO desarrollo; en producción, uno persistente).
        namespace: Tupla que identifica a quién pertenece la memoria.
        texto: Contenido del archivo de memoria.
    """
    store.put(namespace, "/AGENTS.md", create_file_data(texto))


def leer_memoria(store: InMemoryStore, namespace: tuple) -> str:
    """Devuelve el contenido guardado de ``/AGENTS.md`` bajo un namespace (o cadena vacía)."""
    elemento = store.get(namespace, "/AGENTS.md")
    return contenido_de(elemento.value) if elemento else ""


def espacio_usuario(runtime: Any) -> tuple:
    """Namespace por usuario dentro de un workspace: ``("memory", workspace_id, user_id)``."""
    return ("memory", runtime.context["workspace_id"], runtime.context["user_id"])


def espacio_equipo(runtime: Any) -> tuple:
    """Namespace solo por workspace (memoria compartida): ``("memory", workspace_id)``."""
    return ("memory", runtime.context["workspace_id"])


def crear_agente_con_memoria(modelo: Any, store: InMemoryStore, namespace: Callable[[Any], tuple]) -> Any:
    """Agente con memoria a largo plazo en ``/memories/`` (respaldada por un ``StoreBackend``).

    Args:
        modelo: Modelo de chat.
        store: Almacén donde viven los archivos de memoria.
        namespace: Función que decide el alcance (usuario, workspace…).

    Returns:
        Agente que carga ``/memories/AGENTS.md`` en su prompt (bloque ``<agent_memory>``).
    """
    return create_deep_agent(
        model=modelo,
        backend=CompositeBackend(
            default=StateBackend(),  # lo demás: archivos de trabajo del hilo
            routes={"/memories/": StoreBackend(namespace=namespace)},  # /memories/ → almacén persistente
        ),
        store=store,
        memory=[RUTA_MEMORIA],  # sin esto el archivo existe pero NO se carga como memoria
        system_prompt="Eres un asistente de programación. Responde en español y de forma breve.",
    )


def demo_memoria(modelo: Any) -> None:
    """Memoria a largo plazo: se usa en un hilo y se actualiza en otro con ``edit_file``."""
    titulo("Lección 3 · Memoria (memory=[...] + StoreBackend)")
    store = InMemoryStore()
    contexto = {"user_id": "u_alex", "workspace_id": "acme"}
    namespace = ("memory", contexto["workspace_id"], contexto["user_id"])
    sembrar_memoria(store, namespace, MEMORIA_SEMILLA)
    agente = crear_agente_con_memoria(modelo, store, espacio_usuario)

    # Invocación 1 (hilo A): la respuesta sale de <agent_memory>, sin llamar a ninguna tool.
    r1 = agente.invoke(pregunta("¿Qué herramienta de linting usamos en este proyecto?"), config=hilo_nuevo("mem-a"), context=contexto)
    print("🤖 (hilo A)", r1["messages"][-1].text)

    # Invocación 2 (hilo B, nuevo): el agente debe EDITAR el archivo de memoria.
    r2 = agente.invoke(
        pregunta("Recuerda que hemos cambiado de flake8 a ruff para el linting. Guárdalo en tu memoria."),
        config=hilo_nuevo("mem-b"),
        context=contexto,
    )
    print("🤖 (hilo B)", r2["messages"][-1].text)
    guardado = leer_memoria(store, namespace)
    print("\n📄 Contenido guardado en", RUTA_MEMORIA, "→")
    print(guardado)
    print("✅ La memoria menciona ruff:", "ruff" in guardado.lower())

    # Invocación 3 (hilo C, nuevo): la actualización ya aparece en <agent_memory>.
    r3 = agente.invoke(pregunta("¿Qué herramienta de linting usamos?"), config=hilo_nuevo("mem-c"), context=contexto)
    print("🤖 (hilo C)", r3["messages"][-1].text)


def demo_aislamiento(modelo: Any) -> None:
    """Dos usuarios del mismo workspace: cada uno con SU memoria (namespace con ``user_id``)."""
    titulo("Lección 3 · Aislamiento de memoria entre usuarios")
    store = InMemoryStore()
    ctx_a = {"user_id": "ana", "workspace_id": "huerto"}
    ctx_b = {"user_id": "bruno", "workspace_id": "huerto"}
    sembrar_memoria(store, ("memory", "huerto", "ana"), "# Riego\n- Los tomates de Ana se riegan cada 2 días\n")
    sembrar_memoria(store, ("memory", "huerto", "bruno"), "# Riego\n- Las lechugas de Bruno se riegan a diario\n")
    agente = crear_agente_con_memoria(modelo, store, espacio_usuario)

    for etiqueta, contexto in (("Ana", ctx_a), ("Bruno", ctx_b)):
        resultado = agente.invoke(pregunta("¿Cada cuánto riego mis plantas? Contesta solo con lo que sepas de mí."), config=hilo_nuevo("aisl"), context=contexto)
        print(f"🤖 ({etiqueta})", resultado["messages"][-1].text)

    agente.invoke(
        pregunta("Recuerda que mi albahaca necesita sol directo por la mañana."),
        config=hilo_nuevo("aisl"),
        context=ctx_a,
    )
    memoria_a = leer_memoria(store, ("memory", "huerto", "ana"))
    memoria_b = leer_memoria(store, ("memory", "huerto", "bruno"))
    print("\n🔒 ¿La nota nueva está en la memoria de Ana?   ", "albahaca" in memoria_a.lower())
    print("🔒 ¿La nota nueva se ha filtrado a la de Bruno?", "albahaca" in memoria_b.lower(), "(debe ser False)")


def demo_equipo(modelo: Any) -> None:
    """Memoria compartida de equipo: el namespace solo lleva el ``workspace_id``."""
    titulo("Lección 3 · Memoria compartida de equipo")
    store = InMemoryStore()
    sembrar_memoria(store, ("memory", "acme"), "# Convenciones del equipo\n- Los commits se escriben en español\n")
    agente = crear_agente_con_memoria(modelo, store, espacio_equipo)

    alice = {"user_id": "alice", "workspace_id": "acme"}
    bob = {"user_id": "bob", "workspace_id": "acme"}
    agente.invoke(pregunta("Recuerda que las ramas se nombran feature/<ticket>."), config=hilo_nuevo("equipo"), context=alice)
    print("📄 Memoria del equipo tras la petición de Alice:\n" + leer_memoria(store, ("memory", "acme")))

    respuesta = agente.invoke(pregunta("¿Cómo se nombran las ramas en este equipo?"), config=hilo_nuevo("equipo"), context=bob)
    print("🤖 (Bob)", respuesta["messages"][-1].text)
    print("ℹ️ Esperado: Bob no necesita llamar a ninguna tool (la memoria ya está en su prompt, <agent_memory>); comprueba el texto de su respuesta.")


# =============================================================================
# 4. PUNTO DE ENTRADA
# =============================================================================
DEMOS: Dict[str, Callable[[Any], None]] = {
    "sumarizacion": demo_sumarizacion,
    "offloading": demo_offloading,
    "skills": demo_skills,
    "memoria": demo_memoria,
    "aislamiento": demo_aislamiento,
    "equipo": demo_equipo,
}


def main(argumentos: Optional[List[str]] = None) -> None:
    """Ejecuta las demos pedidas por línea de comandos (sin argumentos: todas)."""
    argumentos = list(sys.argv[1:] if argumentos is None else argumentos)
    nombres = [a for a in argumentos if not a.startswith("--")]
    if not nombres or "todo" in nombres:
        nombres = list(DEMOS)
    desconocidas = [n for n in nombres if n not in DEMOS]
    if desconocidas:
        print(f"Demos desconocidas: {desconocidas}. Disponibles: {', '.join(DEMOS)}")
        sys.exit(2)

    modelo = crear_modelo()
    for nombre in nombres:
        DEMOS[nombre](modelo)


if __name__ == "__main__":
    main()

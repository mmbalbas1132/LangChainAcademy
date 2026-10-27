"""
EJEMPLO FINAL DEL MÓDULO 4 · Redacción con equipo de subagentes y revisión masiva
====================================================================================

Un único programa que reúne TODO lo explicado en el Módulo 4 del curso
«Introduction to Deep Agents»:

    Lección 1 · Planificación (write_todos) ..................... ``demo_planificacion``
                Delegación y aislamiento de contexto (task) ..... ``demo_delegacion``
                Modo fork (experimental) ........................ ``demo_fork``
    Lección 2 · Equipo de subagentes: boletín de ventas ......... ``demo_equipo``
                (mismo equipo con búsqueda web de Tavily) ....... ``demo_equipo_web``
    Lección 3 · Subagentes dinámicos: manuscrito corrupto ....... ``demo_dinamicos``

Requisitos
----------
* Clave del modelo en el ``.env`` de la raíz de LangChainAcademy
  (``ANTHROPIC_API_KEY`` por defecto; ver las constantes ``MODELO`` y ``MODELO_FUERTE``).
* Paquetes: deepagents, langchain, langchain-anthropic, langgraph, langchain-quickjs,
  markdown, nh3, python-dotenv. Para ``equipo-web``: tavily-python.
* ``Chinook.db`` en ``resources/`` (o en la carpeta ``resources/`` del curso 1) para
  ``delegacion`` y ``equipo``. Si falta, esas demos se omiten.
* Solo ``equipo-web``: ``TAVILY_API_KEY``. Si falta, la demo se omite.

Qué escribe en disco
--------------------
``equipo`` y ``equipo-web`` copian los archivos del estado del agente (el boletín en HTML
y las notas crudas de cada investigador) a la carpeta ``salida/`` junto a este archivo,
porque ``StateBackend`` no escribe nada en disco por sí solo (Lección 2).

Otro proveedor (por ejemplo, tu configuración con DeepSeek)
-----------------------------------------------------------
Cambia ``MODELO`` y ``MODELO_FUERTE`` por ``"deepseek:deepseek-chat"`` (requiere
``pip install langchain-deepseek`` y ``DEEPSEEK_API_KEY``). Los subagentes dinámicos
exigen que el modelo escriba JavaScript correcto para ``eval`` y use ``task()``: con
modelos pequeños es normal que falle (el curso usa un modelo barato pero capaz).

Uso (desde cualquier carpeta)
-----------------------------
    python 04-Modulo-4-Ejemplo-Final.py                     # todas (omite lo que falte)
    python 04-Modulo-4-Ejemplo-Final.py planificacion fork  # varias
    python 04-Modulo-4-Ejemplo-Final.py dinamicos --aprobar-eval   # pide aprobar el eval
    # demos: planificacion | delegacion | fork | equipo | equipo-web | dinamicos
"""

import json
import os
import sqlite3
import sys
import tempfile
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional
from uuid import uuid4

from dotenv import load_dotenv
from langchain.agents.middleware import TodoListMiddleware
from langchain.chat_models import init_chat_model
from langchain_core.tools import tool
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
# Modelo más capaz para quien coordina (editor y orquestador). El curso usa su
# ``strong_model`` (Sonnet); aquí se usa el identificador de Sonnet 5.5 de la API.
MODELO_FUERTE = "anthropic:claude-sonnet-5-5"

# Raíz del curso (este archivo vive en una subcarpeta): las rutas a recursos se
# calculan desde AQUÍ, así que el programa funciona lanzado desde cualquier carpeta.
RAIZ_CURSO = Path(__file__).resolve().parent.parent
CANDIDATAS_CHINOOK = [
    RAIZ_CURSO / "resources" / "Chinook.db",
    RAIZ_CURSO / "resources" / "chinook.db",
    RAIZ_CURSO.parent / "1- Introduction to LangChain - Python" / "resources" / "Chinook.db",
]
SALIDA = Path(__file__).resolve().parent / "salida"

GENEROS = ["Rock", "Latin", "Metal", "Alternative & Punk"]  # nombres tal cual están en Chinook


def crear_modelo(nombre: str = MODELO) -> Any:
    """Crea el modelo de chat a partir de una cadena ``"proveedor:modelo"``.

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


def hilo_nuevo(prefijo: str = "m4") -> Dict[str, Any]:
    """Configuración con un ``thread_id`` único (el estado del intérprete es por hilo)."""
    return {"configurable": {"thread_id": f"{prefijo}-{uuid4().hex[:8]}"}}


def estado_de(resultado: Any) -> Dict[str, Any]:
    """Devuelve el diccionario de estado, venga de ``invoke`` normal o de ``version="v2"``."""
    return resultado.value if hasattr(resultado, "value") else resultado


def contenido_de(archivo: Any) -> str:
    """Devuelve el texto de un archivo del estado (objeto con ``content``, cadena o lista de líneas)."""
    contenido = archivo.get("content", "") if isinstance(archivo, dict) else archivo
    return "\n".join(contenido) if isinstance(contenido, list) else str(contenido)


# =============================================================================
# 1. HERRAMIENTAS
# =============================================================================
@tool
def ventas_por_genero(genero: str) -> str:
    """Devuelve las pistas más rentables de un género de la tienda Chinook (JSON, solo lectura).

    Args:
        genero: Nombre exacto del género (por ejemplo, "Rock" o "Alternative & Punk").

    Returns:
        Lista JSON con pista, artista, ingresos y unidades vendidas (máximo 40), o un error.
    """
    ruta = buscar_chinook()
    if ruta is None:
        return json.dumps({"error": "No se encuentra Chinook.db"})
    consulta = (
        "SELECT t.Name AS pista, ar.Name AS artista, "
        "ROUND(SUM(il.UnitPrice * il.Quantity), 2) AS ingresos, SUM(il.Quantity) AS unidades "
        "FROM InvoiceLine il JOIN Track t ON t.TrackId = il.TrackId "
        "JOIN Album al ON al.AlbumId = t.AlbumId JOIN Artist ar ON ar.ArtistId = al.ArtistId "
        "JOIN Genre g ON g.GenreId = t.GenreId WHERE g.Name = ? "
        "GROUP BY t.TrackId ORDER BY ingresos DESC, unidades DESC LIMIT 40"
    )
    try:
        # mode=ro: la base de datos se abre en SOLO LECTURA.
        with sqlite3.connect(f"file:{ruta.as_posix()}?mode=ro", uri=True) as conexion:
            cursor = conexion.execute(consulta, (genero,))
            columnas = [c[0] for c in cursor.description]
            return json.dumps([dict(zip(columnas, fila)) for fila in cursor.fetchall()], ensure_ascii=False)
    except Exception as error:  # el agente lee el error y puede corregirse
        return json.dumps({"error": str(error)})


@tool
def internet_search(query: str, max_results: int = 5) -> str:
    """Busca en la web con Tavily y devuelve los resultados como JSON.

    Args:
        query: Consulta de búsqueda.
        max_results: Número máximo de resultados.

    Returns:
        Resultados en JSON o un mensaje de error (por ejemplo, si falta ``TAVILY_API_KEY``).
    """
    clave = os.getenv("TAVILY_API_KEY")
    if not clave:
        return json.dumps({"error": "Falta TAVILY_API_KEY"})
    try:
        from tavily import TavilyClient

        return json.dumps(TavilyClient(api_key=clave).search(query, max_results=max_results), ensure_ascii=False)
    except Exception as error:  # el agente lee el error y decide
        return json.dumps({"error": str(error)})


PLANTILLA_HTML = """<!doctype html>
<html lang="es"><head><meta charset="utf-8"><title>{title}</title>
<style>body{{font-family:system-ui,sans-serif;max-width:46rem;margin:2rem auto;padding:0 1rem;line-height:1.55}}
h1{{border-bottom:2px solid #444}}h2{{margin-top:2rem}}</style></head>
<body>{body}</body></html>
"""


@tool
def markdown_to_html(markdown_text: str, title: str = "Esta semana en la música") -> str:
    """Convierte un boletín en Markdown en una página HTML completa y con estilo.

    Args:
        markdown_text: Boletín en Markdown.
        title: Título de la página.

    Returns:
        Documento HTML completo.
    """
    import markdown as md
    import nh3

    cuerpo = md.markdown(markdown_text, extensions=["tables", "fenced_code"])
    cuerpo = nh3.clean(cuerpo)  # sanea: el texto puede venir de búsquedas web no confiables
    return PLANTILLA_HTML.format(title=title, body=cuerpo)  # la plantilla se considera confiable


# =============================================================================
# 2. LECCIÓN 1 · PLANIFICACIÓN Y DELEGACIÓN
# =============================================================================
def demo_planificacion(modelo: Any, fuerte: Any) -> None:
    """``write_todos``: la lista de tareas es opt-in y se activa con ``TodoListMiddleware``."""
    titulo("Lección 1 · Planificación (TodoListMiddleware → write_todos)")
    agente = create_deep_agent(
        model=modelo,
        middleware=[TodoListMiddleware()],
        system_prompt="Eres un coordinador. Para tareas de varios pasos, planifica con write_todos y ve marcando el progreso. Responde en español.",
    )
    resultado = agente.invoke(
        pregunta(
            "Prepara un plan en cuatro pasos para lanzar un boletín musical semanal "
            "(elegir géneros, recopilar datos, redactar, publicar) y ve marcando cada paso como completado."
        ),
        config=hilo_nuevo("todos"),
    )
    iconos = {"pending": "⬜", "in_progress": "🔄", "completed": "✅"}
    for tarea in resultado.get("todos", []):
        print(f"  {iconos.get(tarea.get('status'), '•')} {tarea.get('content')}")
    if not resultado.get("todos"):
        print("ℹ️ El modelo no llegó a usar write_todos: repite la ejecución o refuerza el prompt.")
    print("🤖", resultado["messages"][-1].text[:300])


def demo_delegacion(modelo: Any, fuerte: Any) -> None:
    """Delegación: el principal NO tiene la tool de datos; la tiene el subagente.

    Comprueba el aislamiento de contexto: el historial del principal solo contiene el
    resultado final del subagente (un ``ToolMessage`` de ``task``), no sus llamadas internas.
    """
    titulo("Lección 1 · Delegación y aislamiento de contexto (tool task)")
    if buscar_chinook() is None:
        print("⚠️ Demo omitida: no se encuentra Chinook.db.")
        return
    analista = {
        "name": "analista-ventas",
        "description": "Analiza las ventas de UN género musical de Chinook y devuelve un resumen conciso.",
        "system_prompt": (
            "Eres un analista de ventas. Usa ventas_por_genero con el género que te indiquen y devuelve "
            "SOLO un resumen de tres líneas: pista líder, artista líder e ingresos totales de las cinco primeras pistas. Español."
        ),
        "tools": [ventas_por_genero],  # sobrescribe: solo el subagente tiene esta tool
    }
    agente = create_deep_agent(
        model=fuerte,
        system_prompt="Eres un coordinador. Delegas el análisis de cada género con la tool task y no analizas datos tú. Responde en español.",
        subagents=[analista],
    )
    resultado = agente.invoke(
        pregunta("Delega en analista-ventas el análisis de los géneros Rock y Metal y compáralos en dos frases."),
        config=hilo_nuevo("deleg"),
    )
    mensajes = resultado["messages"]
    llamadas_task = [m for m in mensajes if m.type == "tool" and m.name == "task"]
    llamadas_datos = [m for m in mensajes if m.type == "tool" and m.name == "ventas_por_genero"]
    print(f"📨 Mensajes en el historial del principal: {len(mensajes)}")
    print(f"🧩 Resultados de subagentes recibidos (ToolMessage de task): {len(llamadas_task)}")
    print(f"🔒 Llamadas a ventas_por_genero visibles en el principal: {len(llamadas_datos)} (esperado: 0)")
    print("🤖", mensajes[-1].text[:400])


def demo_fork(modelo: Any, fuerte: Any) -> None:
    """Modo ``fork`` (experimental): el subagente ve la conversación del padre. Se compara con el aislado."""
    titulo("Lección 1 · Subagente aislado frente a fork (experimental)")
    conversacion = [
        {"role": "user", "content": "Mi proyecto se llama Alfa-7 y es un boletín musical."},
        {"role": "assistant", "content": "Entendido: Alfa-7, un boletín musical."},
        {"role": "user", "content": "Delega en el subagente revisor la pregunta: ¿cómo se llama el proyecto del que hablábamos? Dime lo que responda."},
    ]
    for modo in ("isolated", "fork"):
        revisor = {
            "name": "revisor",
            "description": "Responde preguntas sobre la conversación en curso.",
            "system_prompt": "Eres un revisor. Responde en español y en una frase. Si no sabes algo, dilo.",
            "mode": modo,
        }
        agente = create_deep_agent(model=modelo, subagents=[revisor])
        resultado = agente.invoke({"messages": conversacion}, config=hilo_nuevo("fork"))
        recibido = next((m for m in resultado["messages"] if m.type == "tool" and m.name == "task"), None)
        print(f"[{modo:8}] el subagente respondió: {str(recibido.content)[:200] if recibido else '(no delegó)'}")
    print("ℹ️ Esperado: el aislado no conoce «Alfa-7»; el fork sí (a costa de más contexto).")


# =============================================================================
# 3. LECCIÓN 2 · EQUIPO DE SUBAGENTES (BOLETÍN)
# =============================================================================
PERMISOS_INVESTIGADOR = [
    FilesystemPermission(operations=["read", "write"], paths=["/research/**"], mode="allow"),  # la excepción, PRIMERO
    FilesystemPermission(operations=["write"], paths=["/**"], mode="deny"),                    # lo demás: solo lectura
]
PERMISOS_EDITOR = [
    FilesystemPermission(operations=["write"], paths=["/research/**"], mode="deny"),  # lee la investigación, no la altera
]

TEMAS: Dict[str, Dict[str, str]] = {
    "ventas": {
        "titulo": "Lo más vendido esta semana en Chinook",
        "descripcion": "Investiga las ventas de un género musical de Chinook y escribe un segmento corto.",
        "prompt": (
            "Eres un analista de una tienda de música digital que prepara el boletín semanal.\n"
            "1. Llama UNA vez a ventas_por_genero con el género que te indiquen.\n"
            "2. Guarda la salida COMPLETA y literal con write_file('/research/<genero>/sources.md', ...). No la resumas.\n"
            "3. Solo después escribe un segmento breve (## <Género>, 80-120 palabras, en español) con la pista y el artista líderes.\n"
            "Devuelve SOLO el segmento terminado, sin datos crudos."
        ),
    },
    "web": {
        "titulo": "Esta semana en la música",
        "descripcion": "Investiga las novedades de un género musical en la web y escribe un segmento corto.",
        "prompt": (
            "Eres un periodista musical que investiga un género para el boletín semanal de un distribuidor online.\n"
            "1. Usa internet_search para buscar novedades del género (varias búsquedas).\n"
            "2. Guarda la salida COMPLETA y literal con write_file('/research/<genero>/sources.md', ...). No resumas ni recortes.\n"
            "3. Solo después escribe un segmento breve (## <Género>, 120-180 palabras, en español).\n"
            "Devuelve SOLO el segmento terminado, sin resultados crudos."
        ),
    },
}


def crear_equipo_boletin(modelo: Any, fuerte: Any, herramienta: Any, tema: str) -> Any:
    """Crea el editor (agente principal) y su equipo de investigadores.

    Un solo tipo de subagente (``genre-researcher``): el editor lo delega una vez por género.

    Args:
        modelo: Modelo barato de los investigadores.
        fuerte: Modelo del editor.
        herramienta: Tool de investigación (datos de Chinook o búsqueda web).
        tema: Clave de ``TEMAS`` (``"ventas"`` o ``"web"``).

    Returns:
        Agente editor listo para invocar.
    """
    config = TEMAS[tema]
    investigador = {
        "name": "genre-researcher",
        "description": config["descripcion"] + " Delega un género por llamada.",
        "system_prompt": config["prompt"],  # propio: nunca se hereda
        "tools": [herramienta],             # sobrescribe el conjunto heredado
        "model": modelo,                    # sobrescribe: modelo más barato
        "permissions": PERMISOS_INVESTIGADOR,  # sobrescribe: escritura acotada a /research/**
    }
    prompt_editor = (
        f"Eres el editor del boletín semanal «{config['titulo']}».\n"
        f"Géneros de esta semana: {', '.join(GENEROS)}.\n"
        "1. Para CADA género, delega en genre-researcher con la herramienta task, en paralelo, indicando la carpeta /research/<genero>/.\n"
        "2. Reúne los segmentos. NO investigues tú.\n"
        f"3. Ensambla un Markdown: título «# {config['titulo']}», una frase de introducción y una sección «## <Género>» por género.\n"
        "4. Llama a markdown_to_html y escribe el HTML en /output/newsletter.html.\n"
        "Responde en español."
    )
    return create_deep_agent(
        model=fuerte,
        tools=[markdown_to_html],  # tool que el investigador NO tiene
        system_prompt=prompt_editor,
        subagents=[investigador],
        permissions=PERMISOS_EDITOR,
    )


def exportar_archivos(resultado: Dict[str, Any], destino: Path) -> List[Path]:
    """Copia a disco los archivos del estado (``StateBackend`` no escribe nada por sí solo).

    Args:
        resultado: Respuesta del agente (con la clave ``files``).
        destino: Carpeta raíz de la exportación.

    Returns:
        Rutas de los archivos escritos.
    """
    escritos: List[Path] = []
    for ruta_virtual, archivo in resultado.get("files", {}).items():
        objetivo = destino / ruta_virtual.lstrip("/")
        objetivo.parent.mkdir(parents=True, exist_ok=True)
        objetivo.write_text(contenido_de(archivo), encoding="utf-8")
        escritos.append(objetivo)
    return escritos


def ejecutar_boletin(modelo: Any, fuerte: Any, herramienta: Any, tema: str) -> None:
    """Genera el boletín, lo exporta a ``salida/`` y mide la cuarentena de contexto."""
    agente = crear_equipo_boletin(modelo, fuerte, herramienta, tema)
    resultado = agente.invoke(pregunta("Genera el boletín de esta semana."), config=hilo_nuevo("boletin"))
    destino = SALIDA / tema
    escritos = exportar_archivos(resultado, destino)
    print(f"📂 Archivos copiados del estado a {destino}:")
    for ruta in escritos:
        print(f"   {ruta.relative_to(destino)}  ({ruta.stat().st_size} bytes)")
    crudo = sum(len(contenido_de(a)) for r, a in resultado.get("files", {}).items() if r.startswith("/research/"))
    segmentos = sum(len(str(m.content)) for m in resultado["messages"] if m.type == "tool" and m.name == "task")
    print(f"🧪 Cuarentena de contexto: notas crudas en archivos = {crudo} caracteres; "
          f"lo que recibió el editor de los subagentes = {segmentos} caracteres")
    print("🤖", resultado["messages"][-1].text[:300])


def demo_equipo(modelo: Any, fuerte: Any) -> None:
    """Equipo de investigadores (uno por género) con datos reales de ventas de Chinook."""
    titulo("Lección 2 · Equipo de subagentes: boletín de ventas (Chinook)")
    if buscar_chinook() is None:
        print("⚠️ Demo omitida: no se encuentra Chinook.db.")
        return
    ejecutar_boletin(modelo, fuerte, ventas_por_genero, "ventas")


def demo_equipo_web(modelo: Any, fuerte: Any) -> None:
    """El mismo equipo con la búsqueda web de Tavily (la versión del curso)."""
    titulo("Lección 2 · Equipo de subagentes: boletín con búsqueda web (Tavily)")
    if not os.getenv("TAVILY_API_KEY"):
        print("⚠️ Demo omitida: falta TAVILY_API_KEY.")
        return
    ejecutar_boletin(modelo, fuerte, internet_search, "web")


# =============================================================================
# 4. LECCIÓN 3 · SUBAGENTES DINÁMICOS
# =============================================================================
NOMBRES = ["Laertes", "Casandra", "Hécuba", "Néstor", "Pentesilea", "Eumeo", "Tiresias", "Dido"]
FRASES = [
    "{n} cruzó la llanura al amanecer con la lanza al hombro.",
    "Los heraldos anunciaron que el consejo se reuniría al caer la tarde.",
    "{n} ofreció un cordero a los dioses antes de partir.",
    "El viento del norte hinchó las velas y las naves salieron del puerto.",
    "Una nube de polvo cubrió el campamento durante toda la mañana.",
    "{n} escuchó en silencio el relato del anciano junto al fuego.",
    "Las mujeres tejían en el patio mientras los hombres afilaban las espadas.",
    "El río bajaba crecido y nadie se atrevió a vadearlo hasta el mediodía.",
    "{n} guardó el escudo en la tienda y se tendió a descansar.",
    "Al caer la noche, los vigías encendieron las hogueras de la muralla.",
    "Un mensajero llegó a caballo con noticias del rey.",
    "{n} contó las naves una a una y no halló ninguna perdida.",
]
# Capítulo → frases ANACRÓNICAS insertadas (la «clave» de autoevaluación).
ANACRONISMOS: Dict[int, List[str]] = {
    2: ["Sacó el teléfono móvil y consultó el mapa antes de cruzar el puente."],
    4: ["Compró un café en la máquina expendedora junto a la muralla.",
        "Preparó un espresso con la cafetera de espresso de la tienda."],
    6: ["Publicó una foto de la batalla en sus redes sociales."],
    7: ["Esperó a que el semáforo se pusiera en verde para entrar en la ciudad."],
}
PALABRAS_CLAVE = ["teléfono móvil", "máquina expendedora", "cafetera de espresso", "redes sociales", "semáforo"]
NUM_CAPITULOS = 8


def generar_manuscrito() -> str:
    """Genera un manuscrito sintético de 8 capítulos con frases anacrónicas insertadas.

    Cada capítulo empieza con el encabezado ``=== CAPÍTULO N ===`` (como los libros del
    laboratorio original empiezan con ``=== EPIC BOOK N ===``).

    Returns:
        Texto completo del manuscrito.
    """
    bloques: List[str] = []
    for capitulo in range(1, NUM_CAPITULOS + 1):
        frases = [FRASES[(capitulo * 3 + k) % len(FRASES)].format(n=NOMBRES[(capitulo + k) % len(NOMBRES)]) for k in range(8)]
        for desplazamiento, intrusa in enumerate(ANACRONISMOS.get(capitulo, [])):
            frases.insert(4 + desplazamiento, intrusa)
        bloques.append(f"=== CAPÍTULO {capitulo} ===\n" + "\n".join(frases))
    return "\n\n".join(bloques) + "\n"


PROMPT_ORQUESTADOR = (
    "Eres un editor que revisa un manuscrito corrupto: alguien insertó frases ANACRÓNICAS "
    "(objetos o tecnología que no existían en la época de la historia). El manuscrito está en "
    "/manuscrito.txt y NO debes leerlo entero.\n"
    "1. Usa grep para localizar los encabezados «=== CAPÍTULO» y sus números de línea.\n"
    "2. En el intérprete (eval) construye la lista de capítulos con su rango de líneas.\n"
    "3. Despacha UN escáner por capítulo con task() (subagentType: escaner-capitulos), en paralelo y por lotes de 10, "
    "indicando el archivo y el rango de líneas que debe leer.\n"
    "4. Reúne los hallazgos y entrégalos agrupados por capítulo, con la frase literal. Responde en español."
)
PROMPT_ESCANER = (
    "Eres un escáner de capítulos. Lee SOLO el rango de líneas que te indican de /manuscrito.txt "
    "(read_file con offset y limit) y devuelve únicamente las frases anacrónicas que encuentres, "
    "citadas literalmente, o «ninguna». Sé breve. Responde en español."
)
PETICION_DINAMICOS = "Ejecuta un workflow que encuentre todas las frases anacrónicas del manuscrito y dime en qué capítulo está cada una."


def decisor_automatico(peticion: Dict[str, Any]) -> Dict[str, Any]:
    """Aprueba la petición mostrando antes el código que se va a ejecutar (modo ``--aprobar-eval``)."""
    codigo = str(peticion["args"].get("code", ""))
    print(f"  ⏸ Se pide aprobar `{peticion['name']}`. Código (inicio): {codigo[:160]!r}")
    return {"type": "approve"}


def demo_dinamicos(modelo: Any, fuerte: Any, aprobar_eval: bool = False) -> None:
    """Subagentes dinámicos: el código (no la memoria del modelo) garantiza cubrir todos los capítulos.

    Args:
        modelo: Modelo barato de los escáneres.
        fuerte: Modelo del orquestador.
        aprobar_eval: Si es ``True``, exige aprobación humana ANTES de ejecutar ``eval``
            (``interrupt_on`` no cubre las ``task()`` que ocurren dentro del script).
    """
    titulo("Lección 3 · Subagentes dinámicos (CodeInterpreterMiddleware + task())")
    from langchain_quickjs import CodeInterpreterMiddleware

    raiz = Path(tempfile.mkdtemp(prefix="m4_manuscrito_"))
    try:
        (raiz / "manuscrito.txt").write_text(generar_manuscrito(), encoding="utf-8")
        escaner = {
            "name": "escaner-capitulos",
            "description": "Lee un rango de líneas del manuscrito y devuelve las frases anacrónicas.",
            "system_prompt": PROMPT_ESCANER,
            "model": modelo,
        }
        extra: Dict[str, Any] = {}
        if aprobar_eval:  # la gobernanza hay que ponerla en `eval`, no en `task`
            extra = {"checkpointer": MemorySaver(), "interrupt_on": {"eval": {"allowed_decisions": ["approve", "reject"]}}}
        agente = create_deep_agent(
            model=fuerte,
            system_prompt=PROMPT_ORQUESTADOR,
            backend=FilesystemBackend(root_dir=str(raiz), virtual_mode=True),
            permissions=[FilesystemPermission(operations=["write"], paths=["/**"], mode="deny")],  # solo lectura
            middleware=[CodeInterpreterMiddleware()],  # subagents=True por defecto
            subagents=[escaner],
            **extra,
        )
        config = hilo_nuevo("dinamicos")
        print(f"📖 Manuscrito de {NUM_CAPITULOS} capítulos con {sum(len(v) for v in ANACRONISMOS.values())} frases anacrónicas insertadas.")
        if aprobar_eval:
            resultado = agente.invoke(pregunta(PETICION_DINAMICOS), config=config, version="v2")
            while resultado.interrupts:
                decisiones = [decisor_automatico(p) for p in resultado.interrupts[0].value["action_requests"]]
                resultado = agente.invoke(Command(resume={"decisions": decisiones}), config=config, version="v2")
        else:
            resultado = agente.invoke(pregunta(PETICION_DINAMICOS), config=config)
        estado = estado_de(resultado)
        respuesta = estado["messages"][-1].text
        print("🤖", respuesta[:600])
        evals = sum(1 for m in estado["messages"] for c in (getattr(m, "tool_calls", []) or []) if c["name"] == "eval")
        print(f"📊 Llamadas a eval del orquestador: {evals}")
        halladas = [p for p in PALABRAS_CLAVE if p in respuesta.lower()]
        print(f"✅ Autoevaluación: {len(halladas)}/{len(PALABRAS_CLAVE)} anacronismos mencionados "
              "(puede ser menor: es un límite de recuerdo del modelo, no un capítulo omitido)")
    finally:
        import shutil

        shutil.rmtree(raiz, ignore_errors=True)


# =============================================================================
# 5. PUNTO DE ENTRADA
# =============================================================================
DEMOS: Dict[str, Callable[..., None]] = {
    "planificacion": demo_planificacion,
    "delegacion": demo_delegacion,
    "fork": demo_fork,
    "equipo": demo_equipo,
    "equipo-web": demo_equipo_web,
    "dinamicos": demo_dinamicos,
}


def main(argumentos: Optional[List[str]] = None) -> None:
    """Ejecuta las demos pedidas por línea de comandos (sin argumentos: todas)."""
    argumentos = list(sys.argv[1:] if argumentos is None else argumentos)
    aprobar_eval = "--aprobar-eval" in argumentos
    nombres = [a for a in argumentos if not a.startswith("--")]
    if not nombres or "todo" in nombres:
        nombres = list(DEMOS)
    desconocidas = [n for n in nombres if n not in DEMOS]
    if desconocidas:
        print(f"Demos desconocidas: {desconocidas}. Disponibles: {', '.join(DEMOS)}")
        sys.exit(2)

    modelo = crear_modelo()
    fuerte = crear_modelo(MODELO_FUERTE)
    for nombre in nombres:
        if nombre == "dinamicos":
            demo_dinamicos(modelo, fuerte, aprobar_eval=aprobar_eval)
        else:
            DEMOS[nombre](modelo, fuerte)


if __name__ == "__main__":
    main()

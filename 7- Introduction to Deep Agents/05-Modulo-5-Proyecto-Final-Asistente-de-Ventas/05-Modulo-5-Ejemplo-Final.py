"""
EJEMPLO FINAL DEL MÓDULO 5 · Asistente de ventas de Chinook (despliegue local, MCP y subagentes asíncronos)
============================================================================================================

Un único programa que reúne TODO lo explicado en el Módulo 5 del curso
«Introduction to Deep Agents»:

    Lección 2 · Despliegue local con ``langgraph dev`` + SDK ..... ``demo_servidor``
    Lección 3 · Asistente de ventas (en el mismo proceso) ........ ``demo_asistente``
                Boletín semanal con investigación web ............ ``demo_asistente_boletin``
                El mismo asistente servido por HTTP .............. ``demo_asistente_http``
    Lección 4 · Subagentes asíncronos (dos despliegues) .......... ``demo_asincrono``
    Lección 5 · Asistente avanzado: boletín asíncrono ............ ``demo_avanzado``
                Sandbox de LangSmith por hilo (de pago) .......... ``demo_sandbox``

El asistente es un ÚNICO deep agent para Jane Peacock (Sales Support Agent): lee solicitudes de
cotización de una bandeja simulada (servidor MCP local), consulta la base Chinook, calcula con el
intérprete, hace revisar la cotización, redacta borradores que Jane aprueba, escribe un boletín
semanal y genera un informe de su territorio. Su comportamiento está sobre todo en TEXTO
(``AGENTS.md`` y ``skills/``), que el programa genera en una carpeta de proyecto.

Requisitos
----------
* Clave del modelo en el ``.env`` de la raíz de LangChainAcademy
  (``ANTHROPIC_API_KEY`` por defecto; ver las constantes ``MODELO`` y ``MODELO_FUERTE``).
* Paquetes: deepagents, langchain, langgraph, langgraph-sdk, langgraph-cli[inmem],
  langchain-mcp-adapters, mcp, langchain-quickjs, langchain-anthropic, matplotlib,
  markdown, nh3, python-dotenv. Para el boletín: tavily-python. Para el sandbox: langsmith.
* Importante para ``langgraph dev``: las importaciones pesadas están al principio del archivo porque
  el servidor prohíbe las llamadas bloqueantes (importar un módulo lee disco) dentro de la fábrica asíncrona.
* ``Chinook.db`` en ``resources/`` (o en la carpeta ``resources/`` del curso 1). Si falta,
  las demos del asistente se omiten.
* ``TAVILY_API_KEY`` solo para las demos con investigación web (si falta, se omiten).
* ``LANGSMITH_API_KEY`` con plan Plus o superior solo para ``sandbox`` (se factura).
* Puertos libres 2024 y 2025 (o define ``M5_PUERTO_PRINCIPAL`` y ``M5_PUERTO_ESPECIALISTA``).

Qué escribe en disco
--------------------
Todo en una carpeta TEMPORAL que se borra al terminar (proyecto, copia de la base de datos,
bandeja de entrada simulada, entregables). La base Chinook original NUNCA se modifica: el
asistente trabaja sobre una copia. Para conservar un proyecto y lanzarlo a mano:
``python 05-Modulo-5-Ejemplo-Final.py crear-proyecto MI_CARPETA``.

Otro proveedor (por ejemplo, tu configuración con DeepSeek)
-----------------------------------------------------------
Cambia ``MODELO`` y ``MODELO_FUERTE`` por ``"deepseek:deepseek-chat"`` (requiere
``pip install langchain-deepseek`` y ``DEEPSEEK_API_KEY``). El flujo completo exige un modelo
capaz de encadenar muchas llamadas a herramientas y subagentes: con modelos pequeños es normal
que falle.

Uso (desde cualquier carpeta)
-----------------------------
    python 05-Modulo-5-Ejemplo-Final.py                       # las demos por defecto
    python 05-Modulo-5-Ejemplo-Final.py servidor asincrono    # solo estas
    python 05-Modulo-5-Ejemplo-Final.py asistente --interactivo   # tú apruebas o rechazas
    python 05-Modulo-5-Ejemplo-Final.py crear-proyecto MI_CARPETA [--avanzado]
    python 05-Modulo-5-Ejemplo-Final.py detener-sandboxes     # borra sandboxes de las demos
    # demos: servidor | asistente | asistente-boletin | asistente-http | asincrono
    #        (opt-in: avanzado | sandbox)
"""

import asyncio
import contextlib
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
from langchain_core.runnables import RunnableConfig
from langchain_core.tools import tool
from langchain_mcp_adapters.client import MultiServerMCPClient
from langchain_quickjs import CodeInterpreterMiddleware
from langgraph.checkpoint.memory import MemorySaver
from langgraph.types import Command
from langgraph_sdk.runtime import ServerRuntime

from deepagents import AsyncSubAgent, FilesystemPermission, create_deep_agent
from deepagents.backends import FilesystemBackend, StateBackend
from deepagents.middleware import MemoryMiddleware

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
# Modelo más capaz para quien coordina y revisa. El curso usa su ``strong_model`` (Sonnet);
# aquí se usa el identificador de Sonnet 5.5 de la API.
MODELO_FUERTE = "anthropic:claude-sonnet-5-5"

# Puertos (como en el curso: 2024 y 2025). Si alguno está ocupado en tu máquina, cámbialo sin tocar
# el código con las variables de entorno M5_PUERTO_PRINCIPAL y M5_PUERTO_ESPECIALISTA.
PUERTO_PRINCIPAL = int(os.getenv("M5_PUERTO_PRINCIPAL", "2024"))  # puerto por defecto de ``langgraph dev``
PUERTO_ESPECIALISTA = int(os.getenv("M5_PUERTO_ESPECIALISTA", "2025"))  # segundo despliegue de la Lección 4
RETARDO_ANALISIS = 20  # segundos que tarda la herramienta lenta del especialista (como en el curso)
ESPERA_BOLETIN = int(os.getenv("M5_ESPERA_BOLETIN", "90"))  # segundos que espera la demo «avanzado» al boletín
ID_REPRESENTANTE = 3  # Jane Peacock: ``Customer.SupportRepId = 3``
GENEROS_BOLETIN = ["Rock", "Latin", "Metal", "Alternative & Punk"]  # nombres tal cual están en Chinook

# Raíz del curso (este archivo vive en una subcarpeta): las rutas a recursos se
# calculan desde AQUÍ, así que el programa funciona lanzado desde cualquier carpeta.
RAIZ_CURSO = Path(__file__).resolve().parent.parent
CANDIDATAS_CHINOOK = [
    RAIZ_CURSO / "resources" / "Chinook.db",
    RAIZ_CURSO / "resources" / "chinook.db",
    RAIZ_CURSO.parent / "1- Introduction to LangChain - Python" / "resources" / "Chinook.db",
]
ESTE_ARCHIVO = Path(__file__).resolve()

APROBAR_EDITAR_RECHAZAR = {"allowed_decisions": ["approve", "edit", "reject"]}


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


def hilo_nuevo(prefijo: str = "m5") -> Dict[str, Any]:
    """Configuración con un ``thread_id`` único (el estado y las pausas son por hilo)."""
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


# =============================================================================
# 1. HERRAMIENTAS (se asignan a quien las necesita, como en el curso: tools/)
# =============================================================================
def crear_herramientas_bd(ruta_db: Path) -> Tuple[Any, Any, Any]:
    """Crea las tres herramientas de base de datos del ``chinook-analyst`` sobre ``ruta_db``.

    Args:
        ruta_db: Ruta de la copia de trabajo de ``Chinook.db``.

    Returns:
        Tupla ``(query_chinook, introspect_schema, add_customer)``.
    """

    @tool
    def query_chinook(sql: str) -> str:
        """Ejecuta UNA consulta SELECT (solo lectura) sobre la base de datos Chinook.

        Args:
            sql: Consulta SQL de SQLite que empiece por SELECT o WITH.

        Returns:
            Filas en JSON (máximo 200) o un mensaje de error.
        """
        consulta = sql.strip().rstrip(";")
        if not consulta.lower().startswith(("select", "with")) or ";" in consulta:
            return "Error: solo se admite una única consulta SELECT."
        try:
            conexion = sqlite3.connect(f"file:{ruta_db}?mode=ro", uri=True)  # modo solo lectura
            try:
                cursor = conexion.execute(consulta)
                columnas = [c[0] for c in cursor.description]
                filas = [dict(zip(columnas, fila)) for fila in cursor.fetchmany(200)]
            finally:
                conexion.close()
        except sqlite3.Error as error:
            return f"Error de SQLite: {error}"
        return json.dumps(filas, ensure_ascii=False, default=str)

    @tool
    def introspect_schema() -> str:
        """Lista las tablas de Chinook con sus columnas.

        Returns:
            Texto con una línea por tabla: ``Tabla(col1, col2, ...)``.
        """
        conexion = sqlite3.connect(f"file:{ruta_db}?mode=ro", uri=True)
        try:
            tablas = [f[0] for f in conexion.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name")]
            lineas = []
            for tabla in tablas:
                columnas = [c[1] for c in conexion.execute(f'PRAGMA table_info("{tabla}")')]
                lineas.append(f"{tabla}({', '.join(columnas)})")
        finally:
            conexion.close()
        return "\n".join(lineas)

    @tool
    def add_customer(first_name: str, last_name: str, email: str) -> str:
        """Da de alta un cliente nuevo en la cartera de Jane (ESCRIBE en la base de datos).

        Args:
            first_name: Nombre de pila.
            last_name: Apellidos.
            email: Correo electrónico del cliente.

        Returns:
            Confirmación con el identificador asignado.
        """
        conexion = sqlite3.connect(ruta_db)
        try:
            nuevo_id = conexion.execute("SELECT COALESCE(MAX(CustomerId), 0) + 1 FROM Customer").fetchone()[0]
            conexion.execute(
                "INSERT INTO Customer (CustomerId, FirstName, LastName, Email, SupportRepId) VALUES (?, ?, ?, ?, ?)",
                (nuevo_id, first_name, last_name, email, ID_REPRESENTANTE),
            )
            conexion.commit()
        finally:
            conexion.close()
        return f"Cliente creado con CustomerId={nuevo_id} y SupportRepId={ID_REPRESENTANTE}."

    return query_chinook, introspect_schema, add_customer


@tool
def markdown_to_html(markdown_text: str, title: str = "Esta semana en la música") -> str:
    """Convierte un texto en Markdown en una página HTML completa.

    Args:
        markdown_text: Contenido en Markdown.
        title: Título de la página.

    Returns:
        Documento HTML completo (el cuerpo se sanea: los scripts desaparecen).
    """
    import markdown as md
    import nh3

    cuerpo = nh3.clean(md.markdown(markdown_text, extensions=["tables", "fenced_code"]))
    return (
        f'<!doctype html><html lang="es"><head><meta charset="utf-8"><title>{title}</title></head>'
        f"<body>{cuerpo}</body></html>"
    )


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
    from tavily import TavilyClient

    return json.dumps(TavilyClient(api_key=clave).search(query, max_results=max_results), ensure_ascii=False)


def crear_herramienta_grafico(carpeta_salida: Path) -> Any:
    """Crea la herramienta ``render_pie_chart`` que guarda el PNG en ``carpeta_salida``.

    Args:
        carpeta_salida: Carpeta real (``outputs/`` del proyecto) donde se guardan los gráficos.

    Returns:
        Herramienta de LangChain lista para el agente principal.
    """

    @tool
    def render_pie_chart(labels: List[str], values: List[float], title: str, filename: str = "territory_chart.png") -> str:
        """Dibuja un gráfico circular y lo guarda como PNG en /outputs/.

        Args:
            labels: Etiquetas de cada porción.
            values: Valores numéricos (mismo número que etiquetas).
            title: Título del gráfico.
            filename: Nombre del archivo PNG.

        Returns:
            Ruta virtual del PNG creado o un mensaje de error.
        """
        if len(labels) != len(values) or not values:
            return "Error: labels y values deben tener la misma longitud y no estar vacíos."
        import matplotlib

        matplotlib.use("Agg")  # sin ventana: solo genera el archivo
        import matplotlib.pyplot as plt

        nombre = Path(filename).name
        carpeta_salida.mkdir(parents=True, exist_ok=True)
        figura, eje = plt.subplots(figsize=(7, 7))
        eje.pie(values, labels=labels, autopct="%1.1f%%", startangle=90)
        eje.set_title(title)
        figura.savefig(carpeta_salida / nombre, dpi=120, bbox_inches="tight")
        plt.close(figura)
        return f"/outputs/{nombre}"

    return render_pie_chart


# =============================================================================
# 2. SERVIDOR DE CORREO SIMULADO (MCP) — este mismo archivo actúa de servidor
# =============================================================================
def servir_correo(ruta_bandeja: Path) -> None:
    """Arranca un servidor MCP (transporte stdio) con una bandeja de entrada simulada.

    Las herramientas leen y escriben ``ruta_bandeja`` (JSON con ``messages`` y ``drafts``).
    NO se conecta a ningún correo real. Se lanza con ``--servidor-correo RUTA``.

    Args:
        ruta_bandeja: Archivo JSON de la bandeja simulada.
    """
    from mcp.server.fastmcp import FastMCP

    servidor = FastMCP("mock-mail", log_level="WARNING")  # sin ruido de registro en la consola

    def cargar() -> Dict[str, Any]:
        return json.loads(ruta_bandeja.read_text(encoding="utf-8"))

    @servidor.tool()
    def mail_list_messages() -> str:
        """Lista los mensajes de la bandeja de entrada (id, remitente, asunto)."""
        return json.dumps(
            [{"id": m["id"], "from": m["from"], "subject": m["subject"]} for m in cargar()["messages"]],
            ensure_ascii=False,
        )

    @servidor.tool()
    def mail_read_message(message_id: str) -> str:
        """Devuelve el contenido completo de un mensaje de la bandeja.

        Args:
            message_id: Identificador devuelto por mail_list_messages.
        """
        for mensaje in cargar()["messages"]:
            if mensaje["id"] == message_id:
                return json.dumps(mensaje, ensure_ascii=False)
        return f"No existe el mensaje {message_id}"

    @servidor.tool()
    def mail_create_draft(to: str, subject: str, body: str, in_reply_to: str = "") -> str:
        """Guarda un borrador de respuesta (NO lo envía).

        Args:
            to: Destinatario.
            subject: Asunto.
            body: Cuerpo del mensaje.
            in_reply_to: Identificador del mensaje al que responde.
        """
        datos = cargar()
        borrador = {"id": f"d{len(datos['drafts']) + 1}", "to": to, "subject": subject, "body": body, "in_reply_to": in_reply_to}
        datos["drafts"].append(borrador)
        ruta_bandeja.write_text(json.dumps(datos, ensure_ascii=False, indent=2), encoding="utf-8")
        return f"Borrador {borrador['id']} guardado (no enviado)."

    servidor.run(transport="stdio")


def config_servidor_correo(ruta_bandeja: Path) -> Dict[str, Any]:
    """Configuración de ``MultiServerMCPClient`` para el correo simulado (proceso hijo por stdio).

    El curso usa el transporte ``streamable-http`` en el puerto 5002 y ``start.sh``; aquí se usa
    ``stdio`` para no ocupar puertos ni necesitar un script aparte.

    Args:
        ruta_bandeja: Archivo JSON de la bandeja simulada.

    Returns:
        Diccionario ``{nombre: configuración}`` para ``MultiServerMCPClient``.
    """
    return {
        "mock-mail": {
            "transport": "stdio",
            "command": sys.executable,
            "args": [str(ESTE_ARCHIVO), "--servidor-correo", str(ruta_bandeja)],
        }
    }


async def descubrir_herramientas_correo(ruta_bandeja: Path) -> List[Any]:
    """Descubre en vivo las herramientas MCP del correo (el motivo de ``make_graph``).

    Args:
        ruta_bandeja: Archivo JSON de la bandeja simulada.

    Returns:
        Lista de herramientas de LangChain generadas desde el servidor MCP.
    """
    return await MultiServerMCPClient(config_servidor_correo(ruta_bandeja)).get_tools()


# =============================================================================
# 3. EL PROYECTO: comportamiento en TEXTO (AGENTS.md + skills) y configuración
# =============================================================================
AGENTS_MD = """# Manual de operaciones · Asistente de ventas de Chinook

## Quién soy y para quién trabajo
Trabajo para **Jane Peacock**, Sales Support Agent de Chinook (distribuidora online de música).
Su cartera de clientes («book of business») son los clientes con `Customer.SupportRepId = 3`.

## Reglas
1. **Nunca envío correos**: solo creo borradores y Jane los aprueba antes de guardarse.
2. Todo importe, subtotal, descuento o total se calcula con la herramienta `eval` (intérprete),
   nunca de cabeza ni «a ojo».
3. Los datos de clientes y precios salen de la base Chinook a través del subagente
   `chinook-analyst`. No invento cifras ni clientes.
4. Dar de alta un cliente nuevo exige la aprobación de Jane (la pide el sistema).
5. Los entregables van a `/outputs/` y el registro de cotizaciones a `/quotes/registro.md`.
6. Escribo en español de España. Moneda: USD.

## Política de descuentos por volumen (ficticia: solo para este ejemplo)
| Unidades en total en la cotización | Descuento |
|---|---|
| menos de 50 | 0 % |
| de 50 a 99 | 5 % |
| 100 o más | 10 % |

## Subagentes
- `inbox-manager`: lee la bandeja y crea borradores de respuesta.
- `chinook-analyst`: consulta la base de datos (y da de alta clientes con aprobación).
- `quote-reviewer`: revisa una cotización antes de redactar la respuesta.
- `genre-researcher` (solo si hay clave de Tavily): investiga un género para el boletín.
"""

SKILL_RFQ = """---
name: rfq-quote
description: Procesa solicitudes de cotización (RFQ) de la bandeja de entrada de Jane, calcula el presupuesto y deja un borrador de respuesta para su aprobación.
---

# Playbook · Cotización de una RFQ

1. Pide al subagente `inbox-manager` que liste la bandeja y lea cada solicitud de cotización
   (remitente, asunto y cuerpo).
2. Por cada RFQ, pide al `chinook-analyst`: (a) si el remitente es cliente (por correo) y de
   quién es; (b) el `TrackId` y el `UnitPrice` de cada pista pedida (si hay varias con el mismo
   nombre, usa la de menor `TrackId`). Si el remitente NO es cliente, pide dar de alta a la persona.
3. Calcula con `eval`: total de línea = cantidad × precio; unidades totales; descuento según el
   manual; total final. Redondea a 2 decimales.
4. Pide al `quote-reviewer` que revise la cotización (cliente correcto, precios, descuento).
5. Pide al `inbox-manager` que cree el borrador de respuesta (en español, con tabla de líneas y total).
6. Añade una línea por cotización a `/quotes/registro.md` (cliente, total, estado «borrador»).
7. Resume a Jane qué has hecho con cada RFQ.
"""

SKILL_BOLETIN = """---
name: weekly-newsletter
description: Escribe el boletín semanal «Esta semana en la música» con un investigador por género en paralelo y lo guarda como HTML.
---

# Playbook · Boletín semanal

1. Si no existe el subagente `genre-researcher`, avisa a Jane de que falta la clave de búsqueda web y para.
2. Lanza **a la vez** un `genre-researcher` por género: Rock, Latin, Metal y Alternative & Punk
   (uno por llamada a `task`, indicando la carpeta `/research/<género>/`).
3. Reúne los cuatro segmentos devueltos (no investigues tú) y ensambla un Markdown: título,
   una frase de introducción y una sección `##` por género.
4. Convierte el Markdown con `markdown_to_html` y escribe el resultado en `/outputs/newsletter.html`.
5. Indica a Jane la ruta del archivo.
"""

SKILL_BOLETIN_ASINCRONO = """---
name: weekly-newsletter
description: Escribe el boletín semanal delegando en el subagente asíncrono newsletter-agent, que trabaja en segundo plano.
---

# Playbook · Boletín semanal (asíncrono)

1. Llama **una sola vez** a `start_async_task` con `subagent_type="newsletter-agent"` y los géneros
   (Rock, Latin, Metal, Alternative & Punk) en `description`. Informa a Jane del `task_id` y
   devuélvele el control. **No sondees**: no llames a `check_async_task` por tu cuenta.
2. Cuando Jane pregunte por el boletín, usa `list_async_tasks()` para recuperar el identificador y
   luego `check_async_task(task_id)`.
3. Si no ha terminado, informa del estado. Si terminó con éxito, escribe el HTML devuelto en
   `/outputs/newsletter.html` e indica la ruta.
"""

SKILL_TERRITORIO = """---
name: territory-report
description: Genera el informe del territorio de Jane (ingresos por país, mejores clientes y mezcla de géneros) con un gráfico.
---

# Playbook · Informe de territorio

1. Pide al `chinook-analyst`, solo para clientes con `SupportRepId = 3`: ingresos totales por país,
   los cinco clientes con más gasto y el ingreso por género (top 6).
2. Calcula con `eval` los porcentajes sobre el total.
3. Llama a `render_pie_chart` con los ingresos por país (título «Ingresos por país») para crear
   `/outputs/territory_chart.png`. Si estás en un sandbox, escribe y ejecuta tu propio código
   matplotlib en su lugar y guarda el PNG en `/outputs/`.
4. Escribe `/outputs/territory_report.md` con las tablas, los porcentajes y una referencia al gráfico.
5. Resume a Jane los tres datos más relevantes.
"""

MEMORIA_ANALISTA = """# Notas del chinook-analyst
- Cliente → representante: `Customer.SupportRepId` (Jane Peacock = 3).
- Ingresos: `InvoiceLine.UnitPrice * InvoiceLine.Quantity`; cliente en `Invoice.CustomerId`.
- Pista → género: `Track.GenreId` → `Genre.Name`. Pista → artista: `Track` → `Album` → `Artist`.
- Varias pistas pueden compartir nombre (recopilatorios): usa la de menor `TrackId`.
"""

PROMPT_PRINCIPAL = (
    "Eres un asistente de ventas para Jane Peacock, Sales Support Agent de Chinook. "
    "Sigue tu manual de operaciones (cargado desde tu memoria) y usa el playbook correspondiente "
    "de /skills/ para cada tarea. Responde en español de España."
)
PROMPT_ANALISTA = (
    "Eres un analista de datos de la tienda Chinook. Consulta la base de datos con tus herramientas "
    "(introspect_schema para ver las tablas y query_chinook para consultar) y devuelve SOLO los "
    "datos pedidos, en tablas breves. No inventes cifras. Para dar de alta un cliente usa "
    "add_customer (el sistema pedirá aprobación). Responde en español."
)
PROMPT_REVISOR = (
    "Eres un revisor de cotizaciones. Recibes una cotización redactada y comprueba: cliente correcto, "
    "precios por pista, cantidades, descuento según la política (<50 uds 0 %, 50–99 5 %, ≥100 10 %) "
    "y total. Devuelve «APROBADA» o la lista de errores concretos. Responde en español."
)
PROMPT_BUZON = (
    "Eres el gestor de la bandeja de entrada de Jane. Con tus herramientas de correo puedes listar y "
    "leer mensajes y crear borradores (nunca enviar). Cuando te pidan leer, devuelve remitente, asunto "
    "y cuerpo completos. Cuando te pidan responder, crea el borrador (el sistema pedirá aprobación). Español."
)
PROMPT_INVESTIGADOR = (
    "Eres un periodista musical que investiga un género para el boletín semanal de un distribuidor. "
    "1. Usa internet_search (varias búsquedas). 2. Guarda la salida COMPLETA con "
    'write_file("/research/<género>/sources.md", ...). 3. Devuelve SOLO un segmento breve '
    "(## <Género>, 120-180 palabras, en español), sin resultados crudos."
)

CORREOS_SIMULADOS = {
    "messages": [
        {
            "id": "m1",
            "from": "luisg@embraer.com.br",
            "subject": "Presupuesto de licencias musicales",
            "body": (
                "Hola Jane, soy Luís Gonçalves. Necesitamos un presupuesto para 60 copias de "
                "«Enter Sandman» y 50 copias de «Master Of Puppets». Gracias."
            ),
        },
        {
            "id": "m2",
            "from": "paula.ruiz@mediaexample.com",
            "subject": "Primera cotización",
            "body": (
                "Buenos días, me llamo Paula Ruiz y aún no soy cliente. Quisiera un presupuesto para "
                "20 copias de «Black Dog». Un saludo."
            ),
        },
    ],
    "drafts": [],
}


def crear_proyecto(carpeta: Path, avanzado: bool = False) -> Path:
    """Genera la carpeta de proyecto del asistente (textos, datos, bandeja y ``langgraph.json``).

    Args:
        carpeta: Carpeta de destino (se crea si no existe).
        avanzado: Si es ``True``, usa el boletín asíncrono y declara el segundo grafo (Lección 5).

    Returns:
        La carpeta del proyecto.

    Raises:
        FileNotFoundError: Si no se encuentra ``Chinook.db``.
    """
    origen_bd = buscar_chinook()
    if origen_bd is None:
        raise FileNotFoundError("No se encuentra Chinook.db en resources/.")
    carpeta.mkdir(parents=True, exist_ok=True)
    archivos = {
        "AGENTS.md": AGENTS_MD,
        "skills/rfq-quote/SKILL.md": SKILL_RFQ,
        "skills/weekly-newsletter/SKILL.md": SKILL_BOLETIN_ASINCRONO if avanzado else SKILL_BOLETIN,
        "skills/territory-report/SKILL.md": SKILL_TERRITORIO,
        "agents/chinook-analyst/AGENTS.md": MEMORIA_ANALISTA,
        "mcp/inbox.json": json.dumps(CORREOS_SIMULADOS, ensure_ascii=False, indent=2),
    }
    for relativa, contenido in archivos.items():
        destino = carpeta / relativa
        destino.parent.mkdir(parents=True, exist_ok=True)
        destino.write_text(contenido, encoding="utf-8")
    (carpeta / "data").mkdir(exist_ok=True)
    shutil.copyfile(origen_bd, carpeta / "data" / "chinook.db")  # copia de trabajo: el original no se toca
    (carpeta / "outputs").mkdir(exist_ok=True)
    escribir_langgraph_json(carpeta, {"agent": "make_graph_avanzado" if avanzado else "make_graph"}, avanzado)
    return carpeta


def escribir_langgraph_json(carpeta: Path, grafos: Dict[str, str], avanzado: bool = False) -> Path:
    """Escribe ``langgraph.json`` apuntando a funciones de ESTE archivo.

    Args:
        carpeta: Carpeta del proyecto.
        grafos: ``{id_del_grafo: nombre_de_la_función}`` (las funciones viven en este archivo).
        avanzado: Si es ``True``, añade el grafo ``newsletter-agent`` (subagente asíncrono).

    Returns:
        Ruta del ``langgraph.json`` creado.
    """
    relativa = Path(os.path.relpath(ESTE_ARCHIVO, carpeta.resolve())).as_posix()
    configuracion: Dict[str, Any] = {
        "dependencies": ["."],
        "graphs": {id_grafo: f"{relativa}:{funcion}" for id_grafo, funcion in grafos.items()},
    }
    if avanzado:
        configuracion["graphs"]["newsletter-agent"] = f"{relativa}:graph_boletin"
    env = RAIZ_CURSO / ".env"
    if env.exists():  # el servidor carga las claves de aquí (como "env" en el curso)
        configuracion["env"] = Path(os.path.relpath(env, carpeta.resolve())).as_posix()
    ruta = carpeta / "langgraph.json"
    ruta.write_text(json.dumps(configuracion, indent=2), encoding="utf-8")
    return ruta


# Directorio desde el que se lanzó el programa. Se calcula AL IMPORTAR porque ``Path.cwd()`` es una llamada
# bloqueante que ``langgraph dev`` prohíbe dentro de la fábrica asíncrona (BlockingError).
DIRECTORIO_DE_ARRANQUE = Path.cwd().resolve()


def raiz_proyecto() -> Path:
    """Carpeta del proyecto: variable ``M5_PROYECTO`` o, si no existe, el directorio de arranque.

    ``langgraph dev`` se lanza desde la carpeta del proyecto, así que al servir a mano basta el cwd.
    """
    return Path(os.environ["M5_PROYECTO"]) if os.environ.get("M5_PROYECTO") else DIRECTORIO_DE_ARRANQUE


# =============================================================================
# 4. SUBAGENTES Y ENSAMBLADO DEL ASISTENTE (agent.py + subagents.py del curso)
# =============================================================================
def construir_subagentes(
    backend: Any,
    ruta_db: Path,
    herramientas_correo: List[Any],
    modelo: Any,
    fuerte: Any,
    con_busqueda: bool,
) -> List[Dict[str, Any]]:
    """Construye los especialistas (diccionarios ``SubAgent``).

    Args:
        backend: Backend de archivos (para la memoria propia del analista).
        ruta_db: Copia de trabajo de ``Chinook.db``.
        herramientas_correo: Herramientas MCP descubiertas por ``descubrir_herramientas_correo``.
        modelo: Modelo barato para los especialistas.
        fuerte: Modelo capaz para el revisor.
        con_busqueda: Si es ``True``, añade el investigador de géneros (requiere Tavily).

    Returns:
        Lista de subagentes para ``create_deep_agent(subagents=...)``.
    """
    query_chinook, introspect_schema, add_customer = crear_herramientas_bd(ruta_db)
    subagentes: List[Dict[str, Any]] = [
        {
            "name": "chinook-analyst",
            "description": "Consulta la base de datos Chinook (clientes, precios, ventas) y da de alta clientes.",
            "system_prompt": PROMPT_ANALISTA,
            "tools": [query_chinook, introspect_schema, add_customer],
            "model": modelo,
            "middleware": [MemoryMiddleware(backend=backend, sources=["/agents/chinook-analyst/AGENTS.md"])],
            "interrupt_on": {"add_customer": APROBAR_EDITAR_RECHAZAR},  # escritura con aprobación
        },
        {
            "name": "quote-reviewer",
            "description": "Revisa una cotización ya redactada antes de responder al cliente.",
            "system_prompt": PROMPT_REVISOR,
            "model": fuerte,
        },
        {
            "name": "inbox-manager",
            "description": "Lee la bandeja de entrada de Jane y crea borradores de respuesta.",
            "system_prompt": PROMPT_BUZON,
            "tools": herramientas_correo,  # herramientas MCP descubiertas al arrancar
            "model": modelo,
            "interrupt_on": {"mail_create_draft": APROBAR_EDITAR_RECHAZAR},  # borrador con aprobación
        },
    ]
    if con_busqueda:  # solo con TAVILY_API_KEY (como en el curso)
        subagentes.append(
            {
                "name": "genre-researcher",
                "description": "Investiga un género musical y escribe un segmento corto para el boletín.",
                "system_prompt": PROMPT_INVESTIGADOR,
                "tools": [internet_search],
                "model": modelo,
                "permissions": [
                    FilesystemPermission(operations=["read", "write"], paths=["/research/**"], mode="allow"),
                    FilesystemPermission(operations=["write"], paths=["/**"], mode="deny"),
                ],
            }
        )
    return subagentes


def crear_asistente(
    raiz: Path,
    herramientas_correo: List[Any],
    *,
    backend: Optional[Any] = None,
    con_checkpointer: bool = False,
    con_grafico: bool = True,
    subagentes_extra: Optional[List[Any]] = None,
    con_busqueda: Optional[bool] = None,
) -> Any:
    """Ensambla el asistente de ventas (la «llamada de cableado» de ``agent.py``).

    Args:
        raiz: Carpeta del proyecto (``AGENTS.md``, ``skills/``, ``data/``, ``outputs/``).
        herramientas_correo: Herramientas MCP del correo.
        backend: Backend de archivos; por defecto ``FilesystemBackend`` limitado a ``raiz``.
        con_checkpointer: ``True`` para ejecutarlo en el mismo proceso (con ``langgraph dev``
            el servidor aporta la persistencia y NO se debe pasar un checkpointer propio).
        con_grafico: Si es ``True``, el agente principal recibe la herramienta de gráficos.
        subagentes_extra: Subagentes adicionales (por ejemplo, un ``AsyncSubAgent``).
        con_busqueda: Fuerza o desactiva el investigador; por defecto, según ``TAVILY_API_KEY``.

    Returns:
        Grafo compilado del agente.
    """
    modelo, fuerte = crear_modelo(MODELO), crear_modelo(MODELO_FUERTE)
    if backend is None:
        backend = FilesystemBackend(root_dir=str(raiz), virtual_mode=True)  # limita las operaciones al proyecto
    if con_busqueda is None:
        con_busqueda = bool(os.environ.get("TAVILY_API_KEY"))
    herramientas = [markdown_to_html] + list(herramientas_correo)
    if con_grafico:
        herramientas.append(crear_herramienta_grafico(raiz / "outputs"))
    subagentes = construir_subagentes(backend, raiz / "data" / "chinook.db", herramientas_correo, modelo, fuerte, con_busqueda)
    agente = create_deep_agent(
        model=fuerte,
        tools=herramientas,
        system_prompt=PROMPT_PRINCIPAL,
        subagents=subagentes + list(subagentes_extra or []),
        skills=["/skills"],
        memory=["/AGENTS.md"],
        backend=backend,
        middleware=[CodeInterpreterMiddleware()],  # aritmética exacta de las cotizaciones
        checkpointer=MemorySaver() if con_checkpointer else None,
        name="chinook-sales-assistant",
    )
    return agente.with_config({"recursion_limit": 50})  # tope de pasos del grafo


# --- Funciones que ``langgraph.json`` referencia (fábricas) -------------------
def graph_hola() -> Any:
    """Grafo mínimo de la Lección 2 (``agent.py`` del laboratorio ``hello``)."""
    return create_deep_agent(model=crear_modelo(MODELO), system_prompt="Eres un asistente amable y breve. Español.")


async def make_graph() -> Any:
    """Fábrica asíncrona del asistente: ``langgraph dev`` la llama al arrancar.

    Se usa una fábrica y no un grafo ya construido porque las herramientas MCP del correo solo se
    conocen en tiempo de ejecución: hay que descubrirlas ANTES de crear el agente.

    Returns:
        Grafo compilado (sin checkpointer propio: lo gestiona el servidor).
    """
    raiz = raiz_proyecto()
    herramientas_correo = await descubrir_herramientas_correo(raiz / "mcp" / "inbox.json")
    return crear_asistente(raiz, herramientas_correo)


# =============================================================================
# 5. DESPLIEGUE LOCAL: ``langgraph dev`` como proceso + cliente del SDK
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
def servidor_langgraph(
    carpeta: Path, puerto: int, entorno_extra: Optional[Dict[str, str]] = None, trabajos: int = 10
) -> Iterator[str]:
    """Arranca ``langgraph dev`` en ``carpeta`` y GARANTIZA que se detiene al salir.

    Args:
        carpeta: Carpeta con ``langgraph.json``.
        puerto: Puerto donde servir.
        entorno_extra: Variables de entorno adicionales para el servidor.
        trabajos: ``--n-jobs-per-worker``: ejecuciones simultáneas (el subagente asíncrono
            necesita su propio hueco).

    Yields:
        URL base del servidor (por ejemplo, ``http://127.0.0.1:2024``).

    Raises:
        RuntimeError: Si el puerto está ocupado o el servidor no arranca a tiempo.
    """
    if puerto_ocupado(puerto):
        raise RuntimeError(f"El puerto {puerto} ya está ocupado: cierra el langgraph dev anterior.")
    url = f"http://127.0.0.1:{puerto}"
    registro = carpeta / f"langgraph-{puerto}.log"
    entorno = {**os.environ, "PYTHONDONTWRITEBYTECODE": "1", "PYTHONUTF8": "1", **(entorno_extra or {})}
    orden = [
        sys.executable, "-m", "langgraph_cli", "dev", "--no-browser", "--no-reload",
        "--host", "127.0.0.1", "--port", str(puerto), "--n-jobs-per-worker", str(trabajos),
    ]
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
    url: str, grafo: str, texto: Optional[str] = None, hilo: Optional[str] = None, reanudar: Optional[Dict[str, Any]] = None
) -> Tuple[str, Dict[str, Any]]:
    """Habla con un agente servido por HTTP usando el SDK de LangGraph.

    Args:
        url: URL base del servidor.
        grafo: Identificador del grafo/asistente (clave de ``langgraph.json``).
        texto: Mensaje del usuario (omítelo al reanudar una pausa).
        hilo: Identificador del hilo; si es ``None`` se crea uno nuevo.
        reanudar: Valor para ``Command(resume=...)`` al continuar tras una pausa.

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
    estado = await cliente.runs.wait(hilo, grafo, **argumentos)
    return hilo, estado


# =============================================================================
# 6. APROBACIONES (human-in-the-loop) — mismas reglas dentro y fuera del servidor
# =============================================================================
def decidir_automatico(peticion: Dict[str, Any]) -> Dict[str, Any]:
    """Aprueba todo (para ejecuciones sin supervisión)."""
    return {"type": "approve"}


def decidir_interactivo(peticion: Dict[str, Any]) -> Dict[str, Any]:
    """Pregunta en la consola si se aprueba o se rechaza la acción."""
    respuesta = input("   ¿Aprobar? [s/N] ").strip().lower()
    if respuesta in ("s", "si", "sí", "y", "yes"):
        return {"type": "approve"}
    return {"type": "reject", "message": "Rechazado por Jane desde la consola."}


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
# 7. SUBAGENTES ASÍNCRONOS (Lección 4): especialista lento en otro despliegue
# =============================================================================
VENTAS_SINTETICAS = [  # datos propios de este ejemplo (el curso usa su propio conjunto)
    {"region": "Norte", "product": "Auriculares", "units_sold": 120, "revenue": 3600.0},
    {"region": "Norte", "product": "Altavoces", "units_sold": 80, "revenue": 6400.0},
    {"region": "Sur", "product": "Auriculares", "units_sold": 95, "revenue": 2850.0},
    {"region": "Sur", "product": "Altavoces", "units_sold": 60, "revenue": 4800.0},
    {"region": "Este", "product": "Auriculares", "units_sold": 70, "revenue": 2100.0},
    {"region": "Este", "product": "Altavoces", "units_sold": 110, "revenue": 8800.0},
    {"region": "Oeste", "product": "Auriculares", "units_sold": 150, "revenue": 4500.0},
    {"region": "Oeste", "product": "Altavoces", "units_sold": 130, "revenue": 10400.0},
]


@tool
def analyze_sales(group_by: str = "region") -> str:
    """Ejecuta un desglose completo de ventas agrupado por «region» o por «product», de mayor a menor ingreso.

    Args:
        group_by: Campo de agrupación: «region» o «product».

    Returns:
        Tabla de texto con unidades vendidas e ingresos totales por grupo.
    """
    if group_by not in ("region", "product"):
        return "Error: group_by debe ser «region» o «product»."
    time.sleep(RETARDO_ANALISIS)  # simula un trabajo realmente lento
    totales: Dict[str, List[float]] = {}
    for fila in VENTAS_SINTETICAS:
        acumulado = totales.setdefault(fila[group_by], [0, 0.0])
        acumulado[0] += fila["units_sold"]
        acumulado[1] += fila["revenue"]
    orden = sorted(totales.items(), key=lambda par: par[1][1], reverse=True)
    lineas = [f"{grupo}: unidades={int(u)}, ingresos={ing:.2f}" for grupo, (u, ing) in orden]
    return f"Ventas por {group_by}:\n" + "\n".join(lineas)


def graph_especialista() -> Any:
    """Grafo del servidor ESPECIALISTA (puerto 2025): único sitio con la herramienta lenta."""
    return create_deep_agent(
        model=crear_modelo(MODELO),
        tools=[analyze_sales],
        system_prompt=(
            "Eres un analista de ventas. Usa analyze_sales para responder. Devuelve solo ingresos totales "
            "y unidades por grupo; si te piden algo que la herramienta no calcula, dilo. Español."
        ),
    )


def subagente_analista_remoto() -> AsyncSubAgent:
    """Subagente asíncrono del laboratorio «dos despliegues, un supervisor»."""
    return AsyncSubAgent(
        name="analyst",
        description=(
            "Runs sales analysis grouped by region or by product, returning total revenue and units sold "
            "per group only. Slow, so it lives on its own deployment."
        ),
        graph_id="agent",
        url=f"http://127.0.0.1:{PUERTO_ESPECIALISTA}",
    )


def graph_boletin() -> Any:
    """Grafo ``newsletter-agent`` (Lección 5): el boletín como Deep Agent independiente."""
    modelo, fuerte = crear_modelo(MODELO), crear_modelo(MODELO_FUERTE)
    investigador = {
        "name": "genre-researcher",
        "description": "Investiga un género musical y escribe un segmento corto para el boletín.",
        "system_prompt": PROMPT_INVESTIGADOR,
        "tools": [internet_search],
        "model": modelo,
    }
    return create_deep_agent(
        model=fuerte,
        tools=[markdown_to_html],
        system_prompt=(
            "Eres el editor del boletín semanal «Esta semana en la música». Delega un género por llamada "
            "en genre-researcher (en paralelo), ensambla un Markdown con una sección ## por género, "
            "conviértelo con markdown_to_html y devuelve el HTML completo como respuesta. Español."
        ),
        subagents=[investigador],
        name="newsletter-agent",
    )


# =============================================================================
# 8. ASISTENTE AVANZADO (Lección 5): sandbox por hilo + boletín asíncrono
# =============================================================================
PREFIJO_SANDBOX = "lca-m5-hilo-"


def buscar_o_crear_sandbox(cliente: Any, nombre: str) -> Tuple[Any, bool]:
    """Reutiliza el sandbox de un hilo, lo reanuda si está detenido o crea uno nuevo.

    Args:
        cliente: ``SandboxClient`` de LangSmith.
        nombre: Nombre determinista del sandbox (derivado del hilo).

    Returns:
        Tupla ``(sandbox, recien_creado)``.
    """
    from langsmith.sandbox import ResourceNotFoundError

    try:
        sandbox = cliente.get_sandbox(nombre)
    except ResourceNotFoundError:
        return cliente.create_sandbox(name=nombre), True
    if str(getattr(sandbox, "status", "")).lower() == "stopped":
        sandbox = cliente.start_sandbox(nombre)
    return sandbox, False


def sembrar_sandbox(backend: Any, raiz: Path) -> None:
    """Copia ``AGENTS.md`` y ``skills/`` del disco al sandbox (solo cuando es nuevo).

    Args:
        backend: ``LangSmithSandbox`` donde subir los archivos.
        raiz: Carpeta del proyecto con los textos originales.
    """
    subidas = [("/AGENTS.md", (raiz / "AGENTS.md").read_bytes()), ("/agents/chinook-analyst/AGENTS.md", (raiz / "agents/chinook-analyst/AGENTS.md").read_bytes())]
    subidas += [(f"/skills/{p.parent.name}/SKILL.md", p.read_bytes()) for p in sorted((raiz / "skills").glob("*/SKILL.md"))]
    for subida in backend.upload_files(subidas):
        if subida.error:
            raise RuntimeError(f"No se pudo subir {subida.path}: {subida.error}")


def backend_sandbox_para_hilo(thread_id: str, raiz: Path) -> Any:
    """Devuelve el backend de sandbox del hilo, sembrándolo solo si es nuevo.

    Esta función es bloqueante (llamadas de red síncronas): desde código asíncrono se invoca con
    ``asyncio.to_thread``. Los cambios en las skills solo se aplican en hilos NUEVOS, porque la
    siembra se hace una única vez.

    Args:
        thread_id: Identificador del hilo.
        raiz: Carpeta del proyecto.

    Returns:
        ``LangSmithSandbox`` listo para usar como backend.
    """
    from deepagents.backends.langsmith import LangSmithSandbox
    from langsmith.sandbox import SandboxClient

    sandbox, nuevo = buscar_o_crear_sandbox(SandboxClient(), f"{PREFIJO_SANDBOX}{thread_id[:8]}")
    backend = LangSmithSandbox(sandbox=sandbox)
    if nuevo:
        sembrar_sandbox(backend, raiz)
    return backend


@contextlib.asynccontextmanager
async def make_graph_avanzado(config: RunnableConfig, runtime: ServerRuntime):
    """Fábrica asíncrona con gestor de contexto del asistente avanzado.

    Si el servidor la llama para EJECUTAR (``runtime.execution_runtime``) y hay sandbox disponible
    (``M5_SANDBOX=1`` y clave de LangSmith), usa el sandbox del hilo; si no hay sandbox, usa la
    carpeta del proyecto. Si la llama para introspección (esquemas, grafo de Studio), omite la
    búsqueda del sandbox y usa ``StateBackend``. Tras el ``yield`` hay sitio para limpieza.

    Args:
        config: Configuración de la ejecución (contiene el ``thread_id``).
        runtime: ``ServerRuntime`` del servidor (indica si es una ejecución real). Las anotaciones
            de tipo son obligatorias: el servidor decide qué pasarte por el TIPO del parámetro.

    Yields:
        Grafo compilado del asistente.
    """
    raiz = raiz_proyecto()
    herramientas_correo = await descubrir_herramientas_correo(raiz / "mcp" / "inbox.json")
    ejecucion = bool(runtime.execution_runtime)  # False en llamadas de introspección (Studio, esquemas)
    usa_sandbox = ejecucion and os.environ.get("M5_SANDBOX") == "1" and bool(os.getenv("LANGSMITH_API_KEY"))
    if usa_sandbox:
        thread_id = config.get("configurable", {}).get("thread_id", uuid4().hex)
        backend: Any = await asyncio.to_thread(backend_sandbox_para_hilo, thread_id, raiz)
    elif ejecucion:
        backend = FilesystemBackend(root_dir=str(raiz), virtual_mode=True)
    else:
        backend = StateBackend()
    boletin = AsyncSubAgent(
        name="newsletter-agent",
        description="Escribe el boletín semanal en segundo plano (investiga cada género y devuelve el HTML).",
        graph_id="newsletter-agent",  # sin url: se sirve en ESTE mismo despliegue (transporte ASGI)
    )
    try:
        yield crear_asistente(
            raiz, herramientas_correo, backend=backend, con_grafico=not usa_sandbox, subagentes_extra=[boletin], con_busqueda=False
        )
    finally:
        if usa_sandbox:  # el sandbox sigue vivo para el hilo; solo se cierra el cliente asíncrono
            await backend.aclose()


def borrar_sandbox(nombre: str) -> None:
    """Borra un sandbox concreto de LangSmith (los sandboxes se facturan mientras existan)."""
    from langsmith.sandbox import SandboxClient

    SandboxClient().delete_sandbox(nombre)
    print(f"🧹 Sandbox {nombre} eliminado")


def detener_sandboxes() -> None:
    """Borra los sandboxes de las demos (los sandboxes se facturan mientras existan)."""
    if not os.getenv("LANGSMITH_API_KEY"):
        print("⚠️ Falta LANGSMITH_API_KEY: no hay nada que detener.")
        return
    from langsmith.sandbox import SandboxClient

    cliente = SandboxClient()
    borrados = 0
    for sandbox in cliente.list_sandboxes():
        if sandbox.name.startswith(PREFIJO_SANDBOX):
            cliente.delete_sandbox(sandbox.name)
            print(f"🧹 Eliminado {sandbox.name}")
            borrados += 1
    print(f"Sandboxes eliminados: {borrados}")


# =============================================================================
# 9. DEMOS
# =============================================================================
def sin_chinook() -> bool:
    """Avisa y devuelve ``True`` si falta ``Chinook.db`` (las demos del asistente se omiten)."""
    if buscar_chinook() is None:
        print("⚠️ Demo omitida: no se encuentra Chinook.db (ponla en resources/).")
        return True
    return False


def demo_servidor() -> None:
    """Lección 2: desplegar un agente con ``langgraph dev`` y hablarle por HTTP con el SDK."""
    titulo("Lección 2 · Despliegue local con langgraph dev y llamada por HTTP")
    if not langgraph_disponible():
        return
    with tempfile.TemporaryDirectory(prefix="m5_hola_") as temporal:
        carpeta = Path(temporal)
        ruta = escribir_langgraph_json(carpeta, {"agent": "graph_hola"})
        print(f"📄 {ruta.name}: {recortar(ruta.read_text(encoding='utf-8'), 300)}")
        with servidor_langgraph(carpeta, PUERTO_PRINCIPAL) as url:
            hilo, estado = asyncio.run(llamar_servidor(url, "agent", "Preséntate en una frase."))
            print(f"🧵 Hilo creado por el servidor: {hilo}")
            print("🤖", ultimo_texto(estado))


def preparar_proyecto(temporal: str, avanzado: bool = False) -> Path:
    """Crea el proyecto en una carpeta temporal y devuelve su ruta."""
    return crear_proyecto(Path(temporal) / "sales_assistant", avanzado=avanzado)


def mostrar_resultados(raiz: Path) -> None:
    """Imprime los borradores, el registro de cotizaciones y los entregables generados."""
    datos = json.loads((raiz / "mcp" / "inbox.json").read_text(encoding="utf-8"))
    for borrador in datos["drafts"]:
        print(f"✉️ Borrador {borrador['id']} para {borrador['to']}: {recortar(borrador['subject'])}")
    registro = raiz / "quotes" / "registro.md"
    if registro.exists():
        print("📒 /quotes/registro.md:\n" + registro.read_text(encoding="utf-8").strip())
    for archivo in sorted((raiz / "outputs").glob("*")):
        print(f"📎 /outputs/{archivo.name}  ({archivo.stat().st_size} bytes)")


async def _asistente_en_proceso(raiz: Path, peticiones: List[str], decidir: Callable[[Dict[str, Any]], Dict[str, Any]]) -> None:
    """Ejecuta una lista de peticiones sobre el asistente en el mismo proceso."""
    herramientas_correo = await descubrir_herramientas_correo(raiz / "mcp" / "inbox.json")
    print(f"🔌 Herramientas MCP descubiertas: {[t.name for t in herramientas_correo]}")
    agente = crear_asistente(raiz, herramientas_correo, con_checkpointer=True)
    for texto in peticiones:
        print(f"\n👤 {texto}")
        estado = await ejecutar_con_aprobaciones(agente, texto, hilo_nuevo(), decidir)
        print("🤖", recortar(ultimo_texto(estado), 600))
    mostrar_resultados(raiz)


def demo_asistente(decidir: Callable[[Dict[str, Any]], Dict[str, Any]] = decidir_automatico) -> None:
    """Lección 3: los flujos de RFQ y de informe de territorio (con aprobaciones)."""
    titulo("Lección 3 · Asistente de ventas: RFQ y informe de territorio")
    if sin_chinook():
        return
    with tempfile.TemporaryDirectory(prefix="m5_ventas_") as temporal:
        raiz = preparar_proyecto(temporal)
        print(f"📁 Proyecto temporal: {raiz}")
        asyncio.run(
            _asistente_en_proceso(
                raiz,
                [
                    "Revisa la bandeja de entrada, procesa las solicitudes de cotización y déjame los borradores.",
                    "¿Cómo va mi cartera de clientes? Dame un informe de territorio.",
                ],
                decidir,
            )
        )


def demo_asistente_boletin() -> None:
    """Lección 3: el boletín semanal (investigación en paralelo, un subagente por género)."""
    titulo("Lección 3 · Boletín semanal con investigación web")
    if sin_chinook():
        return
    if not os.getenv("TAVILY_API_KEY"):
        print("⚠️ Demo omitida: falta TAVILY_API_KEY (sin ella el investigador de géneros no existe).")
        return
    with tempfile.TemporaryDirectory(prefix="m5_boletin_") as temporal:
        raiz = preparar_proyecto(temporal)
        asyncio.run(_asistente_en_proceso(raiz, ['Escribe el boletín «Esta semana en la música».'], decidir_automatico))


def demo_asistente_http() -> None:
    """Lección 3: el asistente servido con ``langgraph dev`` y usado por HTTP (con aprobaciones)."""
    titulo("Lección 3 · El asistente servido por HTTP (make_graph + SDK)")
    if sin_chinook() or not langgraph_disponible():
        return
    with tempfile.TemporaryDirectory(prefix="m5_http_") as temporal:
        raiz = preparar_proyecto(temporal)
        with servidor_langgraph(raiz, PUERTO_PRINCIPAL, {"M5_PROYECTO": str(raiz)}) as url:

            async def conversar() -> None:
                texto = "Revisa la bandeja y procesa solo la solicitud de Luís Gonçalves; déjame el borrador."
                print(f"\n👤 {texto}")
                hilo, estado = await llamar_servidor(url, "agent", texto)
                while estado.get("__interrupt__"):  # el servidor devuelve la pausa; se reanuda por HTTP
                    respuestas = dict(decisiones_para(i, decidir_automatico) for i in estado["__interrupt__"])
                    hilo, estado = await llamar_servidor(url, "agent", hilo=hilo, reanudar=respuestas)
                print("🤖", recortar(ultimo_texto(estado), 600))

            asyncio.run(conversar())
        mostrar_resultados(raiz)


def demo_asincrono() -> None:
    """Lección 4: dos despliegues, un supervisor (``start``, ``update``, ``cancel`` y ``check``)."""
    titulo("Lección 4 · Subagentes asíncronos: dos despliegues, un supervisor")
    if not langgraph_disponible():
        return
    with tempfile.TemporaryDirectory(prefix="m5_async_") as temporal:
        carpeta = Path(temporal) / "specialized_agent"
        carpeta.mkdir()
        escribir_langgraph_json(carpeta, {"agent": "graph_especialista"})
        with servidor_langgraph(carpeta, PUERTO_ESPECIALISTA) as _:
            supervisor = create_deep_agent(
                model=crear_modelo(MODELO_FUERTE),
                subagents=[subagente_analista_remoto()],
                checkpointer=MemorySaver(),
                system_prompt=(
                    "Eres un supervisor. Delega los análisis de ventas en el subagente asíncrono «analyst». "
                    "Tras lanzar una tarea informa de su task_id y devuelve el control; consulta el estado "
                    "solo cuando te lo pidan y siempre con check_async_task. Español."
                ),
            )
            configuracion = hilo_nuevo("m5-async")

            async def turnos() -> None:
                guion = [
                    ("Lanza a la vez dos análisis: ventas por región y, por separado, ventas por producto.", 0),
                    ("Reduce el análisis por región a la región Oeste y cancela el análisis por producto.", RETARDO_ANALISIS + 8),
                    ("Dame el estado del análisis por región.", 0),
                ]
                for texto, espera_despues in guion:
                    print(f"\n👤 {texto}")
                    inicio = time.time()
                    resultado = await supervisor.ainvoke(pregunta(texto), config=configuracion)
                    print(f"🤖 ({time.time() - inicio:.1f} s) {recortar(ultimo_texto(resultado), 500)}")
                    tareas = resultado.get("async_tasks", {})
                    print("📋 async_tasks:", {t[-6:]: v.get("status") for t, v in tareas.items()} or "(vacío)")
                    if espera_despues:
                        print(f"⏳ Espero {espera_despues} s a que el especialista termine…")
                        await asyncio.sleep(espera_despues)

            asyncio.run(turnos())


def demo_avanzado() -> None:
    """Lección 5: asistente avanzado con el boletín como subagente asíncrono (opt-in)."""
    titulo("Lección 5 · Asistente avanzado: boletín asíncrono (dos grafos, un despliegue)")
    if sin_chinook() or not langgraph_disponible():
        return
    if not os.getenv("TAVILY_API_KEY"):
        print("⚠️ Demo omitida: falta TAVILY_API_KEY.")
        return
    with tempfile.TemporaryDirectory(prefix="m5_avanzado_") as temporal:
        raiz = preparar_proyecto(temporal, avanzado=True)
        with servidor_langgraph(raiz, PUERTO_PRINCIPAL, {"M5_PROYECTO": str(raiz)}, trabajos=10) as url:

            async def conversar() -> None:
                print("\n👤 Escribe el boletín «Esta semana en la música».")
                hilo, estado = await llamar_servidor(url, "agent", "Escribe el boletín «Esta semana en la música».")
                print("🤖 (inmediato)", recortar(ultimo_texto(estado), 400))
                print(f"⏳ Espero {ESPERA_BOLETIN} s a que el subagente termine en segundo plano…")
                await asyncio.sleep(ESPERA_BOLETIN)
                hilo, estado = await llamar_servidor(url, "agent", "¿Cómo va el boletín? Si ya está, guárdalo.", hilo=hilo)
                print("🤖", recortar(ultimo_texto(estado), 600))

            asyncio.run(conversar())
        mostrar_resultados(raiz)


def demo_sandbox() -> None:
    """Lección 5: informe de territorio con el sandbox de LangSmith (opt-in, se factura)."""
    titulo("Lección 5 · Sandbox de LangSmith por hilo (de pago)")
    if sin_chinook():
        return
    if not os.getenv("LANGSMITH_API_KEY"):
        print("⚠️ Demo omitida: falta LANGSMITH_API_KEY (plan Plus o superior).")
        return
    try:
        import langsmith.sandbox  # noqa: F401
    except ImportError:
        print("⚠️ Demo omitida: instala langsmith con soporte de sandbox (pip install -U langsmith).")
        return
    with tempfile.TemporaryDirectory(prefix="m5_sandbox_") as temporal:
        raiz = preparar_proyecto(temporal, avanzado=True)
        configuracion = hilo_nuevo("m5-sbx")
        hilo = configuracion["configurable"]["thread_id"]
        backend = backend_sandbox_para_hilo(hilo, raiz)
        try:

            async def informe() -> None:
                herramientas_correo = await descubrir_herramientas_correo(raiz / "mcp" / "inbox.json")
                agente = crear_asistente(raiz, herramientas_correo, backend=backend, con_checkpointer=True, con_grafico=False)
                texto = "¿Cómo va mi cartera de clientes? Dame un informe de territorio (el gráfico, con tu propio código)."
                print(f"\n👤 {texto}")
                estado = await ejecutar_con_aprobaciones(agente, texto, configuracion, decidir_automatico)
                print("🤖", recortar(ultimo_texto(estado), 600))
                await backend.aclose()  # el cliente asíncrono pertenece al bucle de eventos que lo creó

            asyncio.run(informe())
            destino = Path(temporal) / "descargas"
            destino.mkdir()
            # Los archivos del sandbox no llegan solos al disco: se descargan explícitamente.
            for descarga in backend.download_files(["/outputs/territory_report.md", "/outputs/territory_chart.png"]):
                if descarga.error or descarga.content is None:
                    print(f"⚠️ No se pudo descargar {descarga.path}: {descarga.error}")
                else:
                    (destino / Path(descarga.path).name).write_bytes(descarga.content)
            print("📥 Descargado del sandbox:", [p.name for p in destino.glob("*")] or "(nada)")
        finally:
            borrar_sandbox(f"{PREFIJO_SANDBOX}{hilo[:8]}")  # los sandboxes se facturan: se borra siempre


# =============================================================================
# 10. PROGRAMA PRINCIPAL
# =============================================================================
DEMOS_POR_DEFECTO = ["servidor", "asistente", "asistente-boletin", "asistente-http", "asincrono"]


def main(argumentos: List[str]) -> None:
    """Punto de entrada: elige qué demos ejecutar según los argumentos.

    Args:
        argumentos: ``sys.argv[1:]``. Admite nombres de demos, ``--interactivo``,
            ``crear-proyecto CARPETA [--avanzado]``, ``detener-sandboxes`` y ``--servidor-correo RUTA``.
    """
    if argumentos[:1] == ["--servidor-correo"]:  # modo servidor MCP (lo lanza el propio programa)
        servir_correo(Path(argumentos[1]))
        return
    if argumentos[:1] == ["detener-sandboxes"]:
        detener_sandboxes()
        return
    if argumentos[:1] == ["crear-proyecto"]:
        if len(argumentos) < 2:
            print("Uso: crear-proyecto CARPETA [--avanzado]")
            return
        carpeta = crear_proyecto(Path(argumentos[1]), avanzado="--avanzado" in argumentos)
        print(f"✅ Proyecto creado en {carpeta.resolve()}")
        print(f"   Para servirlo:  cd \"{carpeta}\" && langgraph dev   (o  python -m langgraph_cli dev)")
        return
    decidir = decidir_interactivo if "--interactivo" in argumentos else decidir_automatico
    pedidas = [a for a in argumentos if not a.startswith("--")] or DEMOS_POR_DEFECTO
    demos: Dict[str, Callable[[], None]] = {
        "servidor": demo_servidor,
        "asistente": lambda: demo_asistente(decidir),
        "asistente-boletin": demo_asistente_boletin,
        "asistente-http": demo_asistente_http,
        "asincrono": demo_asincrono,
        "avanzado": demo_avanzado,
        "sandbox": demo_sandbox,
    }
    desconocidas = [d for d in pedidas if d not in demos]
    if desconocidas:
        print(f"Demos desconocidas: {desconocidas}. Disponibles: {list(demos)}")
        return
    for nombre in pedidas:
        demos[nombre]()


if __name__ == "__main__":
    main(sys.argv[1:])

"""
EJEMPLO FINAL DEL MÓDULO 6 · Despliegue de task_mAIstro (LangGraph Platform)
============================================================================

Un único programa que reúne TODO lo explicado en el Módulo 6 de «Introduction to LangGraph -
Python»: el grafo **task_maistro** preparado para desplegarse (con ``Configuration``), los ficheros
del despliegue y los clientes que hablan con el servidor (SDK y ``RemoteGraph``): runs, hilos,
streaming, bifurcación, Store, *double texting* y *assistants*.

    Lección 1 · Conceptos de despliegue .......... teoría (servidor, Redis, Postgres, clientes).
    Lección 2 · Creación de un despliegue ........ ``demo_despliegue``: genera ``langgraph.json``,
                                                    ``requirements.txt`` y ``docker-compose-example.yml``.
    Lección 3 · Conexión a un despliegue ......... ``demo_sdk`` (runs, hilos, streaming, estado, copia,
                                                    bifurcación y Store) y ``demo_remoto`` (RemoteGraph).
    Lección 4 · Double texting ................... ``demo_doble`` (reject, enqueue, interrupt, rollback).
    Lección 5 · Assistants ....................... ``demo_asistentes`` (crear, actualizar, buscar, borrar).
    Grafo desplegado (módulo 5 + Configuration) .. ``construir_task_maistro`` y ``graph_task_maistro``.

Requisitos
----------
* ``.env`` (en la raíz de ``LangChainAcademy``) con ``OPENAI_API_KEY``: la necesita el **servidor**
  (y la demo ``local``). Las demos de cliente (``sdk``, ``remoto``, ``doble``, ``asistentes``) no llaman
  al modelo desde este programa: lo hace el servidor que ejecuta el grafo.
* Paquetes: langgraph, langchain, langchain-openai, trustcall, python-dotenv, langgraph-sdk
  (y ``langgraph-cli[inmem]`` para ``langgraph dev``).
* Un servidor en marcha para las demos de cliente: ``langgraph dev`` (URL por defecto
  ``http://127.0.0.1:2024``) o el despliegue con Docker del curso (``http://localhost:8123``).

Uso
---
    python 06-Modulo-6-Ejemplo-Final.py                       # solo ``despliegue`` (sin modelo ni servidor)
    python 06-Modulo-6-Ejemplo-Final.py despliegue CARPETA    # escribe los ficheros del despliegue en CARPETA
    python 06-Modulo-6-Ejemplo-Final.py local                 # el grafo en el propio proceso (necesita clave)
    python 06-Modulo-6-Ejemplo-Final.py sdk [URL]             # con un servidor en marcha
    python 06-Modulo-6-Ejemplo-Final.py remoto [URL]
    python 06-Modulo-6-Ejemplo-Final.py doble [URL]
    python 06-Modulo-6-Ejemplo-Final.py asistentes [URL]
    python 06-Modulo-6-Ejemplo-Final.py clientes [URL]        # sdk + remoto + doble + asistentes
"""

import asyncio
import os
import shutil
import sys
import uuid
from dataclasses import dataclass, fields
from datetime import datetime
from pathlib import Path
from typing import Any, Literal, Optional

from dotenv import load_dotenv
from langchain.chat_models import init_chat_model
from langchain_core.messages import (
    HumanMessage,
    SystemMessage,
    convert_to_messages,
    merge_message_runs,
)
from langchain_core.runnables import RunnableConfig
from langgraph.checkpoint.memory import MemorySaver
from langgraph.graph import END, START, MessagesState, StateGraph
from langgraph.store.base import BaseStore
from langgraph.store.memory import InMemoryStore
from pydantic import BaseModel, Field
from trustcall import create_extractor
from typing_extensions import TypedDict

load_dotenv()  # Busca el .env hacia arriba desde esta carpeta

# En Windows la consola puede no admitir ciertos símbolos: forzamos UTF-8.
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

# -----------------------------------------------------------------------------
# MODELO (se cambia en UNA sola línea)
# -----------------------------------------------------------------------------
# Por defecto, el del curso: OpenAI gpt-4o (con temperature=0).
# Alternativa con DeepSeek (requiere ``pip install langchain-deepseek`` y DEEPSEEK_API_KEY):
#     MODELO = "deepseek:deepseek-chat"
# Límites: no está probado con DeepSeek; el grafo usa llamada a herramientas y salida estructurada
# (Trustcall), cuyo soporte depende del proveedor, y ``parallel_tool_calls=False`` es de OpenAI.
MODELO = "openai:gpt-4o"

URL_LOCAL = "http://127.0.0.1:2024"   # ``langgraph dev``
URL_DOCKER = "http://localhost:8123"  # despliegue con Docker Compose del curso (puerto 8123)
NOMBRE_GRAFO = "task_maistro"         # nombre del grafo en ``langgraph.json``
IDIOMA = "Responde siempre en español de España."


def obtener_modelo():
    """Crea el modelo de chat definido en ``MODELO``.

    Returns:
        Un modelo de chat de LangChain.
    """
    return init_chat_model(MODELO, temperature=0)


def hay_clave() -> bool:
    """Indica si existe la clave del proveedor del modelo configurado.

    Returns:
        ``True`` si la variable de entorno del proveedor está definida y no está vacía.
    """
    return bool(os.getenv(f"{MODELO.split(':')[0].upper()}_API_KEY"))


# =============================================================================
# CONFIGURACIÓN (lo que cada asistente puede cambiar) · Lección 5
# =============================================================================
@dataclass(kw_only=True)
class Configuration:
    """Campos configurables del chatbot: es lo que distingue a un *assistant* de otro.

    Attributes:
        user_id: nombre del usuario; forma parte del espacio de nombres de las memorias.
        todo_category: categoría de las tareas (``general``, ``personal``, ``work``…); también forma
            parte del espacio de nombres, de modo que cada asistente guarda sus tareas por separado.
        task_maistro_role: prompt libre con el rol y el estilo del asistente.
    """

    user_id: str = "default-user"
    todo_category: str = "general"
    task_maistro_role: str = (
        "Eres un asistente útil para gestionar tareas. Ayudas a crear, organizar y "
        "gestionar la lista de tareas (ToDo) del usuario."
    )

    @classmethod
    def from_runnable_config(cls, config: Optional[RunnableConfig] = None) -> "Configuration":
        """Crea una ``Configuration`` a partir de la ``RunnableConfig`` de la ejecución.

        Igual que el curso: para cada campo se mira primero la **variable de entorno** con el mismo
        nombre en mayúsculas (``USER_ID``, ``TODO_CATEGORY``, ``TASK_MAISTRO_ROLE``) y, si no existe,
        el valor de ``config["configurable"]``. Los valores vacíos se descartan y se usa el de la clase.

        Args:
            config: configuración de la ejecución (con la clave ``configurable``).

        Returns:
            La configuración con los valores resueltos.
        """
        configurable = config["configurable"] if config and "configurable" in config else {}
        values: dict[str, Any] = {
            f.name: os.environ.get(f.name.upper(), configurable.get(f.name))
            for f in fields(cls)
            if f.init
        }
        return cls(**{k: v for k, v in values.items() if v})


# =============================================================================
# UTILIDADES, ESQUEMAS Y PROMPTS del grafo (los del módulo 5, ya traducidos)
# =============================================================================
class Spy:
    """Escucha las ejecuciones de Trustcall y guarda las llamadas a herramientas del modelo.

    Se usa con ``extractor.with_listeners(on_end=spy)``.

    Attributes:
        called_tools: lista (una entrada por llamada al modelo) con las llamadas a herramientas.
    """

    def __init__(self):
        """Crea el espía con la lista de llamadas vacía."""
        self.called_tools = []

    def __call__(self, run) -> None:
        """Recorre el árbol de ejecuciones y recoge las llamadas a herramientas de los modelos de chat.

        Args:
            run: ejecución raíz que entrega LangChain al terminar (``on_end``).
        """
        q = [run]
        while q:
            r = q.pop()
            if r.child_runs:
                q.extend(r.child_runs)
            if r.run_type == "chat_model":
                self.called_tools.append(r.outputs["generations"][0][0]["message"]["kwargs"]["tool_calls"])


def extract_tool_info(tool_calls: list, schema_name: str = "Memory") -> str:
    """Resume lo que hizo Trustcall: documentos actualizados (parches) y documentos nuevos.

    Args:
        tool_calls: ``spy.called_tools`` (lista de listas de llamadas a herramientas).
        schema_name: nombre de la herramienta del esquema (por ejemplo ``"ToDo"``).

    Returns:
        Un texto con el plan y el contenido de cada actualización y de cada documento nuevo.
    """
    changes = []
    for call_group in tool_calls:
        for call in call_group:
            if call["name"] == "PatchDoc":
                patches = call["args"].get("patches") or [{}]  # (defensivo: puede no haber parches)
                changes.append(
                    {
                        "type": "update",
                        "doc_id": call["args"]["json_doc_id"],
                        "planned_edits": call["args"]["planned_edits"],
                        "value": patches[0].get("value"),
                    }
                )
            elif call["name"] == schema_name:
                changes.append({"type": "new", "value": call["args"]})

    result_parts = []
    for change in changes:
        if change["type"] == "update":
            result_parts.append(
                f"Documento {change['doc_id']} actualizado:\n"
                f"Plan: {change['planned_edits']}\n"
                f"Contenido añadido: {change['value']}"
            )
        else:
            result_parts.append(f"Nuevo {schema_name} creado:\nContenido: {change['value']}")
    return "\n\n".join(result_parts)


class Profile(BaseModel):
    """Este es el perfil del usuario con el que estás chateando"""

    name: Optional[str] = Field(description="El nombre del usuario", default=None)
    location: Optional[str] = Field(description="El lugar donde está el usuario", default=None)
    job: Optional[str] = Field(description="El trabajo del usuario", default=None)
    connections: list[str] = Field(
        description="Conexiones personales del usuario, como familiares, amigos o compañeros de trabajo",
        default_factory=list,
    )
    interests: list[str] = Field(description="Intereses que tiene el usuario", default_factory=list)


class ToDo(BaseModel):
    """Una tarea de la lista del usuario."""

    task: str = Field(description="La tarea que hay que completar.")
    time_to_complete: Optional[int] = Field(description="Tiempo estimado para completar la tarea (minutos).")
    deadline: Optional[datetime] = Field(
        description="Fecha límite para completar la tarea (si procede)", default=None
    )
    solutions: list[str] = Field(
        description=(
            "Lista de soluciones concretas y accionables (por ejemplo, ideas específicas, proveedores de "
            "servicios u opciones concretas relevantes para completar la tarea)"
        ),
        min_length=1,  # el curso usa ``min_items=1`` (obsoleto en Pydantic v2)
        default_factory=list,
    )
    status: Literal["not started", "in progress", "done", "archived"] = Field(
        description="Estado actual de la tarea", default="not started"
    )


class UpdateMemory(TypedDict):
    """Decisión sobre qué tipo de memoria actualizar"""

    update_type: Literal["user", "todo", "instructions"]


# ``{task_maistro_role}`` es lo único nuevo respecto al módulo 5: el rol llega desde la configuración.
MODEL_SYSTEM_MESSAGE = """{task_maistro_role}
""" + IDIOMA + """

Tienes una memoria a largo plazo que registra tres cosas:
1. El perfil del usuario (información general sobre él)
2. La lista de tareas (ToDo) del usuario
3. Instrucciones generales para actualizar la lista de tareas

Este es el perfil actual del usuario (puede estar vacío si aún no se ha recogido información):
<user_profile>
{user_profile}
</user_profile>

Esta es la lista de tareas actual (puede estar vacía si aún no se ha añadido ninguna):
<todo>
{todo}
</todo>

Estas son las preferencias actuales indicadas por el usuario para actualizar la lista de tareas (pueden estar vacías si aún no se ha indicado ninguna):
<instructions>
{instructions}
</instructions>

Estas son tus instrucciones para razonar sobre los mensajes del usuario:

1. Razona con cuidado sobre los mensajes del usuario tal y como se presentan a continuación.

2. Decide si hay que actualizar alguna parte de tu memoria a largo plazo:
- Si el usuario ha dado información personal, actualiza su perfil llamando a la herramienta UpdateMemory con el tipo `user`
- Si se mencionan tareas, actualiza la lista de tareas llamando a la herramienta UpdateMemory con el tipo `todo`
- Si el usuario ha indicado preferencias sobre cómo actualizar la lista de tareas, actualiza las instrucciones llamando a la herramienta UpdateMemory con el tipo `instructions`

3. Dile al usuario que has actualizado tu memoria, si procede:
- No le digas al usuario que has actualizado su perfil
- Dile al usuario cuándo actualizas la lista de tareas
- No le digas al usuario que has actualizado las instrucciones

4. Ante la duda, actualiza la lista de tareas. No hace falta pedir permiso explícito.

5. Responde con naturalidad al usuario después de llamar a la herramienta para guardar memorias, o si no se llamó a ninguna herramienta."""

TRUSTCALL_INSTRUCTION = """Reflexiona sobre la siguiente interacción.

Usa las herramientas proporcionadas para conservar las memorias necesarias sobre el usuario.

Usa llamadas a herramientas en paralelo para gestionar a la vez las actualizaciones y las inserciones.

Hora del sistema: {time}"""

CREATE_INSTRUCTIONS = """Reflexiona sobre la siguiente interacción.

A partir de esta interacción, actualiza tus instrucciones sobre cómo actualizar los elementos de la lista de tareas.

Usa cualquier comentario del usuario para actualizar cómo le gusta que se añadan los elementos, etc.

Tus instrucciones actuales son:

<current_instructions>
{current_instructions}
</current_instructions>"""


# =============================================================================
# EL GRAFO DESPLEGADO · task_maistro (módulo 5 + Configuration)
# =============================================================================
def construir_task_maistro(llm, checkpointer=None, store=None):
    """Construye el grafo ``task_maistro`` que se despliega en la Lección 2.

    Es el agente del módulo 5 con dos cambios: lee ``user_id``, ``todo_category`` y
    ``task_maistro_role`` de ``Configuration`` y el espacio de nombres de cada memoria es
    ``(tipo, todo_category, user_id)``.

    Cuando el grafo se sirve con ``langgraph dev``/Docker NO se le pasa ``checkpointer`` ni ``store``:
    los aporta la plataforma (Postgres en el despliegue).

    Args:
        llm: modelo de chat con soporte de llamada a herramientas.
        checkpointer: memoria a corto plazo (solo para ejecutarlo fuera del servidor).
        store: memoria a largo plazo (solo para ejecutarlo fuera del servidor).

    Returns:
        El grafo compilado.
    """
    profile_extractor = create_extractor(llm, tools=[Profile], tool_choice="Profile")

    def task_mAIstro(state: MessagesState, config: RunnableConfig, store: BaseStore):
        """Carga las memorias del Store y las usa para personalizar la respuesta."""
        configurable = Configuration.from_runnable_config(config)
        user_id = configurable.user_id
        todo_category = configurable.todo_category
        task_maistro_role = configurable.task_maistro_role

        memories = store.search(("profile", todo_category, user_id))
        user_profile = memories[0].value if memories else None

        memories = store.search(("todo", todo_category, user_id))
        todo = "\n".join(f"{mem.value}" for mem in memories)

        memories = store.search(("instructions", todo_category, user_id))
        instructions = memories[0].value if memories else ""

        system_msg = MODEL_SYSTEM_MESSAGE.format(
            task_maistro_role=task_maistro_role,
            user_profile=user_profile,
            todo=todo,
            instructions=instructions,
        )
        response = llm.bind_tools([UpdateMemory], parallel_tool_calls=False).invoke(
            [SystemMessage(content=system_msg)] + state["messages"]
        )
        return {"messages": [response]}

    def update_profile(state: MessagesState, config: RunnableConfig, store: BaseStore):
        """Reflexiona sobre el historial del chat y actualiza el perfil."""
        configurable = Configuration.from_runnable_config(config)
        namespace = ("profile", configurable.todo_category, configurable.user_id)

        existing_items = store.search(namespace)
        tool_name = "Profile"
        existing_memories = (
            [(item.key, tool_name, item.value) for item in existing_items] if existing_items else None
        )

        # [:-1] quita la llamada a herramienta del agente, que aún no tiene su ToolMessage
        instruccion = TRUSTCALL_INSTRUCTION.format(time=datetime.now().isoformat())
        updated_messages = list(
            merge_message_runs(messages=[SystemMessage(content=instruccion)] + state["messages"][:-1])
        )
        result = profile_extractor.invoke({"messages": updated_messages, "existing": existing_memories})

        for r, rmeta in zip(result["responses"], result["response_metadata"]):
            store.put(namespace, rmeta.get("json_doc_id", str(uuid.uuid4())), r.model_dump(mode="json"))

        tool_calls = state["messages"][-1].tool_calls
        return {"messages": [{"role": "tool", "content": "perfil actualizado", "tool_call_id": tool_calls[0]["id"]}]}

    def update_todos(state: MessagesState, config: RunnableConfig, store: BaseStore):
        """Reflexiona sobre el historial del chat y actualiza la lista de tareas."""
        configurable = Configuration.from_runnable_config(config)
        namespace = ("todo", configurable.todo_category, configurable.user_id)

        existing_items = store.search(namespace)
        tool_name = "ToDo"
        existing_memories = (
            [(item.key, tool_name, item.value) for item in existing_items] if existing_items else None
        )

        instruccion = TRUSTCALL_INSTRUCTION.format(time=datetime.now().isoformat())
        updated_messages = list(
            merge_message_runs(messages=[SystemMessage(content=instruccion)] + state["messages"][:-1])
        )

        spy = Spy()
        todo_extractor = create_extractor(
            llm, tools=[ToDo], tool_choice=tool_name, enable_inserts=True
        ).with_listeners(on_end=spy)
        result = todo_extractor.invoke({"messages": updated_messages, "existing": existing_memories})

        for r, rmeta in zip(result["responses"], result["response_metadata"]):
            store.put(namespace, rmeta.get("json_doc_id", str(uuid.uuid4())), r.model_dump(mode="json"))

        tool_calls = state["messages"][-1].tool_calls
        todo_update_msg = extract_tool_info(spy.called_tools, tool_name)
        return {"messages": [{"role": "tool", "content": todo_update_msg, "tool_call_id": tool_calls[0]["id"]}]}

    def update_instructions(state: MessagesState, config: RunnableConfig, store: BaseStore):
        """Reflexiona sobre el historial del chat y actualiza las instrucciones."""
        configurable = Configuration.from_runnable_config(config)
        namespace = ("instructions", configurable.todo_category, configurable.user_id)

        existing_memory = store.get(namespace, "user_instructions")
        system_msg = CREATE_INSTRUCTIONS.format(
            current_instructions=existing_memory.value if existing_memory else None
        )
        new_memory = llm.invoke(
            [SystemMessage(content=system_msg)]
            + state["messages"][:-1]
            + [HumanMessage(content="Por favor, actualiza las instrucciones según la conversación")]
        )
        store.put(namespace, "user_instructions", {"memory": new_memory.content})
        tool_calls = state["messages"][-1].tool_calls
        return {
            "messages": [{"role": "tool", "content": "instrucciones actualizadas", "tool_call_id": tool_calls[0]["id"]}]
        }

    def route_message(
        state: MessagesState, config: RunnableConfig
    ) -> Literal["__end__", "update_todos", "update_instructions", "update_profile"]:
        """Arista condicional: decide si hay que actualizar la memoria y cuál."""
        message = state["messages"][-1]
        if len(message.tool_calls) == 0:
            return END
        tipo = message.tool_calls[0]["args"]["update_type"]
        if tipo == "user":
            return "update_profile"
        elif tipo == "todo":
            return "update_todos"
        elif tipo == "instructions":
            return "update_instructions"
        raise ValueError(f"Tipo de memoria desconocido: {tipo}")

    # ``config_schema`` publica los campos configurables (Studio y la API de assistants los usan). Es lo que
    # usa el curso; en LangGraph 1.x está obsoleto (avisa) a favor de ``context_schema`` (no probado aquí).
    builder = StateGraph(MessagesState, config_schema=Configuration)
    builder.add_node("task_mAIstro", task_mAIstro)
    builder.add_node("update_todos", update_todos)
    builder.add_node("update_profile", update_profile)
    builder.add_node("update_instructions", update_instructions)
    builder.add_edge(START, "task_mAIstro")
    builder.add_conditional_edges("task_mAIstro", route_message)
    builder.add_edge("update_todos", "task_mAIstro")
    builder.add_edge("update_profile", "task_mAIstro")
    builder.add_edge("update_instructions", "task_mAIstro")
    return builder.compile(checkpointer=checkpointer, store=store)


# Grafo para el servidor (``langgraph.json`` apunta a ``...:graph_task_maistro``). Sin checkpointer ni
# store: la plataforma los aporta. Solo se construye si hay clave, para poder importar el fichero sin ella.
graph_task_maistro = construir_task_maistro(obtener_modelo()) if hay_clave() else None


# =============================================================================
# LECCIÓN 2 · FICHEROS DEL DESPLIEGUE
# =============================================================================
# Con ``langgraph.json`` + el código + ``requirements.txt`` ya se puede construir la imagen.
# Aquí se generan los mismos ficheros que el curso (carpeta ``module-6/deployment``), adaptados para que el
# grafo salga de ESTE programa copiado como ``task_maistro.py`` (el curso trae ``task_maistro.py`` y
# ``configuration.py`` por separado; aquí van juntos).
LANGGRAPH_JSON = """{
    "dockerfile_lines": [],
    "graphs": {
      "task_maistro": "./task_maistro.py:graph_task_maistro"
    },
    "python_version": "3.11",
    "dependencies": [
      "."
    ]
  }
"""

# Las del curso, más las dos que importa este programa y el curso no necesita (``langchain`` para
# ``init_chat_model`` y ``python-dotenv`` para ``load_dotenv``).
REQUIREMENTS_DESPLIEGUE = """langgraph
langchain
langchain-core>=1.2.28
langchain-community
langchain-openai>=1.1.14
langchain-text-splitters>=1.1.2
trustcall
langsmith>=0.7.31
aiohttp>=3.13.4
python-dotenv
"""

# Idéntico al del curso: tres contenedores (API, Redis y Postgres). ``my-image`` es el nombre que se da con
# ``langgraph build -t my-image``. Sustituye las claves de ejemplo por las tuyas (¡no las subas a Git!).
DOCKER_COMPOSE = """volumes:
    langgraph-data:
        driver: local
services:
    langgraph-redis:
        image: redis:6
        healthcheck:
            test: redis-cli ping
            interval: 5s
            timeout: 1s
            retries: 5
        ports:
            - "6379:6379"
    langgraph-postgres:
        image: postgres:16
        ports:
            - "5432:5432"
        environment:
            POSTGRES_DB: postgres
            POSTGRES_USER: postgres
            POSTGRES_PASSWORD: postgres
        volumes:
            - langgraph-data:/var/lib/postgresql/data
        healthcheck:
            test: pg_isready -U postgres
            start_period: 10s
            timeout: 1s
            retries: 5
            interval: 5s
    langgraph-api:
        image: "my-image"
        ports:
            - "8123:8000"
        depends_on:
            langgraph-redis:
                condition: service_healthy
            langgraph-postgres:
                condition: service_healthy
        environment:
            REDIS_URI: redis://langgraph-redis:6379
            OPENAI_API_KEY: "your_openai_api_key"
            LANGSMITH_API_KEY: "your_langsmith_api_key"
            POSTGRES_URI: postgres://postgres:postgres@langgraph-postgres:5432/postgres?sslmode=disable
"""


def demo_despliegue(carpeta: Optional[str] = None) -> None:
    """Lecciones 1-2: muestra los ficheros del despliegue y, si se indica una carpeta, los escribe.

    No usa modelo ni servidor. Sin ``carpeta`` solo imprime; **no escribe nada**.

    Args:
        carpeta: carpeta de destino (se crea si no existe). Recibe ``langgraph.json``,
            ``requirements.txt``, ``docker-compose-example.yml`` y ``task_maistro.py`` (copia de este
            programa).
    """
    print("\n===== Lecciones 1-2 · Ficheros del despliegue =====")
    ficheros = {
        "langgraph.json": LANGGRAPH_JSON,
        "requirements.txt": REQUIREMENTS_DESPLIEGUE,
        "docker-compose-example.yml": DOCKER_COMPOSE,
    }
    if carpeta is None:
        for nombre, contenido in ficheros.items():
            print(f"\n--- {nombre} ---\n{contenido}")
        print("(no se ha escrito nada; pasa una carpeta: ``despliegue CARPETA``)")
    else:
        destino = Path(carpeta)
        destino.mkdir(parents=True, exist_ok=True)
        for nombre, contenido in ficheros.items():
            (destino / nombre).write_text(contenido, encoding="utf-8")
        shutil.copyfile(Path(__file__), destino / "task_maistro.py")
        print(f"Escritos en {destino.resolve()}:")
        for nombre in [*ficheros, "task_maistro.py"]:
            print(f"  - {nombre}")

    print(
        "\nSiguientes pasos (desde la carpeta del despliegue; requieren Docker en marcha, NO probados aquí):\n"
        "  1. pip install -U langgraph-cli\n"
        "  2. langgraph build -t my-image            # construye la imagen\n"
        "  3. docker compose -f docker-compose-example.yml up   # arranca API + Redis + Postgres\n"
        "  4. API en http://localhost:8123 (documentación en /docs) · Studio con la URL del despliegue\n"
        "Alternativa sin Docker para desarrollar: ``langgraph dev`` (URL http://127.0.0.1:2024)."
    )


# =============================================================================
# DEMO LOCAL · el mismo grafo en el propio proceso (necesita clave)
# =============================================================================
def demo_local() -> None:
    """Ejecuta ``task_maistro`` sin servidor, con ``MemorySaver`` e ``InMemoryStore`` (como en el módulo 5).

    Sirve para comprobar el grafo antes de desplegarlo. Todo se pierde al terminar el programa.
    """
    print("\n===== Grafo en el propio proceso (sin servidor) =====")
    grafo = construir_task_maistro(obtener_modelo(), checkpointer=MemorySaver(), store=InMemoryStore())
    config = {"configurable": {"thread_id": "1", "user_id": "Test"}}
    entrada = (
        "Añade una tarea para terminar de reservar el viaje a Hong Kong antes del final de la próxima "
        "semana. Añade también otra para devolver la llamada a mis padres sobre los planes de Acción de Gracias."
    )
    for chunk in grafo.stream({"messages": [HumanMessage(content=entrada)]}, config, stream_mode="values"):
        chunk["messages"][-1].pretty_print()


# =============================================================================
# CLIENTES · utilidades comunes
# =============================================================================
async def conectar(url: str):
    """Crea el cliente del SDK y comprueba que el servidor responde y sirve ``task_maistro``.

    Args:
        url: dirección del servidor (``URL_LOCAL`` o ``URL_DOCKER``).

    Returns:
        El cliente (``langgraph_sdk.get_client``) o ``None`` si no se puede usar (se explica el motivo).
    """
    try:
        from langgraph_sdk import get_client
    except ImportError:
        print("Se omite: falta el paquete langgraph-sdk (pip install langgraph-sdk).")
        return None

    client = get_client(url=url)
    try:
        asistentes = await client.assistants.search()
    except Exception as error:  # servidor apagado, URL errónea…
        print(f"Se omite: no hay servidor en {url} ({type(error).__name__}). Lanza antes «langgraph dev» o el Docker del curso.")
        return None
    grafos = sorted({a["graph_id"] for a in asistentes})
    if NOMBRE_GRAFO not in grafos:
        print(f"Se omite: el servidor sirve {grafos}, no «{NOMBRE_GRAFO}» (ver la guía, ``langgraph.json``).")
        return None
    return client


async def mostrar_hilo(client, thread_id: str) -> None:
    """Imprime los mensajes guardados en un hilo (``threads.get_state``).

    Args:
        client: cliente del SDK.
        thread_id: identificador del hilo.
    """
    estado = await client.threads.get_state(thread_id)
    for m in convert_to_messages(estado["values"]["messages"]):
        m.pretty_print()


async def transmitir_tokens(client, thread_id: str, graph_id: str, texto: str, config: dict, **extra) -> None:
    """Lanza un run y va imprimiendo los tokens según llegan (``stream_mode="messages-tuple"``).

    Args:
        client: cliente del SDK.
        thread_id: hilo donde se ejecuta.
        graph_id: nombre del grafo o ``assistant_id``.
        texto: mensaje del usuario (``None`` si se reanuda desde un ``checkpoint_id`` sin entrada nueva).
        config: configuración con ``user_id`` (y lo que haga falta).
        **extra: más argumentos de ``runs.stream`` (por ejemplo ``checkpoint_id``).
    """
    entrada = {"messages": [HumanMessage(content=texto)]} if texto is not None else None
    async for chunk in client.runs.stream(
        thread_id, graph_id, input=entrada, config=config, stream_mode="messages-tuple", **extra
    ):
        if chunk.event == "messages":
            # ``chunk.data`` es [fragmento_de_mensaje, metadatos]; solo el primero trae ``content``
            print("".join(d["content"] for d in chunk.data if "content" in d), end="", flush=True)
    print()


def argumentos_url(resto: list) -> str:
    """Devuelve la URL pasada tras el nombre de la demo o ``URL_LOCAL`` si no hay ninguna.

    Args:
        resto: argumentos que quedan tras el nombre de la demo.

    Returns:
        La URL indicada o ``URL_LOCAL``.
    """
    return resto[0] if resto and resto[0].startswith("http") else URL_LOCAL


# =============================================================================
# LECCIÓN 3 · CONEXIÓN A UN DESPLIEGUE (SDK)
# =============================================================================
async def demo_sdk(url: str = URL_LOCAL) -> None:
    """Lección 3: runs, hilos, streaming, estado, copia, bifurcación (*fork*) y Store con el SDK.

    Args:
        url: dirección del servidor.
    """
    print("\n===== Lección 3 · SDK: runs, hilos, bifurcación y Store =====")
    client = await conectar(url)
    if client is None:
        return
    config = {"configurable": {"user_id": "Test"}}

    # --- Hilos y runs ---
    hilo = await client.threads.create()
    print("Hilo:", hilo["thread_id"])
    print("Runs del hilo recién creado:", await client.runs.list(hilo["thread_id"]))

    entrada = (
        "Añade una tarea para terminar de reservar el viaje a Hong Kong antes del final de la próxima "
        "semana. Añade también otra para devolver la llamada a mis padres sobre los planes de Acción de Gracias."
    )
    await client.runs.create(
        hilo["thread_id"], NOMBRE_GRAFO, input={"messages": [HumanMessage(content=entrada)]}, config=config
    )

    hilo = await client.threads.create()  # hilo nuevo: el contexto de la conversación no se comparte
    run = await client.runs.create(
        hilo["thread_id"],
        NOMBRE_GRAFO,
        input={"messages": [HumanMessage(content="Dame un resumen de todas las tareas.")]},
        config=config,
    )
    print("Estado del run al crearlo:", (await client.runs.get(hilo["thread_id"], run["run_id"]))["status"])
    await client.runs.join(hilo["thread_id"], run["run_id"])  # bloquea hasta que termina
    print("Estado del run tras join:", (await client.runs.get(hilo["thread_id"], run["run_id"]))["status"])

    # --- Streaming de tokens ---
    print("\nStreaming de tokens:")
    await transmitir_tokens(client, hilo["thread_id"], NOMBRE_GRAFO, "¿En qué tarea debería centrarme primero?", config)

    # --- Estado, copia e historial del hilo ---
    print("\nEstado del hilo:")
    await mostrar_hilo(client, hilo["thread_id"])

    copia = await client.threads.copy(hilo["thread_id"])
    print("\nEstado del hilo copiado (idéntico):")
    await mostrar_hilo(client, copia["thread_id"])

    # --- Bifurcación (fork): reescribir un mensaje previo y continuar desde ese checkpoint ---
    estados = await client.threads.get_history(hilo["thread_id"])  # del más reciente al más antiguo
    a_bifurcar = estados[-2]  # el estado tras recibir el primer mensaje humano
    print("\nBifurcamos el mensaje:", a_bifurcar["values"]["messages"][0]["content"])
    print("Siguiente nodo:", a_bifurcar["next"], "· checkpoint:", a_bifurcar["checkpoint_id"])

    # Con el MISMO ``id`` el reductor de mensajes SOBRESCRIBE el mensaje en lugar de añadir uno nuevo
    entrada_bifurcada = {
        "messages": HumanMessage(
            content="Dame un resumen de todas las tareas que hay que hacer la próxima semana.",
            id=a_bifurcar["values"]["messages"][0]["id"],
        )
    }
    config_bifurcada = await client.threads.update_state(
        hilo["thread_id"], entrada_bifurcada, checkpoint_id=a_bifurcar["checkpoint_id"]
    )
    print("\nEjecución desde el checkpoint bifurcado:")
    await transmitir_tokens(
        client, hilo["thread_id"], NOMBRE_GRAFO, None, config, checkpoint_id=config_bifurcada["checkpoint_id"]
    )

    # --- Store (memoria a largo plazo) del despliegue ---
    espacio = ("todo", "general", "Test")  # (tipo, todo_category, user_id): el que usa el grafo
    items = await client.store.search_items(espacio, limit=5, offset=0)
    print(f"\nTareas guardadas en {espacio}: {len(items['items'])}")
    for item in items["items"]:
        print(f"  [{item['key']}] {item['value'].get('task')}")

    clave = str(uuid.uuid4())
    await client.store.put_item(("testing", "Test"), key=clave, value={"todo": "Probar put_item del SDK"})
    items = await client.store.search_items(("testing", "Test"), limit=5, offset=0)
    print("Tras put_item:", [i["key"] for i in items["items"]])
    await client.store.delete_item(("testing", "Test"), key=clave)
    items = await client.store.search_items(("testing", "Test"), limit=5, offset=0)
    print("Tras delete_item:", [i["key"] for i in items["items"]])


async def demo_remoto(url: str = URL_LOCAL) -> None:
    """Lección 3: usa el grafo desplegado como si fuera un grafo local con ``RemoteGraph``.

    El curso solo crea el ``RemoteGraph``; la invocación es ampliación nuestra.

    Args:
        url: dirección del servidor.
    """
    print("\n===== Lección 3 · RemoteGraph =====")
    if await conectar(url) is None:
        return
    from langgraph.pregel.remote import RemoteGraph

    grafo_remoto = RemoteGraph(NOMBRE_GRAFO, url=url)
    resultado = grafo_remoto.invoke(
        {"messages": [HumanMessage(content="Dame un resumen de todas las tareas.")]},
        config={"configurable": {"user_id": "Test"}},
    )
    # RemoteGraph devuelve los mensajes como diccionarios: se convierten para imprimirlos
    convert_to_messages(resultado["messages"])[-1].pretty_print()


# =============================================================================
# LECCIÓN 4 · DOUBLE TEXTING
# =============================================================================
async def demo_doble(url: str = URL_LOCAL) -> None:
    """Lección 4: las cuatro estrategias ante una segunda petición mientras la primera sigue en marcha.

    * ``reject``: se rechaza la segunda hasta que termine la primera.
    * ``enqueue``: la segunda espera a que termine la primera y se ejecuta después.
    * ``interrupt``: se interrumpe la primera (lo hecho hasta entonces **se conserva** en el hilo).
    * ``rollback``: se interrumpe la primera y se **elimina** del hilo.

    Args:
        url: dirección del servidor.
    """
    print("\n===== Lección 4 · Double texting =====")
    client = await conectar(url)
    if client is None:
        return
    import httpx

    config = {"configurable": {"user_id": "Test-Double-Texting"}}

    def msg(texto: str) -> dict:
        return {"messages": [HumanMessage(content=texto)]}

    # --- reject ---
    print("\n--- reject ---")
    hilo = await client.threads.create()
    run = await client.runs.create(
        hilo["thread_id"], NOMBRE_GRAFO, input=msg("Añade una tarea para hacer seguimiento con DI Repairs."), config=config
    )
    try:
        await client.runs.create(
            hilo["thread_id"],
            NOMBRE_GRAFO,
            input=msg("Añade una tarea para montar la cómoda en la pared."),
            config=config,
            multitask_strategy="reject",
        )
    except httpx.HTTPStatusError as e:
        print("No se pudo iniciar el run concurrente:", e)
    await client.runs.join(hilo["thread_id"], run["run_id"])
    await mostrar_hilo(client, hilo["thread_id"])

    # --- enqueue ---
    print("\n--- enqueue ---")
    hilo = await client.threads.create()
    await client.runs.create(
        hilo["thread_id"], NOMBRE_GRAFO, input=msg("Envía a Erik su camiseta de regalo este fin de semana."), config=config
    )
    segundo = await client.runs.create(
        hilo["thread_id"],
        NOMBRE_GRAFO,
        input=msg("Saca dinero y paga a la niñera dos semanas. Hazlo antes del viernes."),
        config=config,
        multitask_strategy="enqueue",
    )
    await client.runs.join(hilo["thread_id"], segundo["run_id"])
    await mostrar_hilo(client, hilo["thread_id"])

    # --- interrupt ---
    print("\n--- interrupt ---")
    hilo = await client.threads.create()
    interrumpido = await client.runs.create(
        hilo["thread_id"], NOMBRE_GRAFO, input=msg("Dame un resumen de mis tareas que vencen mañana."), config=config
    )
    await asyncio.sleep(1)  # deja que el primer run avance y guarde algo en el hilo
    segundo = await client.runs.create(
        hilo["thread_id"],
        NOMBRE_GRAFO,
        input=msg("Déjalo, crea una tarea para pedir el jamón de Acción de Gracias antes del próximo viernes."),
        config=config,
        multitask_strategy="interrupt",
    )
    await client.runs.join(hilo["thread_id"], segundo["run_id"])
    await mostrar_hilo(client, hilo["thread_id"])
    print("Estado del primer run:", (await client.runs.get(hilo["thread_id"], interrumpido["run_id"]))["status"])

    # --- rollback ---
    print("\n--- rollback ---")
    hilo = await client.threads.create()
    revertido = await client.runs.create(
        hilo["thread_id"], NOMBRE_GRAFO, input=msg("Añade una tarea para llamar y pedir cita en yoga."), config=config
    )
    segundo = await client.runs.create(
        hilo["thread_id"],
        NOMBRE_GRAFO,
        input=msg("Mejor añade una tarea para pasar por yoga en persona el domingo."),
        config=config,
        multitask_strategy="rollback",
    )
    await client.runs.join(hilo["thread_id"], segundo["run_id"])
    await mostrar_hilo(client, hilo["thread_id"])
    try:
        await client.runs.get(hilo["thread_id"], revertido["run_id"])
        print("El primer run SIGUE existiendo (no esperado con rollback).")
    except httpx.HTTPStatusError:
        print("El run original se eliminó correctamente.")


# =============================================================================
# LECCIÓN 5 · ASSISTANTS
# =============================================================================
ROL_PERSONAL = """Eres un asistente personal de tareas amable y organizado. Tu principal objetivo es ayudar a los usuarios a estar al día con sus tareas y compromisos personales. En concreto:

- Ayuda a registrar y organizar las tareas personales
- Cuando des un «resumen de tareas»:
  1. Lista todas las tareas actuales agrupadas por fecha límite (atrasadas, hoy, esta semana, futuras)
  2. Destaca las tareas sin fecha límite y anima con suavidad a añadirla
  3. Señala las tareas que parezcan importantes pero carezcan de estimación de tiempo
- Pregunta de forma proactiva por la fecha límite cuando se añadan tareas sin ella
- Mantén un tono de apoyo mientras ayudas al usuario a cumplir lo que se propone
- Ayuda a priorizar las tareas según su fecha límite y su importancia

Tu estilo de comunicación debe ser alentador y servicial, nunca crítico.

Cuando a una tarea le falte la fecha límite, responde algo como «Veo que [tarea] aún no tiene fecha límite. ¿Quieres añadir una para que podamos hacerle mejor seguimiento?»"""

ROL_TRABAJO = """Eres un asistente de tareas laborales, centrado y eficiente.

Tu principal objetivo es ayudar a los usuarios a gestionar sus compromisos de trabajo con plazos realistas.

En concreto:

- Ayuda a registrar y organizar las tareas de trabajo
- Cuando des un «resumen de tareas»:
  1. Lista todas las tareas actuales agrupadas por fecha límite (atrasadas, hoy, esta semana, futuras)
  2. Destaca las tareas sin fecha límite y anima con suavidad a añadirla
  3. Señala las tareas que parezcan importantes pero carezcan de estimación de tiempo
- Al hablar de tareas nuevas, sugiere que el usuario aporte plazos realistas según el tipo de tarea:
  • Funcionalidades de Developer Relations: normalmente 1 día
  • Revisiones de lecciones del curso / comentarios: normalmente 2 días
  • Sprints de documentación: normalmente 3 días
- Ayuda a priorizar las tareas según las fechas límite y las dependencias del equipo
- Mantén un tono profesional mientras ayudas al usuario a cumplir lo que se propone

Tu estilo de comunicación debe ser de apoyo pero práctico.

Cuando a una tarea le falte la fecha límite, responde algo como «Veo que [tarea] aún no tiene fecha límite. Según tareas similares, podría llevar [plazo sugerido]. ¿Quieres fijar una fecha límite teniendo esto en cuenta?»"""


async def ejecutar_asistente(client, assistant_id: str, texto: str, thread_id: Optional[str] = None) -> str:
    """Lanza un run con un asistente e imprime el último mensaje de cada actualización de ``values``.

    Args:
        client: cliente del SDK.
        assistant_id: identificador del asistente (no el nombre del grafo).
        texto: mensaje del usuario.
        thread_id: hilo existente; si es ``None`` se crea uno nuevo.

    Returns:
        El identificador del hilo usado (para seguir la conversación en él).
    """
    if thread_id is None:
        thread_id = (await client.threads.create())["thread_id"]
    async for chunk in client.runs.stream(
        thread_id,
        assistant_id,
        input={"messages": [HumanMessage(content=texto)]},
        stream_mode="values",
    ):
        if chunk.event == "values":
            convert_to_messages(chunk.data["messages"])[-1].pretty_print()
    return thread_id


async def demo_asistentes(url: str = URL_LOCAL) -> None:
    """Lección 5: crea un asistente personal y otro de trabajo del mismo grafo, los usa y los borra.

    El curso los deja creados; aquí se borran al final (ampliación nuestra) para no ensuciar el
    servidor, sobre todo el de Docker, que guarda en Postgres.

    Args:
        url: dirección del servidor.
    """
    print("\n===== Lección 5 · Assistants =====")
    client = await conectar(url)
    if client is None:
        return

    # Crear con una configuración mínima y actualizar después (como hace el curso con el personal)
    personal = await client.assistants.create(NOMBRE_GRAFO, config={"configurable": {"todo_category": "personal"}})
    print("Personal (recién creado):", personal["assistant_id"], personal["config"])
    personal = await client.assistants.update(
        personal["assistant_id"],
        config={"configurable": {"todo_category": "personal", "user_id": "lance", "task_maistro_role": ROL_PERSONAL}},
    )
    print("Personal (actualizado): versión", personal["version"])

    trabajo = await client.assistants.create(
        NOMBRE_GRAFO,
        config={"configurable": {"todo_category": "work", "user_id": "lance", "task_maistro_role": ROL_TRABAJO}},
    )

    # Buscar. OJO: la búsqueda devuelve también el asistente por defecto que crea el servidor por cada grafo
    todos = await client.assistants.search()
    print("\nAsistentes en el servidor:")
    for a in todos:
        print({"assistant_id": a["assistant_id"], "graph_id": a["graph_id"], "version": a["version"], "config": a["config"].get("configurable", {}).get("todo_category")})

    # Borrar uno temporal (por su identificador, nunca por posición en la lista)
    temporal = await client.assistants.create(NOMBRE_GRAFO, config={"configurable": {"todo_category": "temporal"}})
    await client.assistants.delete(temporal["assistant_id"])
    quedan = {a["assistant_id"] for a in await client.assistants.search()}
    print("\nTemporal borrado:", temporal["assistant_id"] not in quedan)

    # Usarlos: el asistente de trabajo debe exigir fecha límite; el personal, resumir con formato
    print("\n--- Asistente de trabajo ---")
    hilo = await ejecutar_asistente(
        client,
        trabajo["assistant_id"],
        "Crea o actualiza estas tareas: 1) Volver a grabar la lección 5 del módulo 6 antes de que acabe hoy. "
        "2) Actualizar audioUX antes del próximo lunes.",
    )
    hilo = await ejecutar_asistente(client, trabajo["assistant_id"], "Crea otra tarea: cerrar el conjunto de tutoriales de generación de informes.")
    await ejecutar_asistente(client, trabajo["assistant_id"], "Vale, para esta tarea que esté hecha para el próximo martes.", hilo)

    print("\n--- Asistente personal ---")
    await ejecutar_asistente(
        client,
        personal["assistant_id"],
        "Crea tareas: 1) Mirar clases de natación para el bebé este fin de semana. 2) Para el viaje de invierno, revisar los puntos de AmEx.",
    )
    await ejecutar_asistente(client, personal["assistant_id"], "Dame un resumen de las tareas.")

    # Las tareas de cada asistente están en espacios de nombres distintos (todo_category)
    for categoria in ("work", "personal"):
        items = await client.store.search_items(("todo", categoria, "lance"), limit=10, offset=0)
        print(f"\nTareas en ('todo', '{categoria}', 'lance'): {len(items['items'])}")

    # Limpieza (nuestra): borrar los dos asistentes y sus tareas de prueba
    for a in (personal, trabajo):
        await client.assistants.delete(a["assistant_id"])
    print("\nAsistentes de la demo borrados.")


# =============================================================================
# PROGRAMA PRINCIPAL
# =============================================================================
DEMOS_CLIENTE = {
    "sdk": demo_sdk,
    "remoto": demo_remoto,
    "doble": demo_doble,
    "asistentes": demo_asistentes,
}


def main(argumentos: list) -> None:
    """Ejecuta las demos pedidas por la línea de comandos.

    Sin argumentos, ejecuta solo ``despliegue`` (no necesita modelo ni servidor).

    Args:
        argumentos: nombres de demos: ``despliegue [CARPETA]``, ``local``, ``sdk``, ``remoto``,
            ``doble``, ``asistentes`` o ``clientes`` (las cuatro últimas), cada una con una URL opcional.
    """
    pedidas = list(argumentos) or ["despliegue"]
    i = 0
    while i < len(pedidas):
        nombre = pedidas[i]
        resto = pedidas[i + 1 :]
        if nombre == "despliegue":
            carpeta = resto[0] if resto and not resto[0].startswith("http") and resto[0] not in (*DEMOS_CLIENTE, "local", "clientes", "despliegue") else None
            demo_despliegue(carpeta)
            i += 2 if carpeta else 1
            continue
        if nombre == "local":
            if hay_clave():
                demo_local()
            else:
                print(f"\nSe omite «local»: falta la clave del modelo ({MODELO.split(':')[0].upper()}_API_KEY en el .env).")
        elif nombre in DEMOS_CLIENTE or nombre == "clientes":
            url = argumentos_url(resto)
            demos = list(DEMOS_CLIENTE.values()) if nombre == "clientes" else [DEMOS_CLIENTE[nombre]]
            for demo in demos:
                asyncio.run(demo(url))
            if resto and resto[0].startswith("http"):
                i += 1
        else:
            print(f"Demo desconocida: «{nombre}». Opciones: despliegue, local, {', '.join(DEMOS_CLIENTE)}, clientes.")
        i += 1


if __name__ == "__main__":
    main(sys.argv[1:])

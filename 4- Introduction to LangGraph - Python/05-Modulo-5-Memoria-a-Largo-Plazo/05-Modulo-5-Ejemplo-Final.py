"""
EJEMPLO FINAL DEL MÓDULO 5 · Agente con memoria a largo plazo (task_mAIstro)
============================================================================

Un único programa que reúne TODO lo explicado en el Módulo 5 de «Introduction to
LangGraph - Python»: el *LangGraph Store*, los chatbots con memoria (cadena, perfil con
Trustcall y colección) y el agente **task_mAIstro**, que decide cuándo y en qué tipo de
memoria guardar (perfil, lista de tareas o instrucciones).

    Lección 1 · Memoria a corto vs. largo plazo .. conceptos (perfil frente a colección; hilo
                                                    frente a usuario): ``demo_store`` los muestra.
    Lección 2 · LangGraph Store .................. ``put`` / ``get`` / ``search`` (``demo_store``) y
                                                    chatbot con memoria entre hilos (``demo_chatbot``).
    Lección 3 · Memory Schema + Profile .......... salida estructurada y Trustcall (``demo_perfil``,
                                                    ``demo_trustcall``, ``demo_complejo``).
    Lección 4 · Memory Schema + Collection ....... colección con ``enable_inserts`` (``demo_coleccion``).
    Lección 5 · Agente con memoria ............... task_mAIstro: tres memorias, ``Spy`` y ``ToolMessage``
                                                    (``demo_agente``; ``demo_chat`` para conversar).

Requisitos
----------
* ``.env`` (en la raíz de ``LangChainAcademy``) con ``OPENAI_API_KEY`` para las demos con modelo.
  La demo ``store`` NO necesita modelo ni claves.
* Paquetes: langgraph, langchain, langchain-openai, trustcall, pydantic, python-dotenv
  (y langgraph-sdk para ``sdk``).
* Todo se guarda en un ``InMemoryStore``: **desaparece al terminar el programa** (como en el curso).

Uso
---
    python 05-Modulo-5-Ejemplo-Final.py                      # solo la demo sin modelo (store)
    python 05-Modulo-5-Ejemplo-Final.py chatbot perfil       # con OPENAI_API_KEY
    python 05-Modulo-5-Ejemplo-Final.py trustcall coleccion  # el extractor y la colección
    python 05-Modulo-5-Ejemplo-Final.py agente               # task_mAIstro con las entradas del curso
    python 05-Modulo-5-Ejemplo-Final.py chat                 # conversar con task_mAIstro (terminal)
    python 05-Modulo-5-Ejemplo-Final.py todas                # todas las demos (menos chat y sdk)
    python 05-Modulo-5-Ejemplo-Final.py sdk [URL]            # con «langgraph dev» en marcha
"""

import asyncio
import os
import sys
import uuid
from datetime import datetime
from typing import List, Literal, Optional

from dotenv import load_dotenv
from langchain.chat_models import init_chat_model
from langchain_core.messages import (
    AIMessage,
    HumanMessage,
    SystemMessage,
    merge_message_runs,
)
from langchain_core.runnables import RunnableConfig
from langgraph.checkpoint.memory import MemorySaver
from langgraph.graph import END, START, MessagesState, StateGraph
from langgraph.store.base import BaseStore
from langgraph.store.memory import InMemoryStore
from pydantic import BaseModel, Field, ValidationError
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
# Límites: no está probado con DeepSeek; este módulo usa llamada a herramientas y salida
# estructurada (Trustcall, ``with_structured_output``), cuyo soporte depende del proveedor,
# y ``parallel_tool_calls=False`` es un parámetro de OpenAI.
MODELO = "openai:gpt-4o"

URL_LOCAL = "http://127.0.0.1:2024"        # servidor de ``langgraph dev``
ID_USUARIO_POR_DEFECTO = "default-user"    # el que usa el curso en Studio si no se indica ``user_id``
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


def obtener_id_usuario(config: RunnableConfig) -> str:
    """Obtiene el ``user_id`` de la configuración del grafo.

    El curso lo lee con ``config["configurable"]["user_id"]``; en Studio, si no se escribe, usa
    ``default-user``. Aquí se hace igual en todas partes para que el mismo grafo sirva en el *script* y
    en Studio. Se comprobó con ``langgraph dev`` (langgraph-api 0.16.6) que, si no se indica, el servidor
    entrega ``user_id`` como **cadena vacía** (no falta la clave), y el Store rechaza espacios de nombres
    con etiquetas vacías; por eso se usa ``or`` y no solo el valor por defecto de ``get``.

    Args:
        config: configuración de la ejecución (``{"configurable": {"user_id": ...}}``).

    Returns:
        El identificador del usuario (o ``ID_USUARIO_POR_DEFECTO`` si falta o está vacío).
    """
    return config["configurable"].get("user_id") or ID_USUARIO_POR_DEFECTO


def ejecutar(grafo, texto: str, config: dict) -> None:
    """Envía un mensaje al grafo e imprime cada actualización del último mensaje.

    Args:
        grafo: grafo compilado con ``MessagesState``.
        texto: mensaje del usuario.
        config: configuración con ``thread_id`` (memoria a corto plazo) y ``user_id`` (a largo plazo).
    """
    for chunk in grafo.stream({"messages": [HumanMessage(content=texto)]}, config, stream_mode="values"):
        chunk["messages"][-1].pretty_print()


def mostrar_memorias(store: BaseStore, namespace: tuple, titulo: str = "") -> None:
    """Imprime todo lo que hay guardado en un espacio de nombres del Store.

    Args:
        store: almacén de memoria a largo plazo.
        namespace: espacio de nombres a consultar (por ejemplo ``("todo", "Lance")``).
        titulo: texto opcional que se imprime antes del contenido.
    """
    if titulo:
        print(titulo)
    memorias = store.search(namespace)
    if not memorias:
        print("  (vacío)")
    for memoria in memorias:
        print(f"  [{memoria.key}] {memoria.value}")


# =============================================================================
# LECCIONES 1 y 2 · EL STORE (sin modelo)
# =============================================================================
def demo_store() -> None:
    """Muestra la API del Store: espacio de nombres, clave y valor; perfil frente a colección.

    No necesita modelo ni claves.
    """
    print("\n===== Lecciones 1 y 2 · LangGraph Store =====")
    in_memory_store = InMemoryStore()

    # Un espacio de nombres (como un directorio), una clave (como un archivo) y un valor (un diccionario)
    user_id = "1"
    namespace_for_memory = (user_id, "memories")
    key = str(uuid.uuid4())
    value = {"food_preference": "Me gusta la pizza"}  # el valor DEBE ser un diccionario
    in_memory_store.put(namespace_for_memory, key, value)

    # search: todas las memorias de un espacio de nombres (devuelve una lista)
    memories = in_memory_store.search(namespace_for_memory)
    print("search ->", type(memories).__name__, "con", len(memories), "elemento(s)")
    print("metadatos:", memories[0].dict())
    print("clave y valor:", memories[0].key, memories[0].value)

    # get: una memoria concreta por espacio de nombres y clave
    memory = in_memory_store.get(namespace_for_memory, key)
    print("get ->", memory.dict())

    # Perfil (una sola clave que se sobrescribe) frente a colección (una clave nueva por memoria)
    perfil: dict = {"user_name": "Lance", "interests": ["bici", "tecnología", "café"]}
    in_memory_store.put(("perfil", user_id), "user_profile", perfil)
    in_memory_store.put(("perfil", user_id), "user_profile", {**perfil, "interests": perfil["interests"] + ["pizza"]})
    print("\nPerfil (sigue habiendo UNA sola memoria):")
    mostrar_memorias(in_memory_store, ("perfil", user_id))

    for contenido in ("Me llamo Lance", "Me gusta pasear en bici por San Francisco"):
        in_memory_store.put(("coleccion", user_id), str(uuid.uuid4()), {"content": contenido})
    print("\nColección (una clave UUID por memoria):")
    mostrar_memorias(in_memory_store, ("coleccion", user_id))

    # Operaciones que el curso no usa (ver la guía, 📘): ``list_namespaces`` y ``delete``
    print("\nEspacios de nombres:", in_memory_store.list_namespaces())
    in_memory_store.delete(namespace_for_memory, key)
    print("Tras delete, get ->", in_memory_store.get(namespace_for_memory, key))


# =============================================================================
# LECCIÓN 2 · CHATBOT CON MEMORIA ENTRE HILOS (cadena de texto)
# =============================================================================
MODEL_SYSTEM_MESSAGE = f"""Eres un asistente útil con memoria que proporciona información sobre el usuario.
Si tienes memoria de este usuario, úsala para personalizar tus respuestas.
{IDIOMA}
Esta es la memoria (puede estar vacía): {{memory}}"""

# Crea la memoria nueva a partir del historial del chat y de la memoria existente
CREATE_MEMORY_INSTRUCTION = """Estás recopilando información sobre el usuario para personalizar tus respuestas.

INFORMACIÓN ACTUAL DEL USUARIO:
{memory}

INSTRUCCIONES:
1. Revisa con atención el historial del chat que aparece más abajo.
2. Identifica información nueva sobre el usuario, como:
   - Datos personales (nombre, lugar)
   - Preferencias (gustos, aversiones)
   - Intereses y aficiones
   - Experiencias pasadas
   - Objetivos o planes de futuro
3. Fusiona la información nueva con la memoria existente.
4. Da formato a la memoria como una lista con viñetas clara.
5. Si la información nueva contradice la memoria existente, conserva la versión más reciente.

Recuerda: incluye solo información factual que el usuario haya dicho directamente. No hagas suposiciones ni inferencias.

A partir del historial del chat de abajo, actualiza la información del usuario:"""


def construir_chatbot_store(llm, checkpointer=None, store=None):
    """Construye el chatbot de la Lección 2: responde con memoria y la reescribe en cada turno.

    Flujo: ``START → call_model → write_memory → END``. La memoria es **una sola cadena** guardada en
    ``("memory", user_id)`` con la clave ``user_memory``.

    Args:
        llm: modelo de chat.
        checkpointer: memoria a corto plazo (dentro del hilo); ``None`` si lo aporta Studio.
        store: memoria a largo plazo (entre hilos); ``None`` si lo aporta Studio.

    Returns:
        El grafo compilado.
    """

    def call_model(state: MessagesState, config: RunnableConfig, store: BaseStore):
        """Carga la memoria del Store y la usa para personalizar la respuesta."""
        user_id = obtener_id_usuario(config)

        # Recupera la memoria del Store
        namespace = ("memory", user_id)
        key = "user_memory"
        existing_memory = store.get(namespace, key)

        # Extrae el contenido de la memoria si existe
        if existing_memory:
            # El valor es un diccionario con la clave «memory»
            existing_memory_content = existing_memory.value.get("memory")
        else:
            existing_memory_content = "No hay memoria previa."

        # Da formato a la memoria dentro del mensaje de sistema
        system_msg = MODEL_SYSTEM_MESSAGE.format(memory=existing_memory_content)

        # Responde con la memoria y con el historial del chat
        response = llm.invoke([SystemMessage(content=system_msg)] + state["messages"])
        return {"messages": response}

    def write_memory(state: MessagesState, config: RunnableConfig, store: BaseStore):
        """Reflexiona sobre el historial del chat y guarda la memoria en el Store."""
        user_id = obtener_id_usuario(config)

        # Recupera la memoria existente del Store
        namespace = ("memory", user_id)
        existing_memory = store.get(namespace, "user_memory")

        # Extrae la memoria
        if existing_memory:
            existing_memory_content = existing_memory.value.get("memory")
        else:
            existing_memory_content = "No hay memoria previa."

        # Pide al modelo que actualice la memoria
        system_msg = CREATE_MEMORY_INSTRUCTION.format(memory=existing_memory_content)
        new_memory = llm.invoke([SystemMessage(content=system_msg)] + state["messages"])

        # Sobrescribe la memoria existente en el Store (el valor es un diccionario)
        key = "user_memory"
        store.put(namespace, key, {"memory": new_memory.content})

    builder = StateGraph(MessagesState)
    builder.add_node("call_model", call_model)
    builder.add_node("write_memory", write_memory)
    builder.add_edge(START, "call_model")
    builder.add_edge("call_model", "write_memory")
    builder.add_edge("write_memory", END)
    return builder.compile(checkpointer=checkpointer, store=store)


def demo_chatbot() -> None:
    """Lección 2: la memoria escrita en un hilo se usa en otro hilo del mismo usuario."""
    print("\n===== Lección 2 · Chatbot con memoria (cadena de texto) =====")
    across_thread_memory = InMemoryStore()  # memoria a largo plazo (entre hilos)
    within_thread_memory = MemorySaver()    # memoria a corto plazo (dentro del hilo)
    graph = construir_chatbot_store(obtener_modelo(), within_thread_memory, across_thread_memory)
    print(graph.get_graph(xray=1).draw_mermaid())

    # Hilo 1 (memoria a corto plazo) y user_id (memoria a largo plazo)
    config = {"configurable": {"thread_id": "1", "user_id": "1"}}
    ejecutar(graph, "Hola, me llamo Lance", config)
    ejecutar(graph, "Me gusta pasear en bici por San Francisco", config)

    # Lo que hay en el hilo (corto plazo) y lo que hay en el Store (largo plazo)
    thread = {"configurable": {"thread_id": "1"}}
    print("\nMensajes del hilo 1:", len(graph.get_state(thread).values["messages"]))
    existing_memory = across_thread_memory.get(("memory", "1"), "user_memory")
    print("Memoria del usuario:", existing_memory.dict())

    # Hilo NUEVO, mismo usuario: no hay historial, pero sí memoria
    config = {"configurable": {"thread_id": "2", "user_id": "1"}}
    ejecutar(graph, "¡Hola! ¿Dónde me recomiendas ir en bici?", config)
    ejecutar(graph, "Genial, ¿hay panaderías cerca? Me gusta tomar un cruasán después de la bici.", config)


# =============================================================================
# LECCIÓN 3 · PERFIL CON ESQUEMA (salida estructurada y Trustcall)
# =============================================================================
class UserProfileDict(TypedDict):
    """Perfil de usuario con campos tipados (versión TypedDict, para ``with_structured_output``)."""

    user_name: str  # nombre preferido del usuario
    interests: List[str]  # lista de intereses del usuario


class UserProfile(BaseModel):
    """Perfil de un usuario (versión Pydantic; el nombre de la clase es el nombre de la herramienta de Trustcall)."""

    user_name: str = Field(description="El nombre preferido del usuario")
    user_location: str = Field(description="El lugar donde está el usuario")
    interests: list = Field(description="Lista de intereses del usuario")


# Esquema anidado y complejo del curso (con ``with_structured_output`` puede fallar la validación)
class OutputFormat(BaseModel):
    """Una preferencia y la frase en la que se reveló."""

    preference: str
    sentence_preference_revealed: str


class TelegramPreferences(BaseModel):
    """Preferencias sobre telegramas."""

    preferred_encoding: Optional[List[OutputFormat]] = None
    favorite_telegram_operators: Optional[List[OutputFormat]] = None
    preferred_telegram_paper: Optional[List[OutputFormat]] = None


class MorseCode(BaseModel):
    """Preferencias sobre el código Morse."""

    preferred_key_type: Optional[List[OutputFormat]] = None
    favorite_morse_abbreviations: Optional[List[OutputFormat]] = None


class Semaphore(BaseModel):
    """Preferencias sobre el semáforo de banderas."""

    preferred_flag_color: Optional[List[OutputFormat]] = None
    semaphore_skill_level: Optional[List[OutputFormat]] = None


class TrustFallPreferences(BaseModel):
    """Preferencias sobre el ejercicio de confianza (dejarse caer)."""

    preferred_fall_height: Optional[List[OutputFormat]] = None
    trust_level: Optional[List[OutputFormat]] = None
    preferred_catching_technique: Optional[List[OutputFormat]] = None


class CommunicationPreferences(BaseModel):
    """Preferencias de comunicación."""

    telegram: TelegramPreferences
    morse_code: MorseCode
    semaphore: Semaphore


class UserPreferences(BaseModel):
    """Preferencias del usuario."""

    communication_preferences: CommunicationPreferences
    trust_fall_preferences: TrustFallPreferences


class TelegramAndTrustFallPreferences(BaseModel):
    """Esquema raíz: las preferencias pertinentes del usuario."""

    pertinent_user_preferences: UserPreferences


# Conversación de ejemplo para el esquema complejo (traducida al español)
CONVERSACION_TELEGRAMA = """Operador: ¿En qué puedo ayudarle con su telegrama, señor?
Cliente: Necesito enviar un mensaje sobre nuestro ejercicio de confianza.
Operador: Por supuesto. ¿Código Morse o codificación estándar?
Cliente: Morse, por favor. Me encanta usar una llave recta.
Operador: Excelente. ¿Cuál es su mensaje?
Cliente: Dile que estoy listo para una caída más alta y que prefiero la formación en diamante para sujetarme.
Operador: Hecho. ¿Uso nuestro papel «Temerario» para este mensaje tan atrevido?
Cliente: ¡Perfecto! Envíalo con tu paloma mensajera más rápida.
Operador: Llegará en menos de una hora, señor."""

MODEL_SYSTEM_MESSAGE_PERFIL = MODEL_SYSTEM_MESSAGE  # el mismo prompt del chatbot, con otra memoria

# Crea o actualiza el perfil a partir del historial del chat (versión con with_structured_output)
CREATE_MEMORY_INSTRUCTION_PERFIL = """Crea o actualiza una memoria de perfil del usuario a partir de su historial de chat.
Se guardará como memoria a largo plazo. Si ya existe una memoria, simplemente actualízala.
Esta es la memoria existente (puede estar vacía): {memory}"""

# Instrucción para Trustcall (versión con perfil)
TRUSTCALL_INSTRUCTION_PERFIL = (
    "Crea o actualiza la memoria (documento JSON) para incorporar la información de la siguiente conversación:"
)


def formatear_perfil(perfil: Optional[dict]) -> Optional[str]:
    """Da formato de texto al perfil para insertarlo en el mensaje de sistema.

    El curso repite este bloque dentro de ``call_model`` y de ``write_memory``; aquí se factoriza.
    El perfil de la versión TypedDict no tiene ``user_location``; en ese caso no se muestra.

    Args:
        perfil: diccionario guardado en el Store (``user_name``, ``interests`` y, a veces, ``user_location``).

    Returns:
        El texto con el nombre, la ubicación (si hay) y los intereses; o ``None`` si no hay perfil.
    """
    if not perfil:
        return None
    lineas = [f"Nombre: {perfil.get('user_name', 'Desconocido')}"]
    if "user_location" in perfil:
        lineas.append(f"Ubicación: {perfil.get('user_location', 'Desconocida')}")
    lineas.append(f"Intereses: {', '.join(perfil.get('interests', []))}")
    return "\n".join(lineas)


def construir_chatbot_perfil(llm, checkpointer=None, store=None, con_trustcall: bool = True):
    """Construye el chatbot de la Lección 3: la memoria es un **perfil** estructurado.

    Con ``con_trustcall=False`` el perfil se regenera entero en cada turno con
    ``with_structured_output(UserProfileDict)``. Con ``con_trustcall=True`` (el del curso al final de la
    lección) Trustcall solo aplica un parche JSON y reintenta si falla la validación.

    Args:
        llm: modelo de chat.
        checkpointer: memoria a corto plazo; ``None`` si lo aporta Studio.
        store: memoria a largo plazo; ``None`` si lo aporta Studio.
        con_trustcall: ``True`` para usar Trustcall; ``False`` para ``with_structured_output``.

    Returns:
        El grafo compilado.
    """
    model_with_structure = llm.with_structured_output(UserProfileDict)
    trustcall_extractor = create_extractor(
        llm,
        tools=[UserProfile],
        tool_choice="UserProfile",  # obliga a usar la herramienta UserProfile
    )

    def call_model(state: MessagesState, config: RunnableConfig, store: BaseStore):
        """Carga el perfil del Store y lo usa para personalizar la respuesta."""
        user_id = obtener_id_usuario(config)
        existing_memory = store.get(("memory", user_id), "user_memory")
        formatted_memory = formatear_perfil(existing_memory.value if existing_memory else None)
        system_msg = MODEL_SYSTEM_MESSAGE_PERFIL.format(memory=formatted_memory)
        response = llm.invoke([SystemMessage(content=system_msg)] + state["messages"])
        return {"messages": response}

    def write_memory(state: MessagesState, config: RunnableConfig, store: BaseStore):
        """Reflexiona sobre el historial del chat y guarda el perfil en el Store."""
        user_id = obtener_id_usuario(config)
        namespace = ("memory", user_id)
        existing_memory = store.get(namespace, "user_memory")

        if con_trustcall:
            # El perfil existente se pasa como {nombre de la herramienta: documento JSON}
            existing_profile = {"UserProfile": existing_memory.value} if existing_memory else None
            result = trustcall_extractor.invoke(
                {
                    "messages": [SystemMessage(content=TRUSTCALL_INSTRUCTION_PERFIL)] + state["messages"],
                    "existing": existing_profile,
                }
            )
            # El perfil actualizado, como diccionario (``model_dump`` de Pydantic v2)
            updated_profile = result["responses"][0].model_dump()
        else:
            formatted_memory = formatear_perfil(existing_memory.value if existing_memory else None)
            system_msg = CREATE_MEMORY_INSTRUCTION_PERFIL.format(memory=formatted_memory)
            updated_profile = model_with_structure.invoke([SystemMessage(content=system_msg)] + state["messages"])

        # Sobrescribe el perfil existente (misma clave)
        store.put(namespace, "user_memory", updated_profile)

    builder = StateGraph(MessagesState)
    builder.add_node("call_model", call_model)
    builder.add_node("write_memory", write_memory)
    builder.add_edge(START, "call_model")
    builder.add_edge("call_model", "write_memory")
    builder.add_edge("write_memory", END)
    return builder.compile(checkpointer=checkpointer, store=store)


def demo_perfil() -> None:
    """Lección 3: perfil estructurado con ``with_structured_output`` y con Trustcall."""
    print("\n===== Lección 3 · Chatbot con perfil estructurado =====")
    llm = obtener_modelo()

    # Con salida estructurada: se regenera el perfil entero cada vez
    print("--- Versión with_structured_output (UserProfileDict) ---")
    store_a = InMemoryStore()
    grafo_a = construir_chatbot_perfil(llm, MemorySaver(), store_a, con_trustcall=False)
    config = {"configurable": {"thread_id": "1", "user_id": "1"}}
    ejecutar(grafo_a, "Hola, me llamo Lance y me gusta pasear en bici por San Francisco y comer en panaderías.", config)
    print("Perfil guardado:", store_a.get(("memory", "1"), "user_memory").value)

    # Con Trustcall: solo se parchea lo que cambia
    print("\n--- Versión Trustcall (UserProfile) ---")
    store_b = InMemoryStore()
    grafo_b = construir_chatbot_perfil(llm, MemorySaver(), store_b, con_trustcall=True)
    ejecutar(grafo_b, "Hola, me llamo Lance", config)
    ejecutar(grafo_b, "Me gusta pasear en bici por San Francisco", config)
    print("Perfil guardado:", store_b.get(("memory", "1"), "user_memory").value)
    ejecutar(grafo_b, "También me gusta ir a panaderías", config)
    print("Perfil actualizado:", store_b.get(("memory", "1"), "user_memory").value)

    # Hilo nuevo, mismo usuario: el perfil viaja entre hilos
    config = {"configurable": {"thread_id": "2", "user_id": "1"}}
    ejecutar(grafo_b, "¿Qué panaderías me recomiendas?", config)


def demo_complejo() -> None:
    """Lección 3: un esquema anidado complejo con ``with_structured_output`` frente a Trustcall.

    El curso muestra que ``with_structured_output`` puede lanzar ``ValidationError`` con esquemas
    complicados y que Trustcall lo corrige validando y parcheando. El resultado depende del modelo.
    """
    print("\n===== Lección 3 · Esquema complejo: with_structured_output frente a Trustcall =====")
    llm = obtener_modelo()
    peticion = (
        "Extrae las preferencias de la siguiente conversación:\n"
        f"<convo>\n{CONVERSACION_TELEGRAMA}\n</convo>"
    )

    print("--- with_structured_output ---")
    try:
        resultado = llm.with_structured_output(TelegramAndTrustFallPreferences).invoke(peticion)
        print("Esta vez NO falló la validación:", resultado)
    except ValidationError as error:
        print("ValidationError (esperado a veces con esquemas complejos):")
        print(error)

    print("\n--- Trustcall ---")
    bound = create_extractor(
        llm,
        tools=[TelegramAndTrustFallPreferences],
        tool_choice="TelegramAndTrustFallPreferences",
    )
    result = bound.invoke(peticion)
    print(result["responses"][0])


# =============================================================================
# LECCIONES 3-5 · TRUSTCALL: EXTRAER, ACTUALIZAR, INSERTAR Y ESPIAR
# =============================================================================
class Memory(BaseModel):
    """Una memoria sobre el usuario (esquema de la colección)."""

    content: str = Field(
        description="El contenido principal de la memoria. Por ejemplo: el usuario se interesó por aprender francés."
    )


class MemoryCollection(BaseModel):
    """Una colección de memorias (para ``with_structured_output``)."""

    memories: list[Memory] = Field(description="Una lista de memorias sobre el usuario.")


class Spy:
    """Escucha las ejecuciones de Trustcall y guarda las llamadas a herramientas que hizo el modelo.

    Se usa con ``extractor.with_listeners(on_end=spy)``. Así se ven los parches JSON (``PatchDoc``) que
    Trustcall aplicó, algo que ``result["responses"]`` no muestra.

    Attributes:
        called_tools: lista (una entrada por llamada al modelo) con las llamadas a herramientas hechas.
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
        schema_name: nombre de la herramienta del esquema (por ejemplo ``"Memory"``, ``"ToDo"``).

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

    # Da formato al resultado como una sola cadena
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


def demo_trustcall() -> None:
    """Lecciones 3-5: el extractor de Trustcall (perfil y colección), ``json_doc_id`` y el ``Spy``."""
    print("\n===== Lecciones 3-5 · Trustcall =====")
    llm = obtener_modelo()

    # --- Perfil: extraer y luego actualizar con ``existing`` --------------------------------
    conversation = [
        HumanMessage(content="Hola, soy Lance."),
        AIMessage(content="Encantado de conocerte, Lance."),
        HumanMessage(content="Me encanta pasear en bici por San Francisco."),
    ]
    extractor_perfil = create_extractor(llm, tools=[UserProfile], tool_choice="UserProfile")
    result = extractor_perfil.invoke(
        {"messages": [SystemMessage(content="Extrae el perfil del usuario de la siguiente conversación")] + conversation}
    )
    for m in result["messages"]:
        m.pretty_print()
    schema = result["responses"]
    print("responses:", schema)
    print("model_dump:", schema[0].model_dump())
    print("response_metadata:", result["response_metadata"])

    updated_conversation = conversation + [
        AIMessage(content="¡San Francisco es una gran ciudad! ¿Adónde vas después de la bici?"),
        HumanMessage(content="Me encanta ir a una panadería después de la bici."),
    ]
    result = extractor_perfil.invoke(
        {
            "messages": [
                SystemMessage(content="Actualiza la memoria (documento JSON) para incorporar la información nueva de la siguiente conversación")
            ]
            + updated_conversation
        },
        {"existing": {"UserProfile": schema[0].model_dump()}},
    )
    print("\nPerfil actualizado:", result["responses"][0].model_dump())
    print("response_metadata:", result["response_metadata"])

    # --- Colección: actualizar e insertar con ``enable_inserts`` ------------------------------
    spy = Spy()
    extractor = create_extractor(llm, tools=[Memory], tool_choice="Memory", enable_inserts=True)
    extractor_espiado = extractor.with_listeners(on_end=spy)

    instruccion = "Extrae las memorias de la siguiente conversación:"
    conversation = [
        HumanMessage(content="Hola, soy Lance."),
        AIMessage(content="Encantado de conocerte, Lance."),
        HumanMessage(content="Esta mañana di un buen paseo en bici por San Francisco."),
    ]
    result = extractor.invoke({"messages": [SystemMessage(content=instruccion)] + conversation})
    print("\nMemorias extraídas:")
    for m in result["responses"]:
        print(" ", m)

    updated_conversation = [
        AIMessage(content="Qué bien, ¿qué hiciste después?"),
        HumanMessage(content="Fui a Tartine y me comí un cruasán."),
        AIMessage(content="¿En qué más estás pensando?"),
        HumanMessage(content="¡Estaba pensando en Japón y en volver este invierno!"),
    ]
    system_msg = "Actualiza las memorias existentes y crea otras nuevas a partir de la siguiente conversación:"
    # Memorias existentes: (id, nombre de la herramienta, valor)
    tool_name = "Memory"
    existing_memories = (
        [(str(i), tool_name, memory.model_dump()) for i, memory in enumerate(result["responses"])]
        if result["responses"]
        else None
    )
    print("existing:", existing_memories)
    result = extractor_espiado.invoke(
        {"messages": [SystemMessage(content=system_msg)] + updated_conversation, "existing": existing_memories}
    )
    print("\nresponses tras actualizar:")
    for m in result["responses"]:
        print(" ", m)
    print("response_metadata (json_doc_id = memoria que se editó):")
    for m in result["response_metadata"]:
        print(" ", m)

    # Lo que hizo Trustcall por debajo: parches y documentos nuevos
    print("\nLlamadas a herramientas que vio el espía:")
    print(extract_tool_info(spy.called_tools, "Memory"))


# =============================================================================
# LECCIÓN 4 · COLECCIÓN DE MEMORIAS
# =============================================================================
MODEL_SYSTEM_MESSAGE_COLECCION = f"""Eres un chatbot útil. Estás diseñado para ser un compañero del usuario.

Tienes una memoria a largo plazo que registra la información que vas aprendiendo sobre el usuario con el tiempo.
{IDIOMA}

Memoria actual (puede incluir memorias actualizadas durante esta conversación):

{{memory}}"""

TRUSTCALL_INSTRUCTION_COLECCION = """Reflexiona sobre la siguiente interacción.

Usa las herramientas proporcionadas para conservar las memorias necesarias sobre el usuario.

Usa llamadas a herramientas en paralelo para gestionar a la vez las actualizaciones y las inserciones:"""


def construir_chatbot_coleccion(llm, checkpointer=None, store=None):
    """Construye el chatbot de la Lección 4: la memoria es una **colección** de ``Memory``.

    Cada memoria es un elemento del Store con clave UUID. Trustcall (``enable_inserts=True``) decide
    cuáles actualizar y cuáles crear; ``json_doc_id`` en los metadatos indica la clave que se sobrescribe.

    Args:
        llm: modelo de chat.
        checkpointer: memoria a corto plazo; ``None`` si lo aporta Studio.
        store: memoria a largo plazo; ``None`` si lo aporta Studio.

    Returns:
        El grafo compilado.
    """
    trustcall_extractor = create_extractor(
        llm,
        tools=[Memory],
        tool_choice="Memory",
        enable_inserts=True,  # permite al extractor insertar memorias nuevas
    )

    def call_model(state: MessagesState, config: RunnableConfig, store: BaseStore):
        """Carga las memorias del Store y las usa para personalizar la respuesta."""
        user_id = obtener_id_usuario(config)

        # Recupera TODAS las memorias del usuario (search devuelve una lista)
        namespace = ("memories", user_id)
        memories = store.search(namespace)

        # Da formato a las memorias para el mensaje de sistema
        info = "\n".join(f"- {mem.value['content']}" for mem in memories)
        system_msg = MODEL_SYSTEM_MESSAGE_COLECCION.format(memory=info)

        response = llm.invoke([SystemMessage(content=system_msg)] + state["messages"])
        return {"messages": response}

    def write_memory(state: MessagesState, config: RunnableConfig, store: BaseStore):
        """Reflexiona sobre el historial del chat y actualiza la colección de memorias."""
        user_id = obtener_id_usuario(config)
        namespace = ("memories", user_id)

        # Recupera las memorias existentes para dar contexto a Trustcall
        existing_items = store.search(namespace)

        # Formato que espera Trustcall: (clave, nombre de la herramienta, valor)
        tool_name = "Memory"
        existing_memories = (
            [(existing_item.key, tool_name, existing_item.value) for existing_item in existing_items]
            if existing_items
            else None
        )

        # Junta la instrucción y el historial del chat
        updated_messages = list(
            merge_message_runs(messages=[SystemMessage(content=TRUSTCALL_INSTRUCTION_COLECCION)] + state["messages"])
        )

        result = trustcall_extractor.invoke({"messages": updated_messages, "existing": existing_memories})

        # Guarda en el Store lo que devuelve Trustcall: si hay ``json_doc_id`` se sobrescribe esa memoria;
        # si no, es una memoria nueva y su clave es un UUID
        for r, rmeta in zip(result["responses"], result["response_metadata"]):
            store.put(
                namespace,
                rmeta.get("json_doc_id", str(uuid.uuid4())),
                r.model_dump(mode="json"),
            )

    builder = StateGraph(MessagesState)
    builder.add_node("call_model", call_model)
    builder.add_node("write_memory", write_memory)
    builder.add_edge(START, "call_model")
    builder.add_edge("call_model", "write_memory")
    builder.add_edge("write_memory", END)
    return builder.compile(checkpointer=checkpointer, store=store)


def demo_coleccion() -> None:
    """Lección 4: la colección crece y se actualiza con Trustcall; se usa en otro hilo."""
    print("\n===== Lección 4 · Chatbot con colección de memorias =====")

    # Primero, a mano: salida estructurada de una colección y una clave UUID por memoria
    model_with_structure = obtener_modelo().with_structured_output(MemoryCollection)
    memory_collection = model_with_structure.invoke([HumanMessage("Me llamo Lance. Me gusta la bici.")])
    store_manual = InMemoryStore()
    for memoria in memory_collection.memories:
        store_manual.put(("1", "memories"), str(uuid.uuid4()), memoria.model_dump())
    mostrar_memorias(store_manual, ("1", "memories"), "Colección guardada a mano:")

    # Ahora, con el chatbot: Trustcall decide qué actualizar y qué insertar
    across_thread_memory = InMemoryStore()
    graph = construir_chatbot_coleccion(obtener_modelo(), MemorySaver(), across_thread_memory)
    print(graph.get_graph(xray=1).draw_mermaid())

    config = {"configurable": {"thread_id": "1", "user_id": "1"}}
    ejecutar(graph, "Hola, me llamo Lance", config)
    ejecutar(graph, "Me gusta pasear en bici por San Francisco", config)
    mostrar_memorias(across_thread_memory, ("memories", "1"), "\nMemorias tras dos mensajes:")

    ejecutar(graph, "También me gusta ir a panaderías", config)
    mostrar_memorias(across_thread_memory, ("memories", "1"), "\nMemorias tras el tercero:")

    config = {"configurable": {"thread_id": "2", "user_id": "1"}}
    ejecutar(graph, "¿Qué panaderías me recomiendas?", config)


# =============================================================================
# LECCIÓN 5 · AGENTE task_mAIstro (perfil + tareas + instrucciones)
# =============================================================================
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


# Instrucción del chatbot para elegir qué actualizar y qué herramientas llamar
MODEL_SYSTEM_MESSAGE_AGENTE = f"""Eres un chatbot útil.

Estás diseñado para ser un compañero del usuario y ayudarle a llevar su lista de tareas (ToDo).
{IDIOMA}

Tienes una memoria a largo plazo que registra tres cosas:
1. El perfil del usuario (información general sobre él)
2. La lista de tareas (ToDo) del usuario
3. Instrucciones generales para actualizar la lista de tareas

Este es el perfil actual del usuario (puede estar vacío si aún no se ha recogido información):
<user_profile>
{{user_profile}}
</user_profile>

Esta es la lista de tareas actual (puede estar vacía si aún no se ha añadido ninguna):
<todo>
{{todo}}
</todo>

Estas son las preferencias actuales indicadas por el usuario para actualizar la lista de tareas (pueden estar vacías si aún no se ha indicado ninguna):
<instructions>
{{instructions}}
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

# Instrucción para Trustcall (con la hora del sistema, para interpretar «mañana», «fin de mes»…)
TRUSTCALL_INSTRUCTION_AGENTE = """Reflexiona sobre la siguiente interacción.

Usa las herramientas proporcionadas para conservar las memorias necesarias sobre el usuario.

Usa llamadas a herramientas en paralelo para gestionar a la vez las actualizaciones y las inserciones.

Hora del sistema: {time}"""

# Instrucciones para actualizar la memoria procedimental
CREATE_INSTRUCTIONS = """Reflexiona sobre la siguiente interacción.

A partir de esta interacción, actualiza tus instrucciones sobre cómo actualizar los elementos de la lista de tareas.

Usa cualquier comentario del usuario para actualizar cómo le gusta que se añadan los elementos, etc.

Tus instrucciones actuales son:

<current_instructions>
{current_instructions}
</current_instructions>"""


def construir_agente(llm, checkpointer=None, store=None):
    """Construye task_mAIstro, el agente con memoria a largo plazo de la Lección 5.

    El nodo ``task_mAIstro`` decide (con la herramienta ``UpdateMemory``) si hay que actualizar el perfil,
    la lista de tareas o las instrucciones; ``route_message`` enruta al nodo correspondiente, que escribe
    en el Store y **responde con un ToolMessage** a la llamada a herramienta del agente.

    Memorias (espacio de nombres → contenido):
        * ``("profile", user_id)`` — un perfil (un solo documento, parcheado por Trustcall).
        * ``("todo", user_id)`` — colección de tareas (``enable_inserts``).
        * ``("instructions", user_id)`` — memoria procedimental (clave ``user_instructions``).

    Args:
        llm: modelo de chat con soporte de llamada a herramientas.
        checkpointer: memoria a corto plazo; ``None`` si lo aporta Studio.
        store: memoria a largo plazo; ``None`` si lo aporta Studio.

    Returns:
        El grafo compilado.
    """
    # Extractor de Trustcall para actualizar el perfil del usuario (un solo documento)
    profile_extractor = create_extractor(llm, tools=[Profile], tool_choice="Profile")

    def task_mAIstro(state: MessagesState, config: RunnableConfig, store: BaseStore):
        """Carga las memorias del Store y las usa para personalizar la respuesta (o decide actualizarlas)."""
        user_id = obtener_id_usuario(config)

        # Perfil
        memories = store.search(("profile", user_id))
        user_profile = memories[0].value if memories else None

        # Tareas
        memories = store.search(("todo", user_id))
        todo = "\n".join(f"{mem.value}" for mem in memories)

        # Instrucciones personalizadas
        memories = store.search(("instructions", user_id))
        instructions = memories[0].value if memories else ""

        system_msg = MODEL_SYSTEM_MESSAGE_AGENTE.format(user_profile=user_profile, todo=todo, instructions=instructions)

        # Responde con la memoria y el historial; la herramienta UpdateMemory fuerza una decisión estructurada
        response = llm.bind_tools([UpdateMemory], parallel_tool_calls=False).invoke(
            [SystemMessage(content=system_msg)] + state["messages"]
        )
        return {"messages": [response]}

    def update_profile(state: MessagesState, config: RunnableConfig, store: BaseStore):
        """Reflexiona sobre el historial del chat y actualiza el perfil."""
        user_id = obtener_id_usuario(config)
        namespace = ("profile", user_id)

        existing_items = store.search(namespace)
        tool_name = "Profile"
        existing_memories = (
            [(existing_item.key, tool_name, existing_item.value) for existing_item in existing_items]
            if existing_items
            else None
        )

        # [:-1] quita el último mensaje (la llamada a herramienta del agente, que aún no tiene su ToolMessage)
        trustcall_instruction_formatted = TRUSTCALL_INSTRUCTION_AGENTE.format(time=datetime.now().isoformat())
        updated_messages = list(
            merge_message_runs(messages=[SystemMessage(content=trustcall_instruction_formatted)] + state["messages"][:-1])
        )

        result = profile_extractor.invoke({"messages": updated_messages, "existing": existing_memories})

        for r, rmeta in zip(result["responses"], result["response_metadata"]):
            store.put(namespace, rmeta.get("json_doc_id", str(uuid.uuid4())), r.model_dump(mode="json"))

        # Responde a la llamada a herramienta del agente: cada tool_call necesita su ToolMessage
        tool_calls = state["messages"][-1].tool_calls
        return {"messages": [{"role": "tool", "content": "perfil actualizado", "tool_call_id": tool_calls[0]["id"]}]}

    def update_todos(state: MessagesState, config: RunnableConfig, store: BaseStore):
        """Reflexiona sobre el historial del chat y actualiza la lista de tareas."""
        user_id = obtener_id_usuario(config)
        namespace = ("todo", user_id)

        existing_items = store.search(namespace)
        tool_name = "ToDo"
        existing_memories = (
            [(existing_item.key, tool_name, existing_item.value) for existing_item in existing_items]
            if existing_items
            else None
        )

        trustcall_instruction_formatted = TRUSTCALL_INSTRUCTION_AGENTE.format(time=datetime.now().isoformat())
        updated_messages = list(
            merge_message_runs(messages=[SystemMessage(content=trustcall_instruction_formatted)] + state["messages"][:-1])
        )

        # El espía permite ver qué parches y qué documentos nuevos ha producido Trustcall
        spy = Spy()
        todo_extractor = create_extractor(
            llm, tools=[ToDo], tool_choice=tool_name, enable_inserts=True
        ).with_listeners(on_end=spy)

        result = todo_extractor.invoke({"messages": updated_messages, "existing": existing_memories})

        for r, rmeta in zip(result["responses"], result["response_metadata"]):
            store.put(namespace, rmeta.get("json_doc_id", str(uuid.uuid4())), r.model_dump(mode="json"))

        # Responde a la llamada a herramienta del agente, con el detalle de lo que hizo Trustcall
        tool_calls = state["messages"][-1].tool_calls
        todo_update_msg = extract_tool_info(spy.called_tools, tool_name)
        return {"messages": [{"role": "tool", "content": todo_update_msg, "tool_call_id": tool_calls[0]["id"]}]}

    def update_instructions(state: MessagesState, config: RunnableConfig, store: BaseStore):
        """Reflexiona sobre el historial del chat y actualiza las instrucciones (memoria procedimental)."""
        user_id = obtener_id_usuario(config)
        namespace = ("instructions", user_id)

        existing_memory = store.get(namespace, "user_instructions")

        system_msg = CREATE_INSTRUCTIONS.format(
            current_instructions=existing_memory.value if existing_memory else None
        )
        new_memory = llm.invoke(
            [SystemMessage(content=system_msg)]
            + state["messages"][:-1]
            + [HumanMessage(content="Por favor, actualiza las instrucciones según la conversación")]
        )

        # Sobrescribe las instrucciones (misma clave)
        store.put(namespace, "user_instructions", {"memory": new_memory.content})
        tool_calls = state["messages"][-1].tool_calls
        return {
            "messages": [{"role": "tool", "content": "instrucciones actualizadas", "tool_call_id": tool_calls[0]["id"]}]
        }

    def route_message(
        state: MessagesState, config: RunnableConfig, store: BaseStore
    ) -> Literal["__end__", "update_todos", "update_instructions", "update_profile"]:
        """Arista condicional: decide si hay que actualizar la memoria y cuál."""
        message = state["messages"][-1]
        if len(message.tool_calls) == 0:
            return END
        tool_call = message.tool_calls[0]
        if tool_call["args"]["update_type"] == "user":
            return "update_profile"
        elif tool_call["args"]["update_type"] == "todo":
            return "update_todos"
        elif tool_call["args"]["update_type"] == "instructions":
            return "update_instructions"
        else:
            raise ValueError

    builder = StateGraph(MessagesState)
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


def demo_agente() -> None:
    """Lección 5: task_mAIstro con las entradas del curso (perfil, tareas, instrucciones, otro hilo)."""
    print("\n===== Lección 5 · Agente con memoria a largo plazo (task_mAIstro) =====")
    across_thread_memory = InMemoryStore()
    graph = construir_agente(obtener_modelo(), MemorySaver(), across_thread_memory)
    print(graph.get_graph(xray=1).draw_mermaid())

    user_id = "Lance"
    config = {"configurable": {"thread_id": "1", "user_id": user_id}}

    # 1) Perfil
    ejecutar(graph, "Me llamo Lance. Vivo en SF con mi mujer. Tengo una hija de 1 año.", config)
    # 2) Tarea
    ejecutar(graph, "Mi mujer me ha pedido que reserve clases de natación para la bebé.", config)
    # 3) Instrucciones (memoria procedimental)
    ejecutar(graph, "Al crear o actualizar tareas, incluye negocios o proveedores locales concretos.", config)
    mostrar_memorias(across_thread_memory, ("instructions", user_id), "\nInstrucciones guardadas:")
    # 4) Otra tarea, que ya usa las instrucciones
    ejecutar(graph, "Tengo que arreglar la cerradura eléctrica Yale atascada de la puerta.", config)
    mostrar_memorias(across_thread_memory, ("todo", user_id), "\nTareas guardadas:")
    # 5) Actualizar una tarea existente
    ejecutar(graph, "Lo de las clases de natación tengo que tenerlo hecho a finales de noviembre.", config)
    ejecutar(graph, "Tengo que devolver la llamada al concesionario City Toyota para programar la revisión del coche.", config)
    mostrar_memorias(across_thread_memory, ("todo", user_id), "\nTareas guardadas:")

    # 6) Hilo NUEVO, mismo usuario: responde con la memoria, sin llamar a herramientas
    config = {"configurable": {"thread_id": "2", "user_id": user_id}}
    ejecutar(graph, "Tengo 30 minutos, ¿qué tareas puedo hacer?", config)
    ejecutar(graph, "Sí, dame algunas opciones a las que llamar para las clases de natación.", config)


def demo_chat() -> None:
    """Conversa con task_mAIstro desde la terminal (ampliación nuestra, no está en el curso).

    Escribe un mensaje y pulsa Intro; una línea vacía (o «salir») termina. Las memorias viven en un
    ``InMemoryStore``: desaparecen al cerrar el programa. Si no hay terminal interactiva, no hace nada.
    """
    print("\n===== Chat con task_mAIstro =====")
    if sys.stdin is None or not sys.stdin.isatty():
        print("Se omite: hace falta una terminal interactiva (ejecútalo desde una consola).")
        return
    store = InMemoryStore()
    graph = construir_agente(obtener_modelo(), MemorySaver(), store)
    config = {"configurable": {"thread_id": "chat", "user_id": ID_USUARIO_POR_DEFECTO}}
    print("Escribe tus mensajes (línea vacía o «salir» para terminar).")
    while True:
        texto = input("\nTú: ").strip()
        if not texto or texto.lower() == "salir":
            break
        ejecutar(graph, texto, config)
    mostrar_memorias(store, ("todo", ID_USUARIO_POR_DEFECTO), "\nTareas guardadas:")


# =============================================================================
# GRAFOS PARA LANGGRAPH STUDIO (``langgraph dev``) — sin checkpointer ni store propios
# =============================================================================
# Studio y ``langgraph dev`` aportan su propio checkpointer y su propio Store (la pestaña «Memory» de
# Studio muestra su contenido). Solo se crean si hay clave del modelo, para poder importar este archivo
# sin ella.
if hay_clave():
    graph_memory_store = construir_chatbot_store(obtener_modelo())
    graph_memoryschema_profile = construir_chatbot_perfil(obtener_modelo())
    graph_memoryschema_collection = construir_chatbot_coleccion(obtener_modelo())
    graph_memory_agent = construir_agente(obtener_modelo())


async def demo_sdk(url: str = URL_LOCAL) -> None:
    """Ampliación nuestra (no está en el curso): usa el servidor de ``langgraph dev`` y lee su Store.

    Lanza ``memory_agent`` con un ``user_id`` y consulta con el SDK lo que se ha guardado, que es lo que
    Studio enseña en su pestaña de memoria.

    Args:
        url: dirección del servidor (por defecto, ``URL_LOCAL``).
    """
    print("\n===== SDK de LangGraph (Store del servidor) =====")
    try:
        from langgraph_sdk import get_client
    except ImportError:
        print("Se omite: falta el paquete langgraph-sdk (pip install langgraph-sdk).")
        return

    client = get_client(url=url)
    try:
        asistentes = await client.assistants.search()
    except Exception as error:  # servidor apagado, URL errónea…
        print(f"Se omite: no hay servidor en {url} ({type(error).__name__}). Lanza antes «langgraph dev».")
        return
    ids = [a["graph_id"] for a in asistentes]
    print("Grafos servidos:", ids)
    if "memory_agent" not in ids:
        print("Se omite: el servidor no sirve el grafo «memory_agent» (ver la guía).")
        return

    user_id = "sdk-user"
    hilo = await client.threads.create()
    entrada = {"messages": [{"role": "user", "content": "Me llamo Lance. Tengo que reservar clases de natación."}]}
    async for evento in client.runs.stream(
        hilo["thread_id"],
        assistant_id="memory_agent",
        input=entrada,
        config={"configurable": {"user_id": user_id}},
        stream_mode="values",
    ):
        if evento.event == "error":  # p. ej. clave inválida en el servidor
            print("Error del servidor:", evento.data)
            return

    for espacio in ("profile", "todo", "instructions"):
        respuesta = await client.store.search_items([espacio, user_id])
        print(f"\n{espacio}:")
        for item in respuesta["items"]:
            print(f"  [{item['key']}] {item['value']}")


# =============================================================================
# PROGRAMA PRINCIPAL
# =============================================================================
DEMOS_SIN_MODELO = {"store": demo_store}
DEMOS_CON_MODELO = {
    "chatbot": demo_chatbot,
    "perfil": demo_perfil,
    "trustcall": demo_trustcall,
    "complejo": demo_complejo,
    "coleccion": demo_coleccion,
    "agente": demo_agente,
}
DEMOS_INTERACTIVAS = {"chat": demo_chat}


def main(argumentos: list) -> None:
    """Ejecuta las demos pedidas por la línea de comandos.

    Sin argumentos, ejecuta solo las que no usan modelo. ``todas`` ejecuta todas menos ``chat`` y ``sdk``.

    Args:
        argumentos: nombres de demos (``store``, ``chatbot``, ``perfil``, ``trustcall``, ``complejo``,
            ``coleccion``, ``agente``, ``chat``, ``todas``) y, opcionalmente, ``sdk [URL]``.
    """
    pedidas = list(argumentos)
    if "sdk" in pedidas:
        indice = pedidas.index("sdk")
        resto = pedidas[indice + 1 :]
        url = resto[0] if resto and resto[0].startswith("http") else URL_LOCAL
        asyncio.run(demo_sdk(url))
        pedidas = pedidas[:indice]
    elif not pedidas:
        pedidas = list(DEMOS_SIN_MODELO)
    if "todas" in pedidas:
        pedidas = list(DEMOS_SIN_MODELO) + list(DEMOS_CON_MODELO)

    todas = {**DEMOS_SIN_MODELO, **DEMOS_CON_MODELO, **DEMOS_INTERACTIVAS}
    for nombre in pedidas:
        if nombre not in todas:
            print(f"Demo desconocida: «{nombre}». Opciones: {', '.join(todas)}, todas, sdk.")
            continue
        if nombre in DEMOS_CON_MODELO or nombre in DEMOS_INTERACTIVAS:
            if not hay_clave():
                print(f"\nSe omite «{nombre}»: falta la clave del modelo ({MODELO.split(':')[0].upper()}_API_KEY en el .env).")
                continue
        todas[nombre]()


if __name__ == "__main__":
    main(sys.argv[1:])

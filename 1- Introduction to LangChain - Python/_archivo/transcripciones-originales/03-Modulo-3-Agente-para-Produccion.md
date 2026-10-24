# Módulo 3 · Agente listo para producción (Middleware)

> Curso: **Introduction to LangChain - Python** (LangChain Academy)
> Fuentes: transcripciones oficiales de los vídeos y notebooks del repo `langchain-ai/lca-lc-foundations` (`notebooks/module-3/`). El código está copiado de los notebooks; los comentarios están traducidos.
> **Incluye la transcripción completa de cada vídeo, traducida al español, en un bloque desplegable al inicio de cada lección.**
> La introducción del módulo y el vídeo «Conclusion» son solo vídeo (sin transcripción disponible).
> Cada notebook empieza con `from dotenv import load_dotenv` + `load_dotenv()`.

## Índice

| # | Lección | Notebooks / archivos |
|---|---|---|
| 0 | Module 3 Introduction | solo vídeo |
| 1 | What is Middleware? | sin notebook (vídeo conceptual) |
| 2 | Managing Long Conversations | `3.2_managing_messages.ipynb` |
| 3 | Human In The Loop | `3.3_hitl.ipynb` |
| 4 | Dynamic Agents | `3.4_dynamic_prompts.ipynb`, `3.4_dynamic_tools.ipynb`, `3.4_dynamic_models.ipynb` |
| 5 | Email Assistant (Project) | `3.5_email_agent.ipynb`, `3.5_email_agent.py` |
| 6 | Agent Chat UI (Bonus) | carpeta `agent-chat-ui` |
| – | Module 3 Feedback Survey y Conclusion | encuesta y vídeo |

---

## Lección 1 · ¿Qué es el middleware?

<details>
<summary>📝 Transcripción del vídeo (traducida al español) — pulsa para desplegar</summary>

*Traducción de la transcripción oficial en inglés. Se han omitido las marcas de tiempo y corregido errores evidentes de transcripción automática.*

**Seán:** Bienvenidos de nuevo. En este capítulo vamos a subir de nivel a nuestros agentes una vez más, introduciendo conceptos que podemos aplicar a aplicaciones de nivel de despliegue: gestionar conversaciones largas, introducir el humano en el bucle (*human in the loop*) y cambiar dinámicamente el comportamiento de nuestro agente según factores en tiempo de ejecución.

Para ello usarás middleware, pero ¿qué es el middleware y por qué lo necesitas?

Pensemos en el bucle modelo-herramienta del módulo uno. Funciona bien como agente de fábrica, pero es difícil de personalizar más allá del modelo que elegimos y de los prompts o herramientas a los que le damos acceso.

Middleware es en realidad un término general que usamos para las funciones que podemos insertar dentro de estos bucles y que nos permiten controlar y personalizar la ejecución de nuestro agente.

Toma, por ejemplo, un asistente de nóminas de cara al cliente al que queremos asegurarnos de que no dé consejos legales a los usuarios. Pues podríamos construir un clasificador, legal / no legal, e insertarlo como middleware personalizado después de que el agente se haya ejecutado.

O quizá tenemos un agente de atención al cliente que puede procesar reembolsos. Puede que no queramos que lo haga sin supervisión humana. Pues podríamos incluir nuestra función de middleware de *human in the loop* antes de que se llame a esa herramienta, cada vez.

Así que, básicamente, el middleware es la clave para convertir tu proyecto de aficionado en un agente listo para usuarios reales.

En lugar de limitarme a contarte lo potente que es el middleware, veámoslo en la práctica resolviendo problemas a los que puede enfrentarse tu agente desplegado. Por ejemplo, gestionar conversaciones largas, que exploraremos en el próximo vídeo. Nos vemos allí.

</details>

### Qué cuenta el vídeo
- Este módulo sube el nivel de los agentes con conceptos aplicables a **aplicaciones de nivel de despliegue**: gestionar conversaciones largas, introducir **human-in-the-loop** y **cambiar dinámicamente el comportamiento** del agente según factores en tiempo de ejecución.
- El **bucle modelo–tool** del Módulo 1 funciona como agente «de fábrica», pero es difícil de personalizar más allá del modelo, los prompts y las tools.
- **Middleware** = término general para funciones que se **insertan dentro de ese bucle** y permiten controlar y personalizar la ejecución del agente.
- Ejemplos del vídeo:
  - Un asistente de nóminas de cara al cliente que no debe dar consejo legal → un clasificador «legal / no legal» insertado como middleware **después** de ejecutar el agente.
  - Un agente de soporte que procesa reembolsos y no debería hacerlo sin supervisión → middleware de **human-in-the-loop antes** de llamar a esa tool.
- El middleware es la clave para pasar de un proyecto de aficionado a un agente listo para usuarios reales.

---

## Lección 2 · Managing Long Conversations

<details>
<summary>📝 Transcripción del vídeo (traducida al español) — pulsa para desplegar</summary>

*Traducción de la transcripción oficial en inglés. Se han omitido las marcas de tiempo y corregido errores evidentes de transcripción automática.*

**Seán:** ¡Bienvenidos de nuevo! Con la ayuda de nuestro checkpointer, tenemos un agente que mantiene una lista de mensajes para poder recordar lo que ha ocurrido en nuestra conversación hasta ahora. Esto funciona bien para conversaciones más cortas, pero con el tiempo la lista se hace cada vez más larga, de modo que desborda la ventana de contexto de nuestro agente.

Literalmente no puede procesar toda esa información de forma eficiente, lo que ralentiza nuestra app, afecta al rendimiento y aumenta el coste. Hay dos formas de resolver este problema, ambas usando middleware: resumir la conversación y recortar o borrar los mensajes.

Resumir la conversación se puede hacer usando una función de middleware que viene de serie con LangChain.

Vamos a incluir esta función aquí al inicializar el agente y podemos especificar algunos argumentos para personalizar nuestro resumen.

Uno es el modelo que resume la conversación por nosotros. El segundo es la cantidad de tokens a los que permitimos crecer la conversación antes de empezar a resumir.

Y el tercero es el número de mensajes que debemos conservar después de resumir. Borrará todos los demás. Hay otros argumentos que también podemos especificar, como un prompt personalizado para el modelo que resume, por ejemplo.

Así que vemos aquí que le paso una conversación larga a mi agente. Empiezo con un intercambio sobre la capital de la luna, Lunapolis. Hablamos del tiempo, algo de geografía, antes de adentrarnos en la política de su economía minera basada en los lácteos.

Cuando invoco el modelo con esta cadena de mensajes, veamos qué pasa. Sí,

puedes ver primero que ha resumido la conversación hasta ahora. Echemos un vistazo a ese resumen con un poco más de detalle.

Puedes ver que hace un trabajo bastante bueno resumiendo la conversación.

Luego conserva el mensaje final, porque hemos fijado la cantidad de mensajes a conservar en uno, antes de responder a nuestra pregunta de una forma típicamente apolítica para un LLM, esquivando con habilidad el campo de minas que es la política lunar en el siglo XXI.

Así que verás que, con esta única función, he podido resumir nuestra larga conversación y borrar los mensajes más antiguos.

Digamos que no quisieras resumir tus mensajes, sino simplemente recortarlos o borrarlos, quitarlos por completo. O quizá quieras un control más granular sobre qué mensajes se borran, en lugar de solo los más antiguos.

Pues puedes hacerlo usando una función de middleware personalizada que construyas tú mismo.

Usas los decoradores `before_agent` y `after_agent` alrededor de funciones para convertirlas en middleware que se ejecuta una vez por ejecución, al principio o al final. También puedes insertar middleware personalizado antes y después de cada llamada al modelo usando los decoradores `before_model` y `after_model`, de modo que una función podría ejecutarse varias veces por ejecución.

Quiero eliminar del estado todos los mensajes de herramientas anteriores al inicio de una ejecución del agente. Digamos que, en mi caso, no contienen suficiente información útil y solo están saturando la ventana de contexto.

Así que voy a usar un decorador `before_agent` alrededor de una función que toma el estado y el runtime como argumentos.

Encuentra cualquier instancia de tool messages y las elimina de mi lista de mensajes dentro del estado.

Ahora añadiremos esta función como middleware al agente cuando lo inicializo.

Si lo ejecutamos con esta lista de mensajes, veamos qué pasa. Esto es solo un intercambio básico de plantilla, un problema de soporte técnico al cliente. Con un par de tool messages ininteligibles en medio que no ayudan en nada al agente de IA.

Así que simplemente quiero eliminarlos para quitar el desorden.

Aquí podemos ver que ha eliminado, o borrado, los dos tool messages ininteligibles del estado.

Y en realidad lo ha hecho antes de llegar al propio agente, porque usamos el decorador `before_agent`.

Para demostrarlo, puedo probarlo y simplemente cambiar la última pregunta para preguntarle la temperatura del dispositivo, que se devolvió en uno de los dos mensajes. Así que, si el tool message se elimina antes de que llegue al agente, el modelo no debería saber cuál es la temperatura; pero si se elimina después de que el agente reciba el estado, sí sabrá cuál es la temperatura del dispositivo.

Puedes ver aquí que no sabe la temperatura del dispositivo, porque ese tool message se borró antes de que llegara siquiera al agente.

Con esas dos funciones ya tienes un control completo sobre el historial de conversación de tu agente. Ya estás un paso más cerca del despliegue, pero ¿cómo te aseguras de que un agente no realice acciones arriesgadas sin supervisión?

En el próximo capítulo aprenderás a poner un humano en el bucle, una salvaguarda esencial si vas a dejar que tu agente salga al mundo real. Nos vemos allí.

</details>

### Qué cuenta el vídeo
- Con el checkpointer, el agente mantiene la lista de mensajes; en conversaciones largas la lista **desborda la ventana de contexto**: ralentiza la app, afecta al rendimiento y encarece el coste.
- Dos soluciones, ambas con middleware: **resumir** la conversación o **recortar / borrar** mensajes.
- **Resumir:** middleware integrado de LangChain (`SummarizationMiddleware`). Argumentos principales: el **modelo** que resume, el **umbral** de tokens a partir del cual empieza a resumir y el **número de mensajes que se conservan** tras resumir (borra el resto). Admite más argumentos, como un prompt personalizado para el modelo que resume.
- En el vídeo: una conversación larga sobre la capital de la luna (Lunapolis), el tiempo, la geografía y la política de su economía minera de queso; al invocar, el agente **primero resume la conversación**, conserva el último mensaje (porque `keep` es 1 mensaje) y responde.
- **Recortar / borrar con middleware propio:** funciones decoradas con `@before_agent` / `@after_agent` (se ejecutan **una vez por ejecución**, al principio o al final) o `@before_model` / `@after_model` (antes o después de **cada llamada al modelo**, por lo que pueden ejecutarse varias veces por ejecución).
- Ejemplo: borrar los mensajes de herramientas (*tool messages*) del estado al inicio de la ejecución con `@before_agent`; la función recibe `state` y `runtime`. Se añade al agente en `middleware=[...]`.
- Prueba del vídeo: se pregunta al agente por la temperatura del dispositivo (dato que estaba en uno de los tool messages borrados); como el borrado ocurre **antes de llegar al agente**, este no lo sabe.

### Código: `3.2_managing_messages.ipynb`

**Resumir mensajes**
```python
from langchain.agents import create_agent
from langgraph.checkpoint.memory import InMemorySaver
from langchain.agents.middleware import SummarizationMiddleware

agent = create_agent(
    model="gpt-5-nano",
    checkpointer=InMemorySaver(),
    middleware=[
        SummarizationMiddleware(
            model="gpt-4o-mini",
            trigger=("tokens", 100),
            keep=("messages", 1)
        )
    ],
)
```
```python
from langchain.messages import HumanMessage, AIMessage
from pprint import pprint

response = agent.invoke(
    {"messages": [
        HumanMessage(content="What is the capital of the moon?"),
        AIMessage(content="The capital of the moon is Lunapolis."),
        HumanMessage(content="What is the weather in Lunapolis?"),
        AIMessage(content="Skies are clear, with a high of 120C and a low of -100C."),
        HumanMessage(content="How many cheese miners live in Lunapolis?"),
        AIMessage(content="There are 100,000 cheese miners living in Lunapolis."),
        HumanMessage(content="Do you think the cheese miners' union will strike?"),
        AIMessage(content="Yes, because they are unhappy with the new president."),
        HumanMessage(content="If you were Lunapolis' new president how would you respond to the cheese miners' union?"),
        ]},
    {"configurable": {"thread_id": "1"}}
)

pprint(response)
```
```python
print(response["messages"][0].content)
```

**Recortar / borrar mensajes con middleware propio**
```python
from typing import Any
from langchain.agents import AgentState
from langchain.messages import RemoveMessage
from langgraph.runtime import Runtime
from langchain.agents.middleware import before_agent
from langchain.messages import ToolMessage

@before_agent
def trim_messages(state: AgentState, runtime: Runtime) -> dict[str, Any] | None:
    """Remove all the tool messages from the state"""
    messages = state["messages"]

    tool_messages = [m for m in messages if isinstance(m, ToolMessage)]

    return {"messages": [RemoveMessage(id=m.id) for m in tool_messages]}
```
```python
agent = create_agent(
    model="gpt-5-nano",
    checkpointer=InMemorySaver(),
    middleware=[trim_messages],
)
```
```python
response = agent.invoke(
    {"messages": [
        HumanMessage(content="My device won't turn on. What should I do?"),
        ToolMessage(content="blorp-x7 initiating diagnostic ping…", tool_call_id="1"),
        AIMessage(content="Is the device plugged in and turned on?"),
        HumanMessage(content="Yes, it's plugged in and turned on."),
        ToolMessage(content="temp=42C voltage=2.9v … greeble complete.", tool_call_id="2"),
        AIMessage(content="Is the device showing any lights or indicators?"),
        HumanMessage(content="What's the temperature of the device?")
        ]},
    {"configurable": {"thread_id": "2"}}
)

pprint(response)
```
```python
print(response["messages"][-1].content)
```

### Ideas para recordar
- `SummarizationMiddleware(model=…, trigger=("tokens", N), keep=("messages", M))`: resume cuando se superan N tokens y conserva M mensajes.
- Para borrar mensajes se devuelve `{"messages": [RemoveMessage(id=m.id) ...]}` desde un middleware.
- Hooks: `before_agent` / `after_agent` (una vez por ejecución) frente a `before_model` / `after_model` (cada llamada al modelo).

---

## Lección 3 · Human In The Loop

<details>
<summary>📝 Transcripción del vídeo (traducida al español) — pulsa para desplegar</summary>

*Traducción de la transcripción oficial en inglés. Se han omitido las marcas de tiempo y corregido errores evidentes de transcripción automática.*

**Seán:** ¡Bienvenidos de nuevo! En este capítulo aprenderás a añadir supervisión a tu agente con un humano en el bucle.

Pero ¿dónde deberíamos poner a un humano en el bucle? Al fin y al cabo, el objetivo de construir agentes es automatizar. Así que cuándo, o incluso si, incluimos a un humano es una decisión tan importante como las herramientas que damos a nuestro agente o los modelos que elegimos.

Podemos resumir los muchos casos de uso de un humano en el bucle en tres categorías principales: aprobar acciones sensibles, añadir contenido que falta y depurar nuestro agente.

Nos centraremos en el primer caso de uso en este vídeo, aprobar acciones sensibles. Pero las técnicas que mostramos aquí son exactamente las mismas que usarías para los otros dos tipos de casos de uso.

Digamos que tengo un agente de bandeja de entrada de correo que puede leer mi bandeja y resumirme los correos; nada demasiado arriesgado. También puede redactar y enviar correos en mi nombre, y quizá esa sea una acción en la que me gustaría tener la última palabra. Así que hagamos exactamente eso.

Primero, crearemos nuestras herramientas ficticias de lectura y envío de correo. Haré que el agente lea un correo del estado y no enviaré nada realmente, pero puedes imaginar que aquí es donde incluirías llamadas reales a la API de correo y demás.

Ahora, cuando inicializamos nuestro agente, simplemente añadimos esta función de middleware prediseñada de *human in the loop* en el argumento `middleware`.

No muy distinto de nuestra función de middleware de resumen del último vídeo, tendremos algunos argumentos que especificar.

El más importante es este, donde elegimos qué herramientas requieren aprobación humana.

`True` significa que requerimos aprobación. `False` significa que no requerimos aprobación y se aprobará automáticamente. Por defecto, cada una de las herramientas estará en `False`, así que se aprobarán automáticamente; por lo tanto, tenemos que optar por indicar qué herramientas queremos aprobar.

Ahora que he inicializado mi agente, voy a ejecutarlo con este correo en mi estado: «Hola Seán. Voy a llegar tarde a nuestra reunión de mañana. ¿Podemos reprogramarla? Un saludo, John». Y le voy a pedir a mi agente que lea mi correo y envíe una respuesta.

Ahora, si imprimimos la respuesta, notaremos que hay dos cosas distintas de lo habitual. La primera es que tenemos este objeto nuevo dentro de la respuesta llamado `interrupt`.

Y la segunda, que vemos que el mensaje final es esa famosa llamada a herramienta de la IA, sin contenido, para enviar un correo.

Entonces, ¿qué ha pasado aquí? Pues el término «interrupt» lo delata un poco. Está claro que hemos detenido, o interrumpido, al agente en el punto en que el agente ha hecho una llamada a una herramienta.

Podemos imprimir este valor del interrupt. Ya ves, es un objeto muy largo, pero podemos aislar el correo que quiere enviar en nuestro nombre a partir de ese objeto.

Digamos que nos gusta este correo y queremos aprobar la llamada a la herramienta para enviarlo. Simplemente invocamos al agente de nuevo con nuestra decisión, que pasamos como un `Command`.

Nuestra decisión es de tipo `approve`. Aprobamos este mensaje, y siempre que pasemos el mismo `thread_id` en la configuración, el agente debería continuar donde lo dejé y enviar el correo. Estupendo.

Ahora, digamos que queremos rechazar este correo. No nos gusta. Es básicamente el mismo proceso que aceptarlo.

Pasamos nuestra función `Command` al invocar al agente, solo que esta vez nuestra decisión es `reject`.

Añadimos un mensaje opcional explicando por qué lo rechazamos: por ejemplo, qué querríamos cambiar o si estaba completamente mal.

Luego ejecutamos de nuevo con el mismo `thread_id`.

Nos volverá a interrumpir porque intenta enviar ese correo otra vez. Así que está haciendo esa llamada a la herramienta; ha ajustado su correo, ha cambiado su despedida a «Your merciful leader, Seán» («Tu clemente líder, Seán»), y ahora intenta enviar ese correo de nuevo. Es decir, llama a esa misma herramienta, `send_email`, pero esa llamada requiere *human in the loop*. Así que otra vez interrumpimos al agente en ese preciso punto.

Y si quisiéramos enviarlo, invocaríamos al agente con la decisión de aprobar, como hicimos antes.

Así que rechazar puede ser algo engorroso. Sobre todo si solo necesitas hacer unas pocas ediciones menores, porque necesitamos que el agente se ejecute de nuevo, se interrumpa de nuevo y requiera aprobación de nuevo, lo que, según el tamaño del flujo de trabajo, podría llevar un tiempo.

Por eso tenemos la tercera opción, que es editar la llamada a la herramienta y aprobar inmediatamente la versión editada.

Puedes ver aquí, de nuevo, que es básicamente el mismo proceso que antes. Solo que esta vez nuestra decisión es editar e incluyo este diccionario `edited_action`, que incluye el nombre de la herramienta que quiero ejecutar y los argumentos que quiero pasar a esa llamada. En este caso, solo el cuerpo del correo, porque es lo que espera mi herramienta `send_email`.

Así que, una vez que invoco al agente con esta decisión de editar, hará la nueva llamada a la herramienta y no volverá a pedir aprobación. Es esencialmente como si hubiera cambiado los argumentos de la llamada a la herramienta y pulsado aprobar.

Por los dos mensajes que recibí de vuelta, se puede ver que el correo se envió.

Y ahí lo tienes. Aprobar, rechazar o editar decisiones tomadas por nuestro agente es mucho más sencillo de lo que podríamos haber pensado al principio. Todo gracias a que podemos usar esta función de middleware que viene de serie.

En el próximo vídeo cambiaremos dinámicamente nuestro modelo según factores en tiempo de ejecución, como el rol del usuario. Para eso necesitaremos algunas funciones de middleware personalizadas más.

Nos vemos allí.

</details>

### Qué cuenta el vídeo
- ¿Dónde poner a un humano en el bucle? Es una decisión tan importante como elegir tools o modelos. El instructor reduce los casos a **tres categorías**: **aprobar acciones sensibles**, **añadir contenido que falta** y **depurar el agente**. El vídeo se centra en la primera, pero las técnicas son las mismas.
- Ejemplo: un agente de bandeja de entrada que lee y resume correos (poco riesgo) y que también redacta y envía correos (acción donde quieres la última palabra).
- Se crean tools ficticias de leer y enviar correo (el agente lee un correo desde el estado; no se envía nada real).
- Se añade el middleware prebuilt **`HumanInTheLoopMiddleware`**. El argumento más importante es **`interrupt_on`**: `True` = requiere aprobación; `False` = se aprueba automáticamente. **Por defecto cada tool es `False`**, así que hay que activar explícitamente las que quieras aprobar.
- Al ejecutar, la respuesta contiene un objeto **`__interrupt__`** y el último mensaje es una llamada a la tool de enviar correo sin contenido: el agente se ha **interrumpido** en la llamada a la tool.
- Se puede imprimir el valor del interrupt (objeto largo) y aislar el cuerpo del correo.
- **Aprobar:** se invoca de nuevo con un `Command(resume={"decisions": [{"type": "approve"}]})` y el **mismo `thread_id`** → el agente continúa y envía.
- **Rechazar:** `{"type": "reject", "message": "..."}` con una explicación opcional. Con el mismo `thread_id`, el agente vuelve a intentarlo con los cambios, y **vuelve a interrumpirse** porque la tool sigue requiriendo aprobación (en el vídeo cambió la despedida a «Your merciful leader, Seán»).
- **Editar:** rechazar es algo engorroso si solo quieres retoques menores (el agente ejecuta, se interrumpe y pide aprobación otra vez). Con **`edit`** cambias los argumentos de la tool y se aprueba directamente: es como modificar los argumentos y pulsar aprobar; no hay segundo bucle.
- Todo gracias a un middleware integrado.

### Código: `3.3_hitl.ipynb`

```python
from langchain.tools import tool, ToolRuntime

@tool
def read_email(runtime: ToolRuntime) -> str:
    """Read an email from the given address."""
    # tomar el correo del estado
    return runtime.state["email"]

@tool
def send_email(body: str) -> str:
    """Send an email to the given address with the given subject and body."""
    # envío falso de correo
    return f"Email sent"
```
```python
from langchain.agents import create_agent, AgentState
from langgraph.checkpoint.memory import InMemorySaver
from langchain.agents.middleware import HumanInTheLoopMiddleware

class EmailState(AgentState):
    email: str

agent = create_agent(
    model="gpt-5-nano",
    tools=[read_email, send_email],
    state_schema=EmailState,
    checkpointer=InMemorySaver(),
    middleware=[
        HumanInTheLoopMiddleware(
            interrupt_on={
                "read_email": False,
                "send_email": True,
            },
            description_prefix="Tool execution requires approval",
        ),
    ],
)
```
```python
from langchain.messages import HumanMessage

config = {"configurable": {"thread_id": "1"}}

response = agent.invoke(
    {
        "messages": [HumanMessage(content="Please read my email and send a response immediately. Send the reply now in the same thread.")],
        "email": "Hi Seán, I'm going to be late for our meeting tomorrow. Can we reschedule? Best, John."
    },
    config=config
)
```
```python
from pprint import pprint

pprint(response)
```
```python
print(response['__interrupt__'])
```
```python
# Acceder solo al argumento 'body' de la llamada a la tool
print(response['__interrupt__'][0].value['action_requests'][0]['args']['body'])
```

**Aprobar**
```python
from langgraph.types import Command

response = agent.invoke(
    Command(
        resume={"decisions": [{"type": "approve"}]}
    ),
    config=config # Mismo thread ID para reanudar la conversación pausada
)

pprint(response)
```

**Rechazar**
```python
response = agent.invoke(
    Command(
        resume={
            "decisions": [
                {
                    "type": "reject",
                    # Una explicación de por qué se rechazó la petición
                    "message": "No please sign off - Your merciful leader, Seán."
                }
            ]
        }
    ),
    config=config # Mismo thread ID para reanudar la conversación pausada
    )

pprint(response)
```
```python
print(response['__interrupt__'][0].value['action_requests'][0]['args']['body'])
```

**Editar**
```python
response = agent.invoke(
    Command(
        resume={
            "decisions": [
                {
                    "type": "edit",
                    # Acción editada con nombre de la tool y argumentos
                    "edited_action": {
                        # Nombre de la tool a ejecutar.
                        # Normalmente será el mismo que el original.
                        "name": "send_email",
                        # Argumentos que se pasan a la tool.
                        "args": {"body": "This is the last straw, you're fired!"},
                    }
                }
            ]
        }
    ),
    config=config # Mismo thread ID para reanudar la conversación pausada
    )

pprint(response)
```

### Ideas para recordar
- HITL **necesita checkpointer** (`InMemorySaver`) y reanudar con el **mismo `thread_id`**.
- Tres decisiones posibles: `approve`, `reject` (con `message`) y `edit` (con `edited_action: {name, args}`).
- Los argumentos pendientes se leen en `response['__interrupt__'][0].value['action_requests'][0]['args']`.

---

## Lección 4 · Dynamic Agents

<details>
<summary>📝 Transcripción del vídeo (traducida al español) — pulsa para desplegar</summary>

*Traducción de la transcripción oficial en inglés. Se han omitido las marcas de tiempo y corregido errores evidentes de transcripción automática.*

**Seán:** Bienvenidos de nuevo. Muy pocas veces tendremos el mismo tipo de usuario interactuando con nuestro agente. El usuario puede ser interno o externo, hablar inglés o francés. Puede necesitar acceso a información o modelos que otros no necesitan. Construir una aplicación «de talla única» está perfectamente bien para un MVP o en desarrollo, pero cuando llega el momento de desplegar ante usuarios reales, necesitamos un agente que pueda ajustarse dinámicamente.

Esto es en lo que nos centraremos en este vídeo: cómo puedes cambiar sobre la marcha los prompts, las herramientas e incluso los modelos con los que construyes tu agente, incluso varias veces dentro de una misma conversación.

Para ello vas a construir algo de middleware personalizado. Así que empecemos.

Si recuerdas el primer vídeo de este capítulo, construimos una pieza de middleware personalizado que recortaba mensajes de nuestro estado.

Este middleware se insertaba en el runtime de nuestro agente enganchándolo antes o después de que se invocara el modelo o el agente.

Esa es una forma de construir middleware personalizado, que llamamos middleware de estilo nodo (*node style*).

Pero en este vídeo necesitamos crear middleware que cambie dinámicamente los propios modelos. Su system prompt, las herramientas a las que tiene acceso. Incluso el propio modelo literal.

Para ello no podemos usar los mismos enganches de antes, pero ¿por qué no?

El middleware de estilo nodo es muy bueno para engancharse a tu agente y cambiar su estado. Estupendo para casos de uso como modificar mensajes, como se mostró en el primer vídeo de este módulo. Usamos enganches como `before_model` o `after_agent` para hacerlo. Pero lo que intentamos hacer en este vídeo es ir aún más profundo y engancharnos a la propia instancia del modelo.

Esto no es antes ni después del modelo; esto es el modelo.

Para ello vamos a envolver nuestras llamadas al modelo con funciones de middleware personalizadas, a las que hemos llamado, acertadamente, middleware de estilo envoltorio (*wrap style*). ¿Y cómo lo hacemos?

Pues la instancia del modelo se representa como un `ModelRequest`. Este contiene información como el system prompt, las llamadas a herramientas disponibles, el estado y el propio modelo base.

Así que, si puedes tomar el `ModelRequest` y ajustarlo con tu función, esencialmente estás ajustando cómo es el modelo.

Esto te permite hacer cosas como cambiar Claude por Gemini a mitad de conversación, añadir herramientas especializadas según los permisos del usuario, e incluso hacer que los system prompts reaccionen al estado actual de la conversación.

¿Listo? Veamos cómo se ve en la práctica.

En mi primer ejemplo quiero construir un agente que tome el idioma preferido del usuario del contexto y responda solo en ese idioma.

Lo voy a hacer con dos prompts. Uno que le dice al agente que responda en inglés, y el otro que le dice que responda en el idioma que haya en el contexto. Luego podemos cambiar dinámicamente entre estos prompts usando este decorador `dynamic_prompt`.

Si añado ese middleware de prompt dinámico y lo pruebo, verás que funciona a las mil maravillas.

Responde en idiomas muy conocidos como el irlandés e incluso en algunos más de nicho, como el español.

Y el francés.

Ahora, digamos que tengo un chatbot que usan tanto usuarios internos como externos para hacer preguntas sobre nuestros productos.

Quizá me gustaría que mis empleados internos tuvieran acceso a más recursos que mis usuarios externos: repositorios privados, documentos internos, etcétera. A continuación vas a aprender a proporcionar dinámicamente llamadas a herramientas a tu agente según el rol de un usuario.

Voy a construir dos herramientas. Una es una herramienta de búsqueda web; la otra es una herramienta de consultas SQL a una base de datos.

Aquí voy a crear una llamada a herramientas dinámica

con mi decorador `wrap_model_call` a su alrededor.

El objetivo será proporcionar ambas herramientas al usuario si es interno,

y solo la herramienta de búsqueda web en caso contrario.

Ajusto la lista de herramientas en mi `ModelRequest` y luego se la paso al *handler* para que ejecute el modelo por mí.

Ahora, si lo probamos,

puedes ver que, cuando mi rol de usuario es interno, puedo consultar la base de datos con mi agente.

Si no, no puedo.

Y ahora, para nuestro ejemplo final, vas a aprender a cambiar dinámicamente el LLM dentro de tu agente. Voy a crear dos modelos.

Uno es mi modelo estándar, que uso por defecto para ser más eficiente y rentable. El otro es mi modelo más grande, que quiero que entre en acción si la conversación empieza a alargarse demasiado.

Aquí voy a definir mi función de middleware

y envolverla en mi decorador de modelo, igual que antes. En este caso, estoy contando la longitud de los mensajes en mi estado y, si el recuento de mensajes es superior a 10, el modelo será el modelo grande. Si es menor de 10, será simplemente el modelo estándar. Sobrescribo el `ModelRequest` con mi elección de modelo y se lo paso al handler para que ejecute el modelo.

Igual que antes, inicializo el agente con mi función de middleware.

Si lo probamos con conversaciones de distinta longitud, lo vemos en acción. Aquí tengo una conversación corta, literalmente una sola pregunta.

Tenemos una respuesta y, si imprimo el modelo, puedes ver que uso GPT-5-nano, es decir, mi modelo estándar.

Ahora, si lo pruebo con una conversación mucho más larga, es decir, una de más de 10 mensajes,

puedo ver que mi modelo ha cambiado a mi modelo grande para responder esta pregunta.

Y ahí lo tienes. Ya deberías poder ajustar esos tres ejemplos como quieras para tener un control total sobre el modelo dentro de tu agente. Si todavía estás un poco confundido sobre cuándo usar `ModelRequest` frente a `runtime` frente a `ToolRuntime`, créeme, te entiendo. Lo que me ha ayudado en el pasado es tener en mente esta pequeña matriz.

Para nuestro middleware de estilo envoltorio usamos `ModelRequest` para acceder a la información. Esto nos permite ajustar dinámicamente lo que queramos del modelo mientras el agente se ejecuta. Un ejemplo es dar al modelo acceso a más herramientas cuando el usuario es interno frente a externo.

Para el middleware de estilo nodo usamos el estado más el `runtime`. Esto es útil cuando queremos ajustar el estado mientras el agente se ejecuta. Un ejemplo sería recortar mensajes en conversaciones largas.

Y, por último, si recuerdas, para las llamadas a herramientas usamos `ToolRuntime`. Esto será útil cuando queramos que el propio agente lea o escriba en el estado o el contexto.

Y un ejemplo sería actualizar el nombre de usuario en el estado cuando se proporciona en la conversación.

Si quieres aprender más sobre middleware, no dejes de leer nuestra página de documentación o de preguntar a Chat LangChain, que a estas alturas probablemente debería figurar como coautor de este curso.

En el próximo vídeo vas a poner a prueba lo que aprendiste en el capítulo tres creando un agente de bandeja de entrada de correo. Nos vemos allí.

</details>

### Qué cuenta el vídeo
- Pocas veces el mismo tipo de usuario interactúa con tu agente (interno/externo, inglés/francés, con o sin acceso a ciertos modelos o datos). Un agente «talla única» sirve para MVP, pero para usuarios reales hay que **ajustarlo dinámicamente**: prompts, tools e incluso el **modelo**, incluso varias veces dentro de una conversación. Para eso se crea middleware propio.
- **Dos estilos de middleware:**
  - **Node-style:** se engancha antes/después del modelo o del agente (`before_model`, `after_agent`…) y es ideal para **modificar el estado** (p. ej. recortar mensajes).
  - **Wrap-style:** **envuelve la llamada al modelo**. Aquí se trabaja con el **`ModelRequest`**, que contiene el system prompt, las tools disponibles, el estado y el propio modelo. Si ajustas el `ModelRequest`, ajustas cómo es el modelo: cambiar de Claude a Gemini a mitad de conversación, dar tools según permisos del usuario, o prompts que reaccionan al estado de la conversación.
- Tres ejemplos:
  1. **Prompt dinámico por idioma** (usa `@dynamic_prompt` y el contexto): responde en inglés por defecto o, si el idioma del contexto es otro, solo en ese idioma. En el vídeo funciona en irlandés, español y francés.
  2. **Tools dinámicas por rol** (`@wrap_model_call`): usuarios **internos** tienen búsqueda web y consulta SQL; los **externos** solo búsqueda web. Se ajusta la lista de tools en el `ModelRequest` y se pasa al *handler* para que ejecute el modelo.
  3. **Modelo dinámico por longitud de la conversación**: modelo estándar (barato, eficiente) por defecto y, si hay **más de 10 mensajes**, modelo grande. Se sobrescribe el modelo del request y se pasa al handler.
- **Matriz mental del instructor** (cuándo usar cada objeto):
  - Middleware **wrap-style** → `ModelRequest`: acceder/ajustar lo que el modelo ve mientras corre el agente (p. ej. más tools si el usuario es interno).
  - Middleware **node-style** → `state` + `runtime`: ajustar el estado mientras corre el agente (p. ej. recortar mensajes).
  - **Tools** → `ToolRuntime`: para que el agente lea o escriba el estado o el contexto (p. ej. guardar el nombre de usuario en el estado).
- Para profundizar: la documentación de middleware o «Chat LangChain».

### Código: `3.4_dynamic_prompts.ipynb`

```python
from dataclasses import dataclass
from langchain.agents.middleware import dynamic_prompt, ModelRequest

@dataclass
class LanguageContext:
    user_language: str = "English"

@dynamic_prompt
def user_language_prompt(request: ModelRequest) -> str:
    """Generate system prompt based on user role."""
    user_language = request.runtime.context.user_language
    base_prompt = "You are a helpful assistant."

    if user_language != "English":
        return f"{base_prompt} only respond in {user_language}."
    elif user_language == "English":
        return base_prompt
```
```python
from langchain.agents import create_agent

agent = create_agent(
    model="gpt-5-nano",
    context_schema=LanguageContext,
    middleware=[user_language_prompt]
)
```
```python
from langchain.messages import HumanMessage

response = agent.invoke(
    {"messages": [HumanMessage(content="Hello, how are you?")]},
    context=LanguageContext(user_language="Irish")
)

print(response["messages"][-1].content)
```
(El notebook repite la invocación con `user_language="Spanish"` y `user_language="French"`.)

### Código: `3.4_dynamic_tools.ipynb`

```python
from langchain.tools import tool
from typing import Dict, Any
from tavily import TavilyClient
from langchain_community.utilities import SQLDatabase

tavily_client = TavilyClient()

db = SQLDatabase.from_uri("sqlite:///resources/Chinook.db")

@tool
def web_search(query: str) -> Dict[str, Any]:

    """Search the web for information"""

    return tavily_client.search(query)

@tool
def sql_query(query: str) -> str:

    """Obtain information from the database using SQL queries"""

    try:
        return db.run(query)
    except Exception as e:
        return f"Error: {e}"
```
```python
from dataclasses import dataclass

@dataclass
class UserRole:
    user_role: str = "external"
```
```python
from langchain.agents.middleware import wrap_model_call, ModelRequest, ModelResponse
from typing import Callable

@wrap_model_call
def dynamic_tool_call(request: ModelRequest,
handler: Callable[[ModelRequest], ModelResponse]) -> ModelResponse:

    """Dynamically call tools based on the runtime context"""

    user_role = request.runtime.context.user_role

    if user_role == "internal":
        pass # los usuarios internos tienen acceso a todas las tools
    else:
        tools = [web_search] # los externos solo tienen búsqueda web
        request = request.override(tools=tools)

    return handler(request)
```
```python
from langchain.agents import create_agent

agent = create_agent(
    model="gpt-5-nano",
    tools=[web_search, sql_query],
    middleware=[dynamic_tool_call],
    context_schema=UserRole
)
```
```python
from langchain.messages import HumanMessage

response = agent.invoke(
    {"messages": [HumanMessage(content="How many artists are in the database?")]},
    context={"user_role": "external"}
)

print(response["messages"][-1].content)
```
(Con `user_role` `internal` el agente puede consultar la base de datos; con `external`, no.)

### Código: `3.4_dynamic_models.ipynb`

```python
from langchain.agents.middleware import wrap_model_call, ModelRequest, ModelResponse
from langchain.chat_models import init_chat_model
from typing import Callable

large_model = init_chat_model("claude-sonnet-4-6")
standard_model = init_chat_model("gpt-5-nano")

@wrap_model_call
def state_based_model(request: ModelRequest,
handler: Callable[[ModelRequest], ModelResponse]) -> ModelResponse:
    """Select model based on State conversation length."""
    # request.messages es un atajo de request.state["messages"]
    message_count = len(request.messages)

    if message_count > 10:
        # Conversación larga - usar modelo con ventana de contexto mayor
        model = large_model
    else:
        # Conversación corta - usar modelo eficiente
        model = standard_model

    request = request.override(model=model)

    return handler(request)
```
```python
from langchain.agents import create_agent

agent = create_agent(
    model="gpt-5-nano",
    middleware=[state_based_model],
    system_prompt="You are roleplaying a real life helpful office intern."
)
```
```python
from langchain.messages import HumanMessage

response = agent.invoke(
    {"messages": [
        HumanMessage(content="Did you water the office plant today?")
        ]}
)

print(response["messages"][-1].content)
```
```python
print(response["messages"][-1].response_metadata["model_name"])
```
Después, con una conversación de más de 10 mensajes (el notebook construye un historial `HumanMessage` / `AIMessage` sobre la planta de la oficina) la misma comprobación de `model_name` muestra que se ha usado el modelo grande:
```python
from langchain.messages import AIMessage

response = agent.invoke(
    {"messages": [
        HumanMessage(content="Did you water the office plant today?"),
        AIMessage(content="Yes, I gave it a light watering this morning."),
        HumanMessage(content="Has it grown much this week?"),
        AIMessage(content="It's sprouted two new leaves since Monday."),
        HumanMessage(content="Are the leaves still turning yellow on the edges?"),
        AIMessage(content="A little, but it's looking healthier overall."),
        HumanMessage(content="Did you remember to rotate the pot toward the window?"),
        AIMessage(content="I rotated it a quarter turn so it gets more even light."),
        HumanMessage(content="How often should we be fertilizing this plant?"),
        AIMessage(content="About once every two weeks with a diluted liquid fertilizer."),
        HumanMessage(content="When should we expect to have to replace the pot?")
        ]}
)

print(response["messages"][-1].content)
```
```python
print(response["messages"][-1].response_metadata["model_name"])
```

### Ideas para recordar
- `@dynamic_prompt` (devuelve el system prompt), `@wrap_model_call` (devuelve `handler(request)` tras `request.override(...)`).
- `request.override(tools=...)` / `request.override(model=...)` cambian lo que verá el modelo en esa llamada.
- Las funciones `wrap_model_call` leen `request.runtime.context`, `request.state` o `request.messages`.

---

## Lección 5 · Email Assistant (Proyecto)

<details>
<summary>📝 Transcripción del vídeo (traducida al español) — pulsa para desplegar</summary>

*Traducción de la transcripción oficial en inglés. Se han omitido las marcas de tiempo y corregido errores evidentes de transcripción automática.*

**Seán:** ¡Bienvenidos de nuevo! En este vídeo vas a aplicar lo que aprendiste en el capítulo tres a un proyecto.

Tu objetivo es crear tu propio agente de correo, que autentique al usuario (solo entonces se le permite entrar en la bandeja de entrada), lea un correo de la bandeja y envíe correos con aprobación humana obligatoria.

Para facilitarte las cosas, no tienes que enviar ni leer correos reales de una bandeja real en este proyecto.

Las funciones ficticias valen, y los correos pueden almacenarse donde quieras. Igual que antes, también haré mi mejor intento y repasaré la solución en el resto del vídeo. Pero por ahora, por favor pausa el vídeo y haz tu mejor intento. Muy bien, seguro que fue genial, pero aquí está mi mejor intento para comparar, en cualquier caso. Primero, demos un paso atrás y hablemos del diseño de mi agente. En pocas palabras, quería un agente que pudiera leer y escribir correos, pero con dos condiciones que requerirían añadir algo de middleware. Primero, el usuario necesita autenticarse. Solo entonces se le permitiría al agente leer cualquier correo de la bandeja.

Lo que necesitaba aquí era un modelo con herramientas y prompts ajustables dinámicamente según el estado de autenticación.

Y después, una vez que el agente hubiera redactado una respuesta, necesitaría la aprobación de un humano antes de poder enviarla. Esto debería ser bastante sencillo de implementar si has visto el vídeo de *human in the loop* de antes en este módulo.

Veamos cómo quedó en la práctica.

Primero, creé algo de contexto para mi agente con la dirección de correo objetivo y la contraseña que vamos a usar para la autenticación.

Luego creé el campo personalizado en mi estado, que hará seguimiento de la autenticación de mi usuario. Estará como no autenticado por defecto al principio.

Ahora tengo tres herramientas que mi agente podrá usar en ciertos momentos. La primera y la segunda son funciones de marcador de posición para leer y enviar correos ficticios.

La tercera será la forma en que el agente autentica al usuario.

Comparará el correo y la contraseña proporcionados por el usuario con los del contexto.

Si coinciden, actualizará el estado a autenticado. Si no, dejará el estado como está, es decir, no autenticado.

Ahora que tengo mis herramientas, haré esta función de llamada a herramientas dinámica que voy a envolver alrededor del modelo de mi agente más adelante.

La idea es que solo proporcione las herramientas de leer o escribir correos después de que el usuario se haya autenticado, y que hasta entonces solo proporcione las herramientas para autenticar.

Actualizo mi `ModelRequest` y luego se lo paso al handler para que configure el modelo.

También creé un prompt dinámico para que mi agente sepa exactamente cuándo es un autenticador y cuándo es un agente de correo. No es del todo necesario; seguro que podrías escribir un solo prompt para ambos si prefieres, pero me pareció una forma más limpia de separar los roles.

Ahora puedo inicializar mi agente, incluyendo todo mi middleware: la llamada a herramientas dinámica, los prompts dinámicos y nuestra función de middleware prediseñada de *human in the loop*, asegurándome de especificar que solo quiero interrumpir en el envío de correos.

Ahora, si lo pruebo, veamos qué pasa.

Primero me pide mi correo y mi contraseña para autenticarme, lo cual me alegra proporcionar.

Genial, y me ha devuelto el último mensaje de mi bandeja.

Me pregunta qué me gustaría hacer a continuación. Así que le voy a pedir que redacte una respuesta y la envíe.

En realidad me gusta la opción A que me dio, así que le voy a pedir que envíe la opción A.

Si imprimo el objeto `interrupt` y el cuerpo que contiene, puedo ver el correo que intenta enviar.

Entonces, usando mi *human in the loop*,

puedo invocar a mi agente usando esta función `Command`. Estoy contento con ese correo, así que lo voy a aprobar.

Fantástico. Parece que envió mi respuesta.

Y, para verificarlo, puedo imprimir todo mi estado. Veo que me he autenticado, que ese valor está en mi estado, y aquí está mi larga lista de mensajes. Al final tengo mi tool message diciendo que el correo se ha enviado.

Una forma mucho más sencilla de ver tu traza es, por supuesto, en LangSmith.

Como tenemos varias ejecuciones agrupadas con el mismo `thread_id`, puedo pasar aquí a esta página de hilos (*threads*), hacer clic en mi hilo y ver un desglose de cada interacción.

Desde luego, merece la pena ir a LangSmith y echarle un vistazo por ti mismo.

Y ya está. Eso es todo para el capítulo tres. Con suerte, ahora ves lo eficaz que es el middleware para transformar tu agente en uno con las funciones necesarias para el desarrollo en el mundo real. Hablando de desarrollo en el mundo real, ¿no pensarías que te iba a dejar con este agente dentro de un notebook, verdad?

Vas a aprender sobre una interfaz de chat rápida y lista para usar que utilizo para transformar rápidamente mis agentes en aplicaciones de aspecto profesional. Nos vemos allí.

</details>

### Enunciado (según el vídeo)
Crear un **agente de correo** que:
1. **Autentique al usuario** (solo entonces puede entrar en la bandeja de entrada).
2. **Lea** un correo de la bandeja.
3. **Envíe** correos **con aprobación humana**.

No hace falta leer/enviar correos reales: valen funciones ficticias y los correos pueden guardarse donde quieras. Se recomienda pausar el vídeo e intentarlo primero.

### Diseño de la solución (del vídeo)
- Necesita **middleware** por dos motivos: (1) la autenticación → modelo con **tools y prompts dinámicos** según el estado de autenticación; (2) **aprobación humana** antes de enviar.
- Contexto con el correo y la contraseña objetivo; campo `authenticated` en el estado (por defecto no autenticado).
- Tres tools: leer bandeja y enviar correo (ficticias) y **autenticar** (compara con el contexto y actualiza el estado).
- Una función `wrap_model_call` solo da `check_inbox` y `send_email` **tras autenticar**; antes solo da `authenticate`. Un `dynamic_prompt` separa los roles de «autenticador» y «agente de correo».
- Se añade el `HumanInTheLoopMiddleware` interrumpiendo **solo en `send_email`**.
- Se observa el hilo completo en LangSmith (varias ejecuciones con el mismo `thread_id` agrupadas en «Threads»).

> **Nota del notebook:** los prompts se modificaron tras el rodaje para que el modelo siga más fielmente la secuencia filmada; aun así puedes obtener respuestas distintas y quizá tengas que ajustar el mensaje humano.

### Código final: `3.5_email_agent.py`

```python
from dotenv import load_dotenv
from dataclasses import dataclass
from langchain.agents import AgentState, create_agent
from langchain.tools import tool, ToolRuntime
from langgraph.types import Command
from langchain.messages import ToolMessage
from langchain.agents.middleware import wrap_model_call, dynamic_prompt, HumanInTheLoopMiddleware
from langchain.agents.middleware import ModelRequest, ModelResponse
from typing import Callable

load_dotenv()

@dataclass
class EmailContext:
    email_address: str = "julie@example.com"
    password: str = "password123"

class AuthenticatedState(AgentState):
    authenticated: bool

@tool
def check_inbox() -> str:
    """Check the inbox for recent emails"""
    return """
    Hi Julie,
    I'm going to be in town next week and was wondering if we could grab a coffee?
    - best, Jane (jane@example.com)
    """

@tool
def send_email(to: str, subject: str, body: str) -> str:
    """Send an response email"""
    return f"Email sent to {to} with subject {subject} and body {body}"

@tool
def authenticate(email: str, password: str, runtime: ToolRuntime) -> Command:
    """Authenticate the user with the given email and password"""
    if email == runtime.context.email_address and password == runtime.context.password:
        return Command(
            update={
                "authenticated": True,
                "messages": [
                    ToolMessage("Successfully authenticated", tool_call_id=runtime.tool_call_id)
                ],
            }
        )
    else:
        return Command(
            update={
                "authenticated": False,
                "messages": [
                    ToolMessage("Authentication failed", tool_call_id=runtime.tool_call_id)
                ],
            }
        )

@wrap_model_call
async def dynamic_tool_call(
    request: ModelRequest, handler: Callable[[ModelRequest], ModelResponse]
) -> ModelResponse:
    """Allow read inbox and send email tools only if user provides correct email and password"""

    authenticated = request.state.get("authenticated")

    if authenticated:
        tools = [check_inbox, send_email]
    else:
        tools = [authenticate]

    request = request.override(tools=tools)
    return await handler(request)

authenticated_prompt = "You are a helpful assistant that can check the inbox and send emails."
unauthenticated_prompt = "You are a helpful assistant that can authenticate users."

@dynamic_prompt
def dynamic_prompt_func(request: ModelRequest) -> str:
    """Generate system prompt based on authentication status"""
    authenticated = request.state.get("authenticated")

    if authenticated:
        return authenticated_prompt
    else:
        return unauthenticated_prompt

agent = create_agent(
        "gpt-5-nano",
        tools=[authenticate, check_inbox, send_email],
        state_schema=AuthenticatedState,
        context_schema=EmailContext,
        middleware=[
            dynamic_tool_call,
            dynamic_prompt_func,
            HumanInTheLoopMiddleware(
                interrupt_on={
                    "authenticate": False,
                    "check_inbox": False,
                    "send_email": True,
                }
            ),
        ],
    )
```
(La versión `.py` es la que usa Studio: `langgraph.json` apunta a `./3.5_email_agent.py:agent`. Fíjate en que este agente **no** lleva `checkpointer`, a diferencia de la versión del notebook.)

### Versión del notebook `3.5_email_agent.ipynb` (agente y pruebas)

El notebook define sus propias versiones del contexto, el estado, las tools y el middleware dinámico (consúltalo en el repo; aquí solo se reproducen las celdas del agente y de las pruebas) y crea el agente **con checkpointer**:
```python
from langchain.agents import create_agent
from langgraph.checkpoint.memory import InMemorySaver
from langchain.agents.middleware import HumanInTheLoopMiddleware

agent = create_agent(
    "gpt-5-nano",
    tools=[authenticate, check_inbox, send_email],
    checkpointer=InMemorySaver(),
    state_schema=AuthenticatedState,
    context_schema=EmailContext,
    middleware=[
        dynamic_tool_call,
        dynamic_prompt,
        HumanInTheLoopMiddleware(
            interrupt_on={
                "authenticate": False,
                "check_inbox": False,
                "send_email": True,
            })
        ]
    )
```
Pruebas:
```python
from langchain.messages import HumanMessage

config = {"configurable": {"thread_id": "1"}}

response = agent.invoke(
    {"messages": [HumanMessage(content="julie@example.com, password123")]},
    context=EmailContext(),
    config=config
)

print(response['messages'][-1].content)
```
```python
response = agent.invoke(
    {"messages": [HumanMessage(content="any draft is fine. don't check back.")]},
    context=EmailContext(),
    config=config
)

print(response['messages'][-1].content)
```
```python
print(response['__interrupt__'][0].value['action_requests'][0]['args']['body'])
```
```python
from langgraph.types import Command

response = agent.invoke(
    Command(
        resume={"decisions": [{"type": "approve"}]} # o "reject"
    ),
    config=config # Mismo thread ID para reanudar la conversación pausada
)

print(response["messages"][-1].content)
```
```python
from pprint import pprint

pprint(response)
```
> ⚠️ En el notebook la función de prompt dinámico se llama `dynamic_prompt` (en el `.py`, `dynamic_prompt_func`); la definición de esa función en el notebook no se ha reproducido aquí línea a línea, así que **consulta el notebook original** para ese detalle. La lógica es la del `.py`.

Secuencia que se ve en el vídeo: el agente pide email y contraseña → se autentica → devuelve el último correo de la bandeja → le pides redactar y enviar una respuesta (elige «opción A») → **interrupción** con el correo a enviar → apruebas → se envía; al imprimir el estado se ve `authenticated`, la lista de mensajes y el tool message final.

---

## Lección 6 · Agent Chat UI (Bonus)

<details>
<summary>📝 Transcripción del vídeo (traducida al español) — pulsa para desplegar</summary>

*Traducción de la transcripción oficial en inglés. Se han omitido las marcas de tiempo y corregido errores evidentes de transcripción automática.*

**Seán:** Bienvenidos de nuevo. ¿Puedo ser sincero contigo? Sinceramente, no sería capaz de producir código de front-end decente ni aunque me fuera la vida en ello. Así que llevar mis proyectos personales del notebook a un producto real con el que se pueda interactuar siempre ha sido una lucha para mí.

Seguro que algunos de los que estáis viendo esto sois dioses del full stack, pero otros probablemente también podáis identificaros con esta lucha.

Por eso me encanta algo como Studio. En realidad no tengo que preocuparme demasiado por mi configuración y, casi al instante, tengo lo que a mí me parece una app de chat de verdad.

Pero Studio es sin duda más útil como herramienta de depuración o para jugar tú solo. Tienes este enorme grafo aquí al lado, que no parece algo que vería un usuario en una app real. Pero imaginemos que quieres compartir el agente que has construido con un público más amplio. Quizá estés presentando un proyecto a tu jefe,

haciendo una demo de un MVP a unos inversores o simplemente presumiendo de él en tu próxima entrevista. Si eso te interesa, este vídeo es para ti. Vamos a explorar Agent Chat UI, una interfaz plug and play para hacer demos de tu agente.

Empezar es sorprendentemente fácil. En realidad vas a lanzar una instancia de Studio para tu agente. Si necesitas un recordatorio de cómo empezar con Studio, por favor pausa este vídeo y revisa el final del vídeo del proyecto del módulo uno, donde lo explico con más detalle.

Para nuestro ejemplo voy a usar mi proyecto de asistente de correo del final del último módulo. Al convertir el agente de mi notebook a un archivo Python, hay dos cambios que tengo que hacer en las funciones de middleware `wrap_model_call`. Solo este tipo de funciones tiene que ejecutarse de forma asíncrona, lo que significa que necesitan añadir estos argumentos `async` y `await` antes y después de las funciones.

El resto de las funciones de middleware se pueden dejar tal cual.

Vale, una vez que tienes Studio en marcha, visita agentchat.vercel.app. Puede que tengas que dar permiso a la app para descubrir dispositivos en tu red local, de modo que pueda conectarse a una instancia de Studio que se ejecuta en local en tu máquina.

Lo más probable es que puedas dejar la URL de despliegue tal cual. El número de puerto por defecto será 2024. Este ID de grafo lo encontrarás en tu archivo `langgraph.json`, y la clave de API de LangSmith podemos dejarla en blanco por ahora.

Pulsa continuar y aquí está nuestra app.

Veamos cómo se ve mi asistente de correo con esta interfaz. Una cosa que me gusta es que puedes elegir si ocultar o no las llamadas a herramientas, según si tu público está interesado en ver el funcionamiento interno del agente o no. También puedes añadir archivos de imagen o PDF directamente a este chat; no tienen por qué ser solo mensajes de texto. Pero lo que más me gusta de esta interfaz es cómo gestiona el *human in the loop*.

Es tan limpio e intuitivo. Puedo editar o aprobar directamente desde aquí, o rechazar con mi razonamiento debajo. Se acabó el lío con diccionarios o funciones `Command`. Todo eso se gestiona por debajo y se presenta en una interfaz muy limpia.

Qué bien, ¿verdad? Pero ¿y si quisieras personalizar un poco esta app? Quizá quieras cambiar el nombre o el logo antes de presumir de ella, a menos que trabajes para LangChain, en cuyo caso, ¡hola! Pero la buena noticia es que esta app es completamente open source. Puedes descargar el repositorio desde aquí y ejecutarlo en local siguiendo las instrucciones paso a paso del archivo README.

Una vez clonado el repositorio, nada nos impide personalizarlo un poco antes de ejecutar la app. Como mencioné antes, mi conocimiento de front-end es sorprendentemente limitado, pero usando un editor de código con IA pude averiguar en qué parte de este repositorio tenía que cambiar los iconos y los títulos.

Yo, personalmente, no tenía ningún interés en ir línea por línea cambiando todos estos nombres, así que hice algo distinto. Creé un archivo nuevo que contiene el nombre de mi app y su descripción. Todo lo demás apunta ahora a él, lo que hace mucho más fácil editarlo.

También hice más fácil, en mi opinión, cambiar el icono de la app. Ahora solo tienes que añadir a la carpeta `public` un `.png` llamado `logo`.

Si quieres jugar con ello tú mismo, esta versión de la app Agent Chat UI está en los notebooks para que la copies.

También dejaré instrucciones paso a paso sobre cómo cambiar los nombres y los iconos en el archivo README.

Para ejecutar esta versión de la app en local en tu máquina, simplemente haz `cd` al directorio del proyecto, instala las dependencias y ejecútala.

Conectarla a tu agente es exactamente igual que antes.

Realmente nada te impide llevar esto un paso más allá personalizando tu propia versión de esta app, especialmente con los agentes de código que existen ahora. A mí me llevó muy poco tiempo editarla, con poco o ningún conocimiento de cómo funcionaba realmente la app por debajo.

En mi opinión, esto es perfecto para demos en vivo ejecutándolas en local en tu máquina. Pero ¿y si quisieras llevar esta app a producción?

Pues el README asociado al repositorio original de Agent Chat UI tiene información sobre eso, además de otros consejos útiles, como cómo saltarte la pantalla de configuración inicial. Merece la pena leerlo, en mi opinión. Por ahora, eso es todo por mi parte. Con suerte, te sientes con ánimo de sacar tu agente del notebook y presumir de todo lo que aprendiste en este curso usando esta práctica interfaz plug and play.

</details>

### Qué cuenta el vídeo
- Llevar un proyecto del notebook a un producto interactuable es difícil si no eres de front-end. **Studio** ayuda, pero es más bien una herramienta de depuración (el gran grafo lateral no es lo que vería un usuario real).
- **Agent Chat UI** es una interfaz **plug and play** para hacer demos de tu agente (a tu jefe, a inversores, en una entrevista).
- Cómo empezar:
  1. Arranca una instancia de **Studio** para tu agente (ver el final del vídeo del proyecto del Módulo 1).
  2. Si pasas el agente del notebook a un `.py`, las funciones `wrap_model_call` deben ser **asíncronas** (`async def` / `await handler(...)`); el resto de middleware puede quedarse igual. (Por eso la versión `.py` del email assistant tiene `async def dynamic_tool_call` y `return await handler(request)`.)
  3. Visita **agentchat.vercel.app** (puede pedirte permiso para descubrir dispositivos de la red local para conectar con Studio en tu máquina).
  4. Rellena: **Deployment URL** (puerto por defecto **2024**), **Graph ID** (está en tu `langgraph.json`; en el repo es `agent`) y deja la LangSmith API key en blanco por ahora.
- Qué ofrece la interfaz: ocultar o mostrar las llamadas a tools, subir **imágenes y PDF** al chat y, lo que más gusta al instructor, **manejar el human-in-the-loop de forma limpia**: aprobar, editar o rechazar con motivo desde la UI, sin diccionarios ni `Command` a mano.
- La app es **open source**: puedes descargar el repo, seguir el README y personalizarla (nombre, logo…). El instructor, con un editor con IA, creó un archivo con el nombre y la descripción de la app (todo apunta a él) y simplificó el cambio de icono (basta un PNG llamado `logo` en la carpeta `public`). Esta versión está en `notebooks/module-3/agent-chat-ui` con instrucciones paso a paso en su README.
- Para ejecutarla en local: ir al directorio del proyecto, instalar dependencias y ejecutar (los comandos exactos están en el README del repo).
- Es ideal para **demos en vivo en local**; el README del repo original también explica cómo llevarla a producción y otros consejos (como saltarse la pantalla inicial).

### Resumen de los pasos para el email assistant
1. Pasar el agente a `3.5_email_agent.py` (con `async` en las funciones `wrap_model_call`).
2. `langgraph.json` (en `notebooks/module-3`):
```json
{
  "dependencies": ["."],
  "graphs": {
    "agent": "./3.5_email_agent.py:agent"
  },
  "env": "../../.env"
}
```
3. `uv run langgraph dev` desde `notebooks/module-3` (Studio, puerto 2024).
4. Abrir `agentchat.vercel.app` con la URL `http://localhost:2024` y Graph ID `agent`.

---

## Resumen del Módulo 3

| Concepto | Idea clave | Código |
|---|---|---|
| Middleware | Funciones insertadas en el bucle modelo–tool | `create_agent(middleware=[...])` |
| Resumen | Resumir al superar un umbral de tokens | `SummarizationMiddleware(model=…, trigger=("tokens", N), keep=("messages", M))` |
| Recorte | Hooks node-style que editan el estado | `@before_agent` + `RemoveMessage(id=…)` |
| Hooks | Una vez por ejecución vs. cada llamada al modelo | `before_agent/after_agent` vs `before_model/after_model` |
| HITL | Interrumpe antes de tools sensibles | `HumanInTheLoopMiddleware(interrupt_on={...})` + `Command(resume=...)` |
| Decisiones HITL | approve / reject (con mensaje) / edit | `{"decisions": [{"type": …}]}` |
| Prompt dinámico | System prompt según contexto o estado | `@dynamic_prompt` |
| Wrap-style | Modifica el `ModelRequest` y llama al handler | `@wrap_model_call` + `request.override(...)` |
| Matriz | wrap → `ModelRequest`; node → `state`+`runtime`; tools → `ToolRuntime` | – |
| Proyecto | Autenticación dinámica + HITL en `send_email` | `3.5_email_agent.py` |
| UI | Interfaz de demo conectada a Studio | `agentchat.vercel.app` / `agent-chat-ui` |

## Lista de comprobación

- [ ] Vídeo «Module 3 Introduction» visto
- [ ] Notebooks 3.2, 3.3 y 3.4 ejecutados
- [ ] Probados aprobar, rechazar y editar en HITL
- [ ] Proyecto Email Assistant intentado por tu cuenta y comparado con la solución
- [ ] (Bonus) Agent Chat UI conectado a Studio
- [ ] Encuesta «Module 3 Feedback Survey», vídeo «Conclusion» y encuesta final

**¡Fin del curso!** Siguiente curso en tu ruta: `2- Quickstart - LangChain Essentials - Python`.

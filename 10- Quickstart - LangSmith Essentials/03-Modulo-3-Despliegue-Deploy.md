# Módulo 3 · Despliegue (etapa Deploy)

> **Curso:** Quickstart: LangSmith Essentials (LangChain Academy)
> **Fuentes:** lecciones oficiales del curso (páginas alojadas en `langchain-ai.github.io/lca-lessons/langsmith-essentials/`, incrustadas en la plataforma) y repositorio `langchain-ai/lca-langsmith-essentials`. Página del curso: https://academy.langchain.com/courses/take/quickstart-langsmith-essentials
> **Nota de fidelidad:** este curso se imparte con **lecciones en texto** (cada una con un vídeo de Descript al lado). **No hay archivo de transcripciones** ni transcripción accesible de los vídeos; por eso aquí se traduce la **versión en texto** de cada lección, que es lo que el curso publica. Los bloques de código, comandos y prompts van **sin modificar**; los comentarios del código y las salidas de ejemplo se dejan en inglés. Las capturas de pantalla no se incluyen (se indica con una nota en cursiva).

## Introducción

Visita guiada (no laboratorio) a los despliegues: por qué `langgraph dev` no basta en producción y qué cambian `langgraph up` y `langgraph deploy`. El despliegue en la nube requiere un plan LangSmith Plus, así que el curso no lo exige.

**Ideas clave**
- `dev` (un proceso, estado en memoria), `up` (Agent Server en Docker con Postgres y Redis), `deploy` (alojado por LangSmith, plan Plus).
- El agente no cambia entre los tres; todos leen `langgraph.json`.
- Un despliegue crea su propio proyecto de trazado y registra revisiones; la pestaña Monitoring es de infraestructura.

---

## Despliegues (Deployments)

> En la página original hay un vídeo y una versión en texto; aquí se traduce la versión en texto.

### Paso a producción

Al final del Módulo 2, todo ejemplo de nuestro dataset que antes puntuaba 0 puntuaba 1.

Todos los ejemplos de ese dataset se crearon como consecuencia de un bug que ya habíamos encontrado. Pero una vez lanzas, dejas de elegir las entradas. Así que la pregunta es: **¿cómo encuentras los fallos que no predijiste?**

**Esta lección es una visita guiada, no un laboratorio.** Desplegar en la nube requiere un plan LangSmith Plus, y el proyecto de este curso está hecho para correr en el plan gratuito. Así que repasaremos qué es un despliegue y cómo se ve en LangSmith. Nada de los módulos siguientes depende de tener uno.

### ¿Por qué no simplemente `langgraph dev`?

Ya hemos estado ejecutando este agente en un servidor. `langgraph dev` nos dio una API y Studio encima, y eso bastó para reproducir el bug, interrumpir una ejecución y bifurcar un checkpoint.

Eso funciona bien para un desarrollador, pero el tráfico de clientes reales lo rompe de dos maneras.

**El estado tiene que sobrevivir.** `langgraph dev` mantiene los checkpoints en memoria y los serializa (pickle) en una carpeta local. Un despliegue los escribe en Postgres, de modo que un cliente pueda revisitar sus pedidos de sesiones anteriores.

**Las ejecuciones tienen que sobrevivir a las peticiones.** En el servidor de desarrollo, una ejecución está atada a la petición que la inició. Un despliegue pone las ejecuciones en una cola de la que tiran workers separados, así que una ejecución sobrevive a la desconexión de un cliente y se retoma si su contenedor desaparece.

### Tres comandos, un agente sin cambios

La CLI `langgraph` te da el mismo agente en tres niveles distintos de infraestructura.

| Comando | Qué ejecuta | Qué necesitas |
| --- | --- | --- |
| `langgraph dev` | Un proceso de Python. Recarga en caliente, estado en memoria | Nada más que el repo |
| `langgraph up` | El Agent Server completo en Docker: API, workers, Postgres, Redis | Docker en ejecución en local |
| `langgraph deploy` | El mismo contenedor, alojado y gestionado por LangSmith | Un plan Plus o superior |

`langgraph dev` es el que hemos estado ejecutando. Es un único proceso de Python con recarga en caliente y estado en memoria, y no necesita nada más que el repo.

`langgraph up` ejecuta en local el Agent Server completo, en Docker. Está construido como una pila: el servidor de API, los workers que tiran de la cola, Postgres para los checkpoints y Redis llevando la cola. Mata el contenedor de la API, reinícialo y el thread sigue ahí.

`langgraph deploy` ejecuta ese mismo contenedor alojado y gestionado por LangSmith. Archiva tu código, construye la imagen y te entrega una URL.

```
cd lca-langsmith-essentials/langgraph-agent
uv run langgraph deploy --name langslice-deployment
```

El agente en sí no cambia entre los tres. Las nueve herramientas, el prompt de sistema y la llamada a `create_agent` son idénticos, y los tres leen el mismo `langgraph.json` que tenemos desde la primerísima ejecución:

```
{
  "dependencies": ["."],
  "graphs": {
    "pizza_agent": "./agent.py:pizza_agent"
  },
  "env": "../.env",
  "http": {
    "app": "./ui/app.py:app"
  }
}
```

**Esto es una porción pequeña de los despliegues.** Un Agent Server de producción también gestiona el *double texting*, aprobaciones human-in-the-loop, ejecución de herramientas en sandbox, ejecución duradera, autenticación personalizada y escalado horizontal. Echa un vistazo al [curso LangSmith Deployments](https://academy.langchain.com/courses/langsmith-deployment) de LangChain Academy para profundizar.

**Pregunta:** Tu agente funciona con langgraph dev, pero un pedido de larga duración se abandona cada vez que el cliente se desconecta, y los threads desaparecen al reiniciar. ¿Qué comando es el paso más pequeño que arregla ambas cosas, sin un plan de pago?

**A)** langgraph deploy, ya que el estado duradero y las ejecuciones en cola solo existen en un despliegue alojado

**B)** langgraph up, que ejecuta en local el mismo Agent Server con Postgres y una cola de ejecuciones

**C)** langgraph build, que empaqueta el agente y sus dependencias en una imagen de Docker

**D)** Ninguno, ya que ambos síntomas vienen del código del agente y no del servidor

**Respuesta: B** ✅

Ambos síntomas vienen de lo que langgraph dev deja fuera: el estado en un proceso en vez de en una base de datos, y las ejecuciones atadas a la petición que las inició. langgraph up levanta en tu propia máquina el mismo Agent Server que ejecuta un despliegue, con Postgres y una cola. langgraph build solo produce la imagen sin ejecutar nada, y desplegar arregla ambas cosas pero además pide un plan Plus.

### Cómo se ve en LangSmith

Esto es lo que verías tras desplegar.

#### El formulario de creación

Se apunta LangSmith a un repo de GitHub y una rama, más la ruta a `langgraph.json`. Luego pegas las variables de entorno que necesita el agente, que en nuestro caso es solo `OPENAI_API_KEY`.

#### Un proyecto de trazado, creado por ti

Lleva el nombre del despliegue. El plano de control (control plane) configura el trazado él mismo, así que `LANGSMITH_PROJECT` en `.env` no influye aquí.

**Desplegando desde la CLI**, verías que se salta esa variable por ser reservada:

```
Skipping reserved env var: LANGSMITH_API_KEY
Skipping reserved env var: LANGSMITH_PROJECT
```

#### Revisiones

Cada build queda registrada, con logs de build y logs del servidor. Conecta el despliegue a GitHub, activa las actualizaciones automáticas y cada push a la rama crea una revisión. Lanzar una corrección se convierte en un único `git push`.

#### Studio y la pestaña Monitoring

Studio se abre sobre el despliegue: la misma interfaz en la que depuramos, apuntando al contenedor alojado en vez de a `localhost`.

La pestaña Monitoring trata de infraestructura: contenedores, réplicas, profundidad de la cola, códigos de respuesta. Responde a *¿está sano el servidor?* El proyecto de trazado es donde aparece el comportamiento del agente.

### El proyecto en el que nos quedamos

Como no vamos a desplegar, todo a partir de aquí sigue llegando a **`langslice-pizza-agent`**, el proyecto que hemos usado desde el principio.

### Resumen

* Esa comparación en verde solo demuestra que el agente maneja fallos que ya conocíamos. Desplegar es donde dejas de elegir las entradas.
* Un despliegue mejora `langgraph dev` de dos maneras: **los checkpoints van a una base de datos** y **las ejecuciones en cola sobreviven a la petición** que las inició.
* **Tres comandos dan tres niveles de infraestructura con un agente sin cambios.** `dev`, `up` y `deploy`, todos dirigidos por el mismo `langgraph.json`.
* Un despliegue **crea su propio proyecto de trazado** y te da **revisiones**, de modo que lanzar una corrección es un `git push`.
* La **pestaña Monitoring muestra la salud de la infraestructura**, y el **proyecto de trazado muestra el comportamiento del agente**.

### Referencias

* [Inicio rápido de despliegue](https://docs.langchain.com/langsmith/deployment-quickstart)
* [Desarrollo y pruebas locales: `dev` vs `up`](https://docs.langchain.com/langsmith/local-dev-testing)
* [Referencia de configuración de `langgraph.json`](https://docs.langchain.com/langsmith/cli#configuration-file)
* [Crear un despliegue](https://docs.langchain.com/langsmith/deploy-to-cloud)
* [Desplegar con el plano de control: el proyecto de trazado autocreado](https://docs.langchain.com/langsmith/deploy-with-control-plane)
* [Revisiones de despliegue](https://docs.langchain.com/langsmith/deployment-revisions)
* [Monitorizar un despliegue](https://docs.langchain.com/langsmith/monitor-deployment)
* [Agent Server: persistencia y cola de tareas](https://docs.langchain.com/langsmith/agent-server)
* [Deploying Agents (LangChain Academy)](https://academy.langchain.com/courses/langsmith-deployment)

### Siguiente

El Módulo 4 abre la etapa **Monitor**. Llega un nuevo lote de tráfico a `langslice-pizza-agent`, todas las trazas tienen éxito, nada da error y aun así los clientes están descontentos. Construiremos los evaluadores online, las automatizaciones y las colas de anotación que encuentran un fallo para el que nadie escribió un test.

---

## Código fuente del repositorio

<details>
<summary><code>langgraph-agent/langgraph.json</code></summary>

**`langgraph-agent/langgraph.json`**

```json
{
  "dependencies": [
    "."
  ],
  "graphs": {
    "pizza_agent": "./agent.py:pizza_agent"
  },
  "env": "../.env",
  "http": {
    "app": "./ui/app.py:app"
  }
}
```

</details>

---

## Checklist

- [ ] `dev` (un proceso, estado en memoria), `up` (Agent Server en Docker con Postgres y Redis), `deploy` (alojado por LangSmith, plan Plus).
- [ ] El agente no cambia entre los tres; todos leen `langgraph.json`.
- [ ] Un despliegue crea su propio proyecto de trazado y registra revisiones; la pestaña Monitoring es de infraestructura.


## Siguiente

Módulo 4 · Monitorización (etapa Monitor).

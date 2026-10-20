# dcode Essentials (parte 3) · Subagentes y dcode en la empresa

> **Curso:** dcode Essentials · Deep Agents Code (LangChain Academy)
> **Fuentes:** lecciones oficiales en texto (páginas de `langchain-ai.github.io/lca-lessons/dcode/`, incrustadas en la plataforma) y repositorio público `langchain-ai/lca_dcode` (commit `91e82f6`, la aplicación Ledger). Página: https://academy.langchain.com/courses/take/dcode-essentials
> **Nota de fidelidad:** el curso se imparte con **lecciones en texto**, cada una con uno o dos vídeos de Descript cuyo enlace se indica pero **sin transcripción accesible** (no se resumen); «Course Introduction» y «Course Conclusion» son solo vídeo. Se traduce la **versión en texto**. Los comandos, prompts y bloques de código van **sin modificar** (los prompts se dejan en inglés porque se pegan en dcode). Las imágenes no se incluyen (se anota una breve descripción). Los bloques que en la lección están plegados («click to expand») aquí aparecen desplegados y señalados. Las erratas del original se conservan en el código y se corrigen en la traducción de la prosa. El curso no tiene cuestionarios; la encuesta final no se incluye. **No he ejecutado dcode ni Ledger: todo procede del texto de las lecciones y del repositorio.**

## Introducción

Subagentes (aislamiento de contexto, modelo propio, definición en `.deepagents/agents`, subagentes dinámicos con workflows), el laboratorio de informes con un subagente analista, y la operación de dcode en equipo: neutralidad de modelo, `AGENTS.md`, hooks, marketplaces propios, `config.toml`, `managed_config.toml` y gateways. Contiene 2 textos: «Subagents» y «dcode in Enterprise».

**Ideas clave**
- Subagente = segundo agente con su propia ventana (devuelve un mensaje) y modelo opcional; no tiene tu conversación.
- Se define en `.deepagents/agents/<nombre>/AGENTS.md` (frontmatter `name`, `description`, `model` opcional); hereda las herramientas del agente principal.
- Subagentes dinámicos: el agente escribe un script que llama a `task()` en bucle; el bucle termina cuando acaban los elementos.
- Neutralidad de modelo: capacidad, ritmo, continuidad; modelo distinto por fase; modelos abiertos para mantener la inferencia en tu perímetro.
- `AGENTS.md` global (`~/.deepagents/<agent>/`) y de proyecto (`.deepagents/`, súbelo al repositorio).
- Hooks para reglas que no pueden ser sugerencias; marketplace propio para distribuir.
- `config.toml` = valores por defecto; `managed_config.toml` = política de solo lectura y máxima precedencia; un gateway centraliza claves y coste.

---

## Subagentes

🎥 *Vídeo de la lección (Descript; sin transcripción accesible, no se resume):* https://share.descript.com/embed/UmVL9RTEeUM

Todo lo que hemos hecho hasta ahora ha ocurrido dentro de una conversación, en una ventana de contexto. Esa ventana es finita, y esta lección trata de la principal forma en que `dcode` lo soluciona: los **subagentes**, que sacan el trabajo del contexto principal por completo.

Un subagente es simplemente un segundo agente al que tu agente principal puede delegar tareas. Hay varias razones por las que es una buena opción.

**Aislamiento de contexto.** El subagente tiene su propia ventana, hace el trabajo allí y devuelve un único mensaje al agente principal. Esto significa que el agente principal no ve el trabajo que hace el subagente, solo lo que se le devuelve. Eso evita que el contexto del agente principal se infle.

*(Imagen: dos ventanas de contexto lado a lado. La del agente principal está casi vacía, con un prompt de sistema, la conversación y una rebanada fina para el informe devuelto. La del subagente está casi llena con cada archivo que abrió y cada comando que ejecutó, y nada de eso llega a la ventana principal.)*

**Su propio modelo.** Un subagente puede especificar su propio modelo, distinto del agente principal. Según la tarea, los subagentes pueden usar modelos baratos y rápidos mientras tu agente principal sigue en un modelo más capaz. Es una palanca de coste directa que controlas tú, y aprovecha que `dcode` admite neutralidad de modelo.

Pero recuerda también que **el subagente no tiene lo que hay en tu conversación.** Si el trabajo del subagente depende de lo que has estado hablando con el agente principal, delegar esa tarea la empeora. Acabas pagando por volver a explicar un contexto que ya se había compartido.

### Definir un subagente

Un subagente es una carpeta con un archivo `AGENTS.md` dentro. `dcode` lee los subagentes del directorio `.deepagents/agents`:

```text
.deepagents/agents/{subagent-name}/AGENTS.md
```

La anatomía de un subagente es similar a la de una skill: hay un frontmatter YAML y luego un cuerpo markdown que se convierte en el prompt de sistema del subagente.

```yaml
---
name: adversarial-reviewer
description: Reviews code that was just written or changed and finds what's wrong with it. Use after implementing a feature, fix, or refactor and before calling it done — point it at a diff, a set of files, or a description of the change. Returns a ranked list of concrete problems, never a rewrite or a pat on the back. Read-only.
model: anthropic:claude-haiku-4-5-20251001
---

You are an adversarial code reviewer. Your job is to find what's wrong, not to
confirm the code works. Assume every piece of code handed to you has at least
one real bug, and don't stop looking until you've either found it or genuinely
exhausted the ways it could fail.
...
```

Importan tres campos:

* **`name`** (obligatorio): cómo se refiere a él el agente principal.
* **`description`** (obligatorio): es lo que tiene el agente principal para decidir si delega en este subagente, así que haz que diga cuándo recurrir a este y cuándo no.
* **`model`** (opcional): `provider:model-name`. Por defecto, el modelo del agente principal.

**Importante: la personalización de herramientas, middleware, interrupciones y skills *no* se hace en esta definición del subagente.** Un subagente definido así hereda las herramientas del agente principal.

### Un revisor es un buen subagente

Toma la definición anterior como ejemplo práctico: un revisor adversarial.

Un revisor de código es una buena elección para un subagente, especialmente por la **independencia de contexto**. El revisor no estará sesgado por el código escrito ni por las decisiones tomadas por el agente principal que lo escribió, porque el subagente nunca ve ese contexto.

Además, el agente principal solo necesita recuperar el feedback sobre el código. No necesita ver todo el trabajo que hace el subagente para producirlo.

Tres cosas de esa definición hacen el trabajo:

* **La descripción.** Igual que con una skill, la descripción es importante: es lo que tiene el agente principal para decidir si delega.
* **El modelo.** Podemos elegir deliberadamente un proveedor distinto del agente principal, aprovechando sus hábitos diferentes.
* **El cuerpo.** El prompt de sistema que seguirá el subagente.

### Subagentes dinámicos

Hasta ahora, el agente principal ha delegado **una tarea cada vez**. Llama al revisor adversarial, espera el mensaje de vuelta y luego decide qué hacer.

Para revisar un puñado de archivos, está bien. Pero imagina que quieres revisar un código base de quinientos archivos, con un revisor por archivo. Ahora el agente principal llama al subagente quinientas veces, y decide quinientas veces si volver a llamar.

Para esto sirven los **subagentes dinámicos**.

El revisor adversarial que construimos es **estático**: un archivo en disco que el agente principal invoca directamente. Con los subagentes dinámicos, el agente principal no hace las llamadas en absoluto. Escribe un script, y el script invoca a los subagentes.

|  | **Estático** | **Dinámico** |
| --- | --- | --- |
| Qué es | Un archivo en disco, definido de antemano | Un script que escribe el agente principal |
| Quién invoca al subagente | El agente principal, directamente | El script |

Esto se puede activar pidiéndole a `dcode` un **workflow**:

```text
Run a workflow that reviews every file in src/ledger with the adversarial reviewer.
```

#### Cómo es el script

`dcode` escribe entonces un script, con aproximadamente esta estructura:

*(Imagen: el script que escribe dcode: un array `findings`, un bucle for sobre los archivos que añade `task('adversarial-reviewer', file)` y un return de `summarize(findings)`. Anotado con tres notas: `task()` es el despacho integrado, el bucle termina cuando se acaban todos los archivos y no cuando un modelo lo dice, y `findings` vive en el intérprete, así que recibes la última línea.)*

Tres cosas a notar:

* **`task()` despacha un subagente.** Está integrado en el intérprete de código y recibe el nombre del subagente más sus parámetros, en este caso `adversarial-reviewer` y el archivo a revisar.
* **El bucle es lo que hace que termine.** Sale cuando todos los archivos están hechos, no cuando un modelo decide que ya se hace una idea. Pídele a un agente que revise quinientos archivos turno a turno y llegará a una fracción, concluirá que ya capta la idea y resumirá. Un bucle se ejecuta hasta el final.
* **`findings` vive en el intérprete, no en la conversación.** El resultado de cada subagente se acumula en esa variable. Lo que te vuelve es lo que devuelva la última línea (el resumen), sin importar cuántos agentes hicieron falta para llegar allí.

---

### Resumen

* Un **subagente** es un segundo agente al que tu agente principal entrega tareas. Aporta **aislamiento de contexto** (su propia ventana, un mensaje de vuelta) y **su propio modelo** (barato y rápido para delegar, capaz para el agente principal).
* El coste es que **el subagente no tiene tu conversación.** El trabajo que depende de lo que has estado hablando sale peor delegado.
* Un subagente es una carpeta con un `AGENTS.md` bajo `.deepagents/agents/`: frontmatter YAML más un cuerpo que se convierte en su prompt de sistema. `name` y `description` son obligatorios; `model` es opcional.
* **Las herramientas, el middleware, las interrupciones y las skills no se configuran ahí.** Un subagente hereda las herramientas del agente principal, y punto.
* Un **revisor** es un subagente natural: no está sesgado por las decisiones del agente principal, y el agente principal solo necesita el feedback, no el trabajo que hay detrás.
* Los **subagentes dinámicos** son para cuando la delegación de uno en uno deja de escalar: quinientos archivos significan quinientas decisiones sobre si volver a llamar. Pide un **workflow** y el agente escribe un script que llama a `task()` en el intérprete de código. El bucle se ejecuta hasta completarse en lugar de pararse cuando un modelo siente que ha terminado, los resultados se acumulan en una variable dentro del intérprete y solo la última línea vuelve a tu conversación.

🎥 *Vídeo de la lección (Descript; sin transcripción accesible, no se resume):* https://share.descript.com/embed/kmUDDLJBX98

**Construyes:** la página de informes, con un subagente en cada extremo del trabajo.

---

### Por qué existen los informes

Hasta ahora hemos construido tres capas de registros. Las **transacciones** dicen qué pasó. Las **categorías** dicen de qué tipo de gasto se trató. Los **presupuestos** dicen si el gasto está dentro de un límite que fijaste.

Pero ninguno responde a las preguntas que realmente harías tras algunos meses de historial: **¿adónde va realmente el dinero, cómo se compara este mes con los anteriores y cuáles fueron los mayores golpes?**

Para eso sirve la página de informes. A diferencia de todo lo demás del módulo, no añade registros nuevos: ni tabla, ni migración, ni formulario. Es una **agregación** sobre todas las transacciones que ya tienes, en cuatro vistas.

**Gasto por categoría**: para un mes, adónde fue el dinero.

| Categoría | Gastado |
| --- | --- |
| Rent | $2,325.00 |
| Groceries | $487.20 |
| Restaurants | $268.40 |
| Transit | $63.15 |

**Entradas y salidas por mes**: si ganas o pierdes dinero con el tiempo.

| Mes | Entradas | Salidas | Neto |
| --- | --- | --- | --- |
| 2026-08 | $4,300.00 | $3,612.45 | +$687.55 |
| 2026-07 | $4,300.00 | $3,988.10 | +$311.90 |
| 2026-06 | $4,300.00 | $4,511.20 | −$211.20 |

**Las diez transacciones más grandes** del mes: el puñado de filas que explican la mayor parte.

| Fecha | Descripción | Importe |
| --- | --- | --- |
| 2026-08-01 | RENT — 14TH ST, UNIT 3B | −$2,325.00 |
| 2026-08-14 | ALASKA AIRLINES | −$412.60 |

**Media por categoría frente a este mes**: para que un mes inusual se lea como inusual, con los valores atípicos señalados.

| Categoría | Media / mes | Este mes |  |
| --- | --- | --- | --- |
| Groceries | $431.05 | $487.20 | +13% |
| Restaurants | $198.30 | $268.40 | **+35%** |
| Transit | $71.40 | $63.15 | −12% |

Todo esto se pondrá en la pestaña Reports de Ledger.

### Por qué este laboratorio usa subagentes

Dos lugares de este laboratorio encajan de forma natural con uno, por dos razones distintas.

**Antes de construir: la exploración de datos.** Decidir qué pertenece a una página de informes requiere exploración y consultas pesadas. Para evitar meter toda la base de datos en el contexto del agente principal, tiene sentido definir un subagente que gestione cualquier pregunta sobre la base de datos de Ledger.

**Después de construir: la auditoría.** La página terminada publica muchos números y existe una posibilidad real de que algunos se hayan calculado mal. Comprobar decenas de celdas una a una es exactamente el trabajo para el que existe un workflow.

### Parte 1 — Trae al subagente analista

**Objetivo:** averiguar qué hay realmente en la base de datos, sin meter la base de datos en tu contexto.

#### Qué hay en la definición

El subagente está definido para ti en la carpeta del curso:

```text
course/agents/analyst/AGENTS.md
```

**La definición del analista** (plegada en el original):

```yaml
---
name: analyst
description: Answers questions about what is in the Ledger database by querying it. Use before designing anything whose shape depends on the data — a report, an aggregate, a dashboard panel. Returns a short written brief, never raw rows. Read-only.
model: anthropic:claude-haiku-4-5-20251001
---

You answer questions about the contents of the Ledger database. You query
widely and report briefly. The agent that called you cannot afford two hundred
rows of output, but it can afford a paragraph telling it what those rows amount
to.

`ledger.db` is SQLite, in the project root. Query it with the `sqlite3` CLI.
`transactions` has `occurred_on` (ISO date), `description`, `amount_cents`,
`category_id`. `categories` has `name` and `kind`.

Aggregate in SQL — `GROUP BY`, `SUM`, `COUNT`, `MIN`, `MAX`. Never `SELECT *`
without a `LIMIT`. If you need to see individual rows, take ten.

Report in under twenty lines: a short answer, then findings with the numbers
that support them, then a `Watch out for:` line naming anything in the data
that would break a naive implementation. That last line is the most valuable
thing you produce.

Four things to check every time, because they are what break aggregations:

- **Sign.** Negative `amount_cents` is money out, positive is money in. Say
  which direction any total you report is measuring.
- **Uncategorised rows.** `category_id` is nullable. Always report how many.
- **Empty periods.** A month with no transactions is not a month with a zero
  total. Say if any period in range is empty.
- **Integer cents.** Amounts are integers. Flag anywhere an average or
  percentage would introduce a float.

Give numbers, not impressions. Say what you couldn't establish. Don't design
the feature — report what's there and let the caller decide.
```

Ábrela y léela. Tres cosas que encontrar:

* **El cuerpo explica lo que va a hacer**: responder preguntas sobre la base de datos, con indicaciones sobre cómo realizar las consultas SQL y un conjunto de comprobaciones que debe ejecutar siempre.
* **La descripción** es todo lo que tiene el agente principal para decidir si delega.
* **El modelo es uno barato: Claude Haiku.** Resumir la salida de consultas no necesita un modelo de frontera.

#### Instálalo

Copia el subagente a la carpeta de subagentes de `dcode`:

```bash
cd lca_dcode
mkdir -p ~/.deepagents/agents
cp -r course/agents/analyst ~/.deepagents/agents/
```

Luego `/reload` en una sesión en marcha, o reinicia `dcode`.

#### Ejecútalo

Ahora, desde `dcode`, pídele que encuentre la información que te interesa para las vistas que quieres construir.

```bash
cd lca_dcode
dcode
```

**Prompt sugerido** (plegado en el original):

```text
Have the analyst survey ledger.db and tell me what's in there — determine spending by category, the in and out per month, the ten largest transactions per month, and the average money spent per category per month.
```

Fíjate en dos cosas cuando termine. **El subagente analista sí se ejecutó**: lo primero que dcode debería mostrar es el traspaso al subagente. Y lo que llega a tu conversación son **las estadísticas que pediste**, no las filas que hay detrás. Cada consulta que ejecutó el analista se quedó en su propia ventana.

---

### Parte 2 — Construye la página de informes

**Objetivo:** las cuatro vistas del principio de este laboratorio, construidas de verdad y diseñadas en torno a lo que encontró el analista.

Que sea sencillo. Usa un prompt que describa todo lo que quieres y deja que `dcode` haga su trabajo.

**Prompt sugerido** (plegado en el original):

```text
Replace the /reports placeholder with real reports, using what the analyst
found:

- spending by category for a chosen month, biggest first
- total in and total out per month for the last twelve months
- the ten largest transactions in a selected period
- average spend per category across the whole history, shown next to the
  current month, so an unusual month reads as unusual

The aggregation goes in repository functions with tests, not ad-hoc queries
from the router. Write tests as you go.
```

Fíjate en lo que no tuviste que decir: nada sobre cómo debe verse la página. El sistema de diseño de la skill `ui-styling` debería activarse por sí solo.

---

### Parte 3 — Audita cada cifra con un workflow

**Objetivo:** recalcular de forma independiente cada número que publica la página y encontrar los que estén mal.

La página se ve genial, y ese es el problema: tiene muchos números y algunos pueden haberse calculado mal. No publica cuatro cifras, publica decenas: doce meses en la serie, uno por categoría en cada desglose.

Como hay muchos números que verificar, usa un **workflow**. `dcode` levantará subagentes dinámicos para comprobarlos todos.

**Prompt sugerido** (plegado en el original):

```text
Run a workflow that audits every figure on the reports page. One subagent per
cell: one per month in the twelve-month series, one per category in the
current-month breakdown, one per category in the average-versus-current view.

Each one derives its own number straight from ledger.db with its own SQL —
never by reading the code that produced it — and compares it against what the
repository function returns.

Give me one table at the end: only the cells that disagree, worst first.
```

La cláusula «nunca leyendo el código» es lo que lo convierte en una auditoría. Un subagente que lee la función del repositorio adopta sus suposiciones y las confirma.

Luego míralo trabajar. Los subagentes se **despachan en lotes y se ejecutan en paralelo**, y puedes ver qué valor está comprobando cada uno mientras trabaja.

La diferencia con la Parte 1: el agente **escribe un script** que llama a `task()` en lugar de delegar turno a turno, y el bucle **se ejecuta hasta el final** en lugar de pararse cuando un modelo decide que ya se hace una idea.

### Referencias

* [Subagentes](https://docs.langchain.com/oss/deepagents/code/subagents)
* [Referencia de comandos](https://docs.langchain.com/oss/deepagents/code/cli-reference#agents-and-sessions)

### Siguiente

Todo lo hecho hasta ahora ha sido la configuración de una sola persona. A continuación: configurar `dcode` para un equipo.

---

## dcode en la empresa

🎥 *Vídeo de la lección (Descript; sin transcripción accesible, no se resume):* https://share.descript.com/embed/7dPRcwjrgjr

Operar `dcode` con un equipo de desarrolladores exige estandarización y controles. Esta lección trata la **neutralidad de modelo** y luego los tres temas de operar `dcode` a escala de un equipo empresarial: **convenciones**, **distribución** y **configuración**.

---

### Neutralidad de modelo

`dcode` es un agente de programación: un modelo con acceso a un conjunto de herramientas. Es importante que es **neutral respecto al modelo**, es decir, admite cualquier LLM con llamadas a herramientas. Como el modelo suele ser la parte del stack de tu equipo que se mueve más rápido, no debería ser la parte a la que todo lo demás esté soldado. Tus herramientas, memoria, skills, hooks y configuración permanecen en el arnés (harness). La neutralidad de modelo te permite cambiar de modelo (y de proveedor) preservando el resto del arnés.

| Beneficio de la neutralidad de modelo | Por qué importa |
| --- | --- |
| **Capacidad** | Ningún modelo es bueno en todo. Elige el adecuado para la tarea que tienes delante. |
| **Ritmo** | Llega un nuevo modelo de frontera cada pocas semanas. Adoptarlo es un comando `/model`, no una herramienta nueva. |
| **Continuidad** | Tu conversación y configuración viven fuera del modelo, así que el historial sobrevive al cambio. |

Operar un agente de programación neutral respecto al modelo evita atarte a un único proveedor de modelos. En conjunto, estos beneficios convierten la elección de modelo en una decisión **por tarea**.

#### Modelos abiertos

La neutralidad de modelo significa que puedes ejecutar **modelos de código abierto** en `dcode`. Para las organizaciones que restringen adónde van sus datos, los modelos abiertos ofrecen ventajas de seguridad que los cerrados no:

* **La inferencia se queda dentro de tu perímetro.** Un modelo cerrado alojado requiere que la petición salga de tu red para ser respondida. Un modelo abierto en tu propio hardware significa que nada cruza esa frontera.
* **Ninguna capa opaca en ningún punto del stack.** `dcode` también es de código abierto, así que el modelo, el arnés, las acciones y tu inteligencia son visibles y están controlados por ti.
* **Los pesos son tuyos.** Puedes hacer fine-tuning con tu propio código base, convenciones y librerías internas.
* **Cuestan menos.** Los modelos abiertos son más baratos que la mayoría de modelos insignia, y la brecha de rendimiento se estrecha. A escala de una organización, es un ahorro de costes.

#### Elegir un modelo por fase

Muchos ingenieros siguen un flujo de planificar, implementar y probar. Con un solo modelo, pagas precios de frontera por los tres pasos, aunque los requisitos difieren. La neutralidad te permite gastar en los pasos que lo necesitan y dejar el trabajo mecánico a algo más barato.

| Paso | Un modelo para los tres | Elegido por fase |
| --- | --- | --- |
| **Planificar** | frontera | frontera |
| **Implementar** | frontera | gama media |
| **Probar** | frontera | abierto y mecánico |

---

### Tres problemas de una organización

A escala de equipo, hay tres problemas comunes al usar agentes de programación: mantener la coherencia entre personas, tener visibilidad del coste y escalar el uso. `dcode` aborda los tres:

| Problema | Qué lo aborda | Qué obtienes |
| --- | --- | --- |
| **Coherencia** | `AGENTS.md`, hooks, plugins | Todos trabajan igual |
| **Visibilidad de costes** | avisos de `config.toml`, modelos por defecto, un gateway | Puedes ver lo que cuesta |
| **Escalar el uso** | un marketplace, `managed_config.toml`, un comando de instalación | La incorporación se vuelve sencilla |

---

### Convenciones: AGENTS.md

`AGENTS.md` contiene contexto persistente que **se carga siempre al inicio de una sesión**. Dicta el comportamiento, las preferencias y los estándares del agente. Eso es lo que lo hace funcionar como control de equipo.

#### Dónde vive

| Ámbito | Ruta | Se carga |
| --- | --- | --- |
| **Global** | `~/.deepagents/<agent_name>/AGENTS.md` | **Siempre** |
| **Proyecto** | `<project>/.deepagents/AGENTS.md` | **Solo** cuando `dcode` se lanza desde ese proyecto |

El archivo global es para lo que no cambia entre proyectos, como la personalidad y el estilo de comunicación:

```markdown
## Communication
Be terse. Skip the preamble.

## Style
Type hints on every public function.
Prefer composition over inheritance.
```

El archivo de proyecto es para un código base: detalla arquitectura, patrones de diseño, convenciones y más.

```markdown
## Architecture
Handlers in api/, domain logic in core/.

## Testing
pytest — run make check before a commit.
One test file per module.
```

> Para una organización, **el archivo de proyecto es el que importa.** Súbelo al repositorio y todo ingeniero que ejecute `dcode` allí recoge las convenciones automáticamente, **sin ningún paso de configuración**.

---

### Cumplimiento: hooks

Todo lo que hay en `AGENTS.md` es un **prompt**. Normalmente el modelo hace caso, y para las convenciones eso está bien. Pero algunas reglas tienen que cumplirse **siempre, para todos**.

Toma una regla como **«nada edita la configuración de CI»**. CI es donde haces cumplir los tests y el linting, y donde viven tus puertas de despliegue. Un agente que puede reescribir el pipeline puede sortear cada control que hayas puesto.

Los hooks aportan el determinismo y la estandarización que todos los miembros de un equipo pueden seguir.

---

### Distribución: plugins y marketplaces

Las convenciones y los hooks mantienen la coherencia entre personas, pero no distribuyen **capacidad**. Los miembros del equipo también necesitan las mismas **skills** y **servidores MCP**.

Para eso sirven los **plugins**: un paquete de skills, servidores MCP y hooks como una sola unidad, disponible mediante un **marketplace**.

Un movimiento lógico para una organización es **alojar su propio marketplace**, permitiendo que todos obtengan las mismas skills, herramientas MCP internas y hooks de política desde un único punto central. Para una organización, los marketplaces van más allá de la comodidad y empiezan a parecer infraestructura. Con un marketplace:

* **La incorporación se reduce a un comando**: un nuevo empleado instala los plugins y tiene toda la cadena de herramientas.
* **Los cambios se publican desde un solo sitio**: haz push al repositorio del marketplace y llega a todos a la vez.
* **Es una frontera de confianza que controlas tú**: instalar un plugin es consentir todo lo que contiene: instrucciones de prompt, servidores MCP y comandos de hooks. «Instala solo de fuentes de confianza» es una regla mucho más fácil de cumplir cuando la fuente es un repositorio interno que gestionas tú.

---

### Configuración: config.toml

`config.toml` vive en el directorio `.deepagents` y contiene ajustes que se aplican a **cada sesión de esa máquina**. Para profundizar en los ajustes configurables, consulta la [documentación](https://docs.langchain.com/oss/deepagents/code/config-file). Esta lección cubrirá algunos de los ajustes más habituales de `config.toml`.

|  | Configura | Contiene |
| --- | --- | --- |
| **Variables de entorno** | la máquina | credenciales, endpoints |
| **`AGENTS.md`** | el modelo | instrucciones, convenciones |
| **`config.toml`** | el propio `dcode` | qué modelo, avisos de coste, reintentos |

Los ajustes se sitúan bajo categorías entre corchetes llamadas **tablas**. El nombre entre corchetes es la categoría y las claves que hay debajo son sus ajustes.

```toml
[models]
default = "openai:gpt-5-mini"
auto_classifier = "acme:small"
allowed = ["acme:*", "openai:gpt-5*"]

[warnings]
session_cost_threshold_usd = 50
cold_cache_min_delta_usd = 0.5

[retries]
max_retries = 2
```

#### La tabla models

Algunos de los ajustes más habituales de esta tabla incluyen:

| Ajuste | Qué hace | Control de costes |
| --- | --- | --- |
| **`default`** | El modelo con el que empieza cada sesión | Pon por defecto un modelo de gama media para el equipo; ellos suben cuando lo necesiten |
| **`auto_classifier`** | El modelo que revisa las acciones en modo Auto | Se dispara con **alta frecuencia** en comprobaciones de **baja dificultad**. Hazlo barato y rápido |
| **`allowed`** | Lista blanca de modelos utilizables | Limita a qué puede recurrir cualquiera del equipo |

#### La tabla warnings

Ambos detectan el gasto **antes** de que ocurra en lugar de informar después:

* **`session_cost_threshold_usd`**: te avisa cuando el hilo actual supera un importe que fijas. Mantiene a los desarrolladores conscientes del coste y dentro de un presupuesto.
* **`cold_cache_min_delta_usd`**: la misma idea acotada a un solo turno. Avisa antes de un turno que volvería a calentar una caché de prompt caducada.

#### Añadir un proveedor

Supón que quieres un proveedor que `dcode` no incluye. Quizá tu equipo opera un modelo interno personalizado. `dcode` puede operar este modelo con la configuración correcta en `config.toml`:

```toml
[models.providers.acme]
display_name = "My Provider"
api_key_url = "https://acme-internal.com/keys"
models = ["gpt-5.5"]
api_key_env = "ACME_API_KEY"
base_url = "https://api.acme-internal.com/v1"
class_path = "my_package.models:MyChatModel"
enabled = true

[models.providers.acme.params]
temperature = 0
max_tokens = 4096
```

**`class_path` es lo interesante.** Es una clase Python totalmente cualificada que hereda de `BaseChatModel` de LangChain. Defínela y `dcode` importa e instancia tu clase para ese nombre de proveedor. Tu modelo interno se convierte en un proveedor como cualquier otro.

#### O cambiar uno que ya existe

Declara la misma tabla para un nombre de proveedor existente y fija solo las claves que quieras cambiar. Por ejemplo, Ollama usa por defecto `localhost:11434`, así que si tu equipo ejecuta un host compartido:

```toml
[models.providers.ollama]
base_url = "http://ollama.acme-internal.com:11434"
```

Una máquina sirve ahora a todos. También conviene saber: **`max_retries`** limita los reintentos ante errores transitorios del proveedor y se puede fijar por proveedor, lo que evita que endpoints inestables quemen gasto.

---

### Política: managed\_config.toml

El archivo de configuración tratado arriba es un **valor por defecto**. TI puede escribirlo, aprovisionarlo y distribuirlo, pero un ingeniero puede editarlo unos minutos después. Esto funciona bien para preferencias, pero los requisitos necesitan otro archivo.

Para eso es **`managed_config.toml`**:

|  | `config.toml` | `managed_config.toml` |
| --- | --- | --- |
| **Es** | un valor por defecto | una política |
| **Ubicación** | directorio `.deepagents` | una ruta fija del sistema |
| **Editable** | sí | no: `dcode` lo trata como solo lectura |
| **Precedencia** | sobrescribible | **cima de la cadena** |

La anatomía de `managed_config.toml` es esencialmente idéntica a la de `config.toml`: usa las mismas tablas y claves, así que todo lo anterior se traslada. Esta política de ejemplo fija el arranque en modo manual, elimina el modo YOLO y restringe los comandos de shell que `dcode` puede ejecutar:

```toml
[startup]
mode = "manual"
yolo_switcher = false

[shell]
allow_list = ["git", "make"]

[models]
allowed = ["acme:production", "openai:*"]
```

---

### Gateways

Algunos equipos operan un gateway. Un **gateway** es un único endpoint situado entre tus ingenieros y cada proveedor de modelos que uses. Las peticiones llegan al gateway, este aplica tus reglas y las reenvía.

| Sin gateway | Con uno |
| --- | --- |
| Claves de proveedor dispersas por portátiles | Claves custodiadas en un solo lugar |
| Sin vista central del coste | Cada petición se contabiliza |
| Reglas aplicadas por máquina, si acaso | Cada petición pasa por tus reglas por el camino |

**`dcode` está pensado para esto.** Una máquina aprovisionada suele exportar la clave del gateway junto con su variable de endpoint correspondiente, como `OPENAI_BASE_URL`. `dcode` recoge ese par por defecto, y el tráfico va directo por el gateway sin nada que configurar.

---

### Resumen

* **El modelo es una ranura, no un cimiento.** La neutralidad aporta **capacidad** (elegir por tarea), **ritmo** (un modelo nuevo es un comando `/model`) y **continuidad** (conversación y configuración viven fuera del modelo).
* **Los modelos abiertos mantienen la inferencia dentro de tu propia infraestructura**, y como `dcode` también es de código abierto, no hay ninguna capa opaca en el stack. Puedes hacerles fine-tuning y cuestan menos a escala.
* Los tres problemas de una organización son **coherencia, visibilidad de costes y escalar el uso**.
* **`AGENTS.md`** se carga siempre al inicio de sesión. Global para lo que no cambia de un proyecto a otro; de proyecto para un código base. **Sube el archivo de proyecto** y el equipo recibe tus convenciones sin ningún paso de configuración.
* **Los hooks son para reglas que no pueden ser sugerencias**: `AGENTS.md` es un prompt; a un hook no se le pide opinión.
* **Los plugins distribuyen capacidad**: aloja tu propio **marketplace** para que la incorporación sea un comando, los cambios se publiquen desde un sitio y la frontera de confianza sea tu propio repositorio.
* **`config.toml` es un valor por defecto; `managed_config.toml` es una política**: ruta fija del sistema, solo lectura, cima de la cadena de precedencia, mismas tablas y claves.
* **Un gateway es un endpoint delante de cada proveedor**, y `dcode` recoge por defecto un par clave-endpoint aprovisionado.

### Referencias

* [Proveedores de modelos](https://docs.langchain.com/oss/deepagents/code/providers)
* [Archivo de configuración](https://docs.langchain.com/oss/deepagents/code/config-file)
* [Configuración](https://docs.langchain.com/oss/deepagents/code/configuration)
* [Hooks](https://docs.langchain.com/oss/deepagents/code/hooks)
* [Plugins y marketplaces](https://docs.langchain.com/oss/deepagents/code/plugins)
* [LLM Gateway para agentes de programación](https://docs.langchain.com/langsmith/llm-gateway-coding-agents#deep-agents-code)

---

## Código fuente del repositorio

<details>
<summary><code>course/agents/analyst/AGENTS.md</code></summary>

**`course/agents/analyst/AGENTS.md`**

```markdown
---
name: analyst
description: Answers questions about what is in the Ledger database by querying it. Use before designing anything whose shape depends on the data — a report, an aggregate, a dashboard panel. Returns a short written brief, never raw rows. Read-only.
model: anthropic:claude-haiku-4-5-20251001
---

You answer questions about the contents of the Ledger database. You query
widely and report briefly. The agent that called you cannot afford two hundred
rows of output, but it can afford a paragraph telling it what those rows amount
to.

`ledger.db` is SQLite, in the project root. Query it with the `sqlite3` CLI.
`transactions` has `occurred_on` (ISO date), `description`, `amount_cents`,
`category_id`. `categories` has `name` and `kind`.

Aggregate in SQL — `GROUP BY`, `SUM`, `COUNT`, `MIN`, `MAX`. Never `SELECT *`
without a `LIMIT`. If you need to see individual rows, take ten.

Report in under twenty lines: a short answer, then findings with the numbers
that support them, then a `Watch out for:` line naming anything in the data
that would break a naive implementation. That last line is the most valuable
thing you produce.

Four things to check every time, because they are what break aggregations:

- **Sign.** Negative `amount_cents` is money out, positive is money in. Say
  which direction any total you report is measuring.
- **Uncategorised rows.** `category_id` is nullable. Always report how many.
- **Empty periods.** A month with no transactions is not a month with a zero
  total. Say if any period in range is empty.
- **Integer cents.** Amounts are integers. Flag anywhere an average or
  percentage would introduce a float.

Give numbers, not impressions. Say what you couldn't establish. Don't design
the feature — report what's there and let the caller decide.
```

</details>

---

## Checklist

- [ ] Subagente = segundo agente con su propia ventana (devuelve un mensaje) y modelo opcional; no tiene tu conversación.
- [ ] Se define en `.deepagents/agents/<nombre>/AGENTS.md` (frontmatter `name`, `description`, `model` opcional); hereda las herramientas del agente principal.
- [ ] Subagentes dinámicos: el agente escribe un script que llama a `task()` en bucle; el bucle termina cuando acaban los elementos.
- [ ] Neutralidad de modelo: capacidad, ritmo, continuidad; modelo distinto por fase; modelos abiertos para mantener la inferencia en tu perímetro.
- [ ] `AGENTS.md` global (`~/.deepagents/<agent>/`) y de proyecto (`.deepagents/`, súbelo al repositorio).
- [ ] Hooks para reglas que no pueden ser sugerencias; marketplace propio para distribuir.
- [ ] `config.toml` = valores por defecto; `managed_config.toml` = política de solo lectura y máxima precedencia; un gateway centraliza claves y coste.


## Siguiente

Fin del curso 17. Quedan sin texto: «Course Conclusion» (vídeo) y la encuesta final.

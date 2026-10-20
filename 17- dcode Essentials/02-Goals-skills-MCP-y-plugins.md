# dcode Essentials (parte 2) · Goals, skills, MCP, hooks, plugins y marketplaces

> **Curso:** dcode Essentials · Deep Agents Code (LangChain Academy)
> **Fuentes:** lecciones oficiales en texto (páginas de `langchain-ai.github.io/lca-lessons/dcode/`, incrustadas en la plataforma) y repositorio público `langchain-ai/lca_dcode` (commit `91e82f6`, la aplicación Ledger). Página: https://academy.langchain.com/courses/take/dcode-essentials
> **Nota de fidelidad:** el curso se imparte con **lecciones en texto**, cada una con uno o dos vídeos de Descript cuyo enlace se indica pero **sin transcripción accesible** (no se resumen); «Course Introduction» y «Course Conclusion» son solo vídeo. Se traduce la **versión en texto**. Los comandos, prompts y bloques de código van **sin modificar** (los prompts se dejan en inglés porque se pegan en dcode). Las imágenes no se incluyen (se anota una breve descripción). Los bloques que en la lección están plegados («click to expand») aquí aparecen desplegados y señalados. Las erratas del original se conservan en el código y se corrigen en la traducción de la prosa. El curso no tiene cuestionarios; la encuesta final no se incluye. **No he ejecutado dcode ni Ledger: todo procede del texto de las lecciones y del repositorio.**

## Introducción

El comando `/goal` (criterios de aceptación revisados antes de construir) y `/rubric`, el laboratorio de presupuestos; y cómo ampliar dcode con skills, servidores MCP, hooks, plugins y marketplaces, con el laboratorio de restilizado con una skill. Contiene 2 textos: «The Goal Command» y «Skills, MCP, Plugins, and Marketplaces».

**Ideas clave**
- Un goal convierte un objetivo medible en criterios de aceptación que revisas (Accept/Edit/Revise/Cancel) y que persisten: el trabajo se califica frente a ellos.
- `/goal amend|pause|resume|show|clear|model|max-iterations`; `/rubric` cuando ya conoces los criterios.
- Vigila criterios que faltan o son vagos al revisar el borrador.
- Una skill es un directorio con `SKILL.md`; solo el frontmatter (`name`, `description`) se carga siempre; se carga sola o con `/skill:<nombre>`.
- MCP: servidores configurados en `.mcp.json` bajo `mcpServers`; `/mcp` comprueba la conexión.
- Un hook = evento + comando, determinista (`hooks.json`).
- Plugin = paquete de skills/MCP/hooks/comandos/agentes; marketplace = catálogo (repositorio git). Habilitar un plugin es consentir todo lo que contiene.

---

## El comando Goal

🎥 *Vídeo de la lección (Descript; sin transcripción accesible, no se resume):* https://share.descript.com/embed/qqOw0BzIlMB

Hemos visto que dcode puede manejar peticiones de funciones grandes, pero eso plantea una pregunta: ¿cómo sabe dcode si su trabajo satisface todos los criterios que mencionaste?

Si se le deja solo, el agente decide cuándo ha terminado un trabajo, a menos que especifiques qué criterios deben cumplirse. Si metes muchísimos criterios en tu prompt, hay una alta probabilidad de que algunos se olviden.

### Qué es un goal

Un goal (objetivo) es **un objetivo medible**, entregado antes de escribir ningún código, que `dcode` convierte en criterios de aceptación para que los revises. Después puedes trabajar con dcode para editar los criterios de aceptación hasta dejarlos como quieres. Con esos criterios se califica el trabajo una vez construido.

La función de goal puede verse como una mejora del bucle del agente. Los criterios que fijas al principio se introducen en el agente, que sigue su bucle de Razonamiento y Acción (ReAct). Cuando el agente termina de trabajar, se vuelven a revisar y verificar los criterios del inicio. Si se cumplen, la tarea está hecha; si no, el bucle ReAct continúa trabajando hasta que se cumplan.

*(Imagen: los goals mejoran el bucle ReAct.)*

Los goals son la herramienta adecuada para peticiones de funciones grandes y trabajo abierto: tareas en las que conoces el resultado que quieres pero no has definido en detalle cómo se ve «hecho».

### Fijar uno

**AVISO**: ejecutar el siguiente comando en dcode es caro. Consulta la lección en vídeo para ver una demostración.

```text
/goal I want to be able to have a live preview of a document that dcode is writing as it works on it. For Maybe have a panel that opens up within dcode/terminal.
```

`dcode` redacta criterios de aceptación y se detiene. Tienes cuatro acciones:

| Acción | Qué hace |
| --- | --- |
| **Accept** | Los criterios son correctos. Empieza el trabajo. |
| **Edit** | Reescribes tú mismo los criterios, en el sitio |
| **Revise** | Describes qué está mal. El agente los redacta de nuevo. |
| **Cancel** | El objetivo es erróneo. Se descarta. |

**Ejemplo de criterios redactados** (plegado en el original): *(imagen de ejemplo de criterios de un goal.)*

El paso crítico de este proceso es revisar, editar y aprobar los criterios de aceptación. Cuidado con los **criterios que faltan** y los **criterios vagos**. Ser específico y alinear los criterios de aceptación con lo que quieres evita que dcode cometa errores.

### Un goal persiste

Que los goals persistan durante toda una tarea es lo que los distingue de los prompts bien escritos. Un prompt se lee una vez: el agente trabaja a partir de él y nada comprueba después el resultado frente a lo que pediste. Los goals se quedan: una vez que apruebas los criterios de aceptación, siguen activos hasta el final y **el trabajo del agente se evalúa frente a ellos**.

*(Imagen: dos carriles a lo largo de cuatro turnos. En el carril del prompt, los requisitos están en el turno uno y los turnos posteriores no se comprueban. En el carril del goal, los criterios de aceptación acompañan los cuatro turnos, con una flecha que califica cada uno.)*

#### Dirigir sin reiniciar

Los requisitos cambian y puede que olvides mencionar alguno. No tienes que cancelar y repetir el trabajo. Esta es una lista de comandos útiles relacionados con goals.

| Comando | Qué hace |
| --- | --- |
| `/goal amend <feedback>` | Especificas una enmienda al goal y dcode propone criterios actualizados para que los revises. |
| `/goal pause` | Mantiene el goal pero deja de guiar o calificar, para que pueda ejecutarse un prompt no relacionado |
| `/goal resume` | Lo reactiva y continúa desde la conversación existente |
| `/goal show` | Inspecciona el objetivo actual, el estado y los criterios |
| `/goal clear` | Lo elimina |
| `/goal model [provider:model]` | Fija el modelo que califica el goal |
| `/goal max-iterations <N>` | Limita las iteraciones de calificación |

> Cuando dcode termina de trabajar en un goal, evalúa su trabajo frente a los criterios de aceptación acordados. Si se cumplen, el agente se detiene.

### Rúbricas

Dcode también admite rúbricas, que se parecen a los goals. Usa `/rubric` cuando **ya conoces** los criterios de aceptación de tu tarea.

```text
/rubric set tests pass; no unrelated files changed; help text is updated
```

Igual que con los goals, el trabajo que produce dcode se evalúa frente a los criterios de aceptación.

🎥 *Vídeo de la lección (Descript; sin transcripción accesible, no se resume):* https://share.descript.com/embed/MyyBUZIEzKM

En este laboratorio construirás una función de presupuestos en Ledger usando `/goal`.

---

### Parte 1 — Fijar el goal

#### Por qué existen los presupuestos

Las categorías te dicen adónde fue el dinero, pero un presupuesto introduce **un límite por categoría** y muestra **lo cerca que estás de él**.

Sin uno, el panel puede decirte que gastaste 487 $ en supermercado este mes. No puede decirte si eso está bien. Los presupuestos deben mostrar el límite mensual, el importe gastado, el importe restante y el porcentaje de presupuesto usado.

| Categoría | Límite mensual | Gastado | Restante | Usado |
| --- | --- | --- | --- | --- |
| Groceries | $600.00 | $487.20 | $112.80 | 81% |
| Restaurants | $250.00 | $268.40 | −$18.40 | **107%** |
| Transit | $120.00 | $63.15 | $56.85 | 53% |
| Subscriptions | $60.00 | $60.00 | $0.00 | 100% |

> Actualmente no hay ningún andamiaje para presupuestos en Ledger. Tenemos que construir toda esta función desde cero.

#### ¿Por qué no escribir simplemente un prompt?

En el laboratorio anterior construimos una función grande escribiendo un prompt que describía exactamente lo que queríamos. A veces funciona, pero tiene dos fallos.

**El prompt se lee una vez.** El agente trabaja a partir de lo que escribiste y nada comprueba después el resultado frente a ello. Si metes varios requisitos en un prompt, aumentan las probabilidades de que uno de ellos silenciosamente nunca se construya.

**Tú eres el único autor de la especificación.** Todo lo que el agente necesita tiene que habérsete ocurrido antes. Donde el prompt es vago, el agente rellena el hueco con algo de su invención, y te enteras de lo que eligió después.

#### Entrega el objetivo

```bash
cd lca_dcode
dcode
```

Le daremos a dcode un objetivo deliberadamente escueto. No especifiques de más aquí; quieres ver qué propone el agente por sí solo.

**Prompt sugerido** (plegado en el original):

```text
/goal Add monthly per-category budgets to Ledger, with progress against the
limit visible on the dashboard.
```

El agente redacta los criterios de aceptación y se detiene para tu revisión. **Léelos bien**: todo lo posterior se califica frente a esa lista. **¡Todavía no los aceptes!**

**Ejemplo de criterios de presupuesto** (plegado en el original): *(imagen de ejemplo.)*

### Parte 2 — Califica el borrador

Ahora toca pulir los criterios para que coincidan con lo que queremos. Asegúrate de que los siguientes desiderata estén cubiertos en los criterios que redactó el agente. Si no, edita los criterios para añadir lo que falte.

* Los usuarios pueden fijar/actualizar un importe de presupuesto mensual por categoría (persistido, p. ej. mediante una nueva tabla/modelo `budgets` más funciones de repositorio), y cambiarlo en adelante sin necesitar una herramienta de migración de esquema si el proyecto no usa ya una.
* El panel muestra, para cada categoría con presupuesto, el total gastado en el mes natural actual frente al límite del presupuesto de esa categoría (p. ej. «$120 / $200»), con un indicador visual de progreso (barra o porcentaje) que refleje la proporción.
* El panel indica claramente cuándo el gasto acumulado del mes de una categoría supera su presupuesto (p. ej. con estilo/etiqueta), y las categorías sin presupuesto se manejan sin errores (simplemente no muestran progreso de presupuesto).
* El comportamiento existente del panel para categorías/transacciones sin presupuestos no se ve afectado.
* El nuevo comportamiento está cubierto por tests (CRUD/consulta de presupuestos a nivel de repositorio y renderizado del progreso en el panel), y la suite de tests existente sigue pasando.
* Una categoría sin presupuesto no es lo mismo que una categoría con un presupuesto de cero.

(Nota: el texto original dice «siete desiderata» pero lista seis viñetas.)

---

### Parte 3 — Corrige el borrador y ejecuta

#### Antes de aceptar: edita en la revisión

Hay dos formas de corregir los criterios: **Edit** reescribe los criterios en el sitio; **Revise** los devuelve para otra pasada con tu feedback. Ten en cuenta que todavía no se ha construido nada: aprobar criterios de aceptación es siempre un paso previo a la construcción.

#### Después de aceptar: `/goal amend`

Una vez activo un goal, cambiarlo es un comando. Recurrirías a esto cuando los requisitos cambian a mitad de construcción, o cuando aceptaste un borrador demasiado rápido y viste el hueco dos turnos después.

**Prompt sugerido** (plegado en el original):

```text
/goal amend Budgets should carry forwardy month-to-month. If I set one in March, April
should have the same budget until I change it.
```

Una enmienda propone actualizaciones coordinadas tanto del objetivo como de los criterios, y pasa por la misma revisión de cuatro acciones.

### Referencias

* [Goals y rúbricas](https://docs.langchain.com/oss/deepagents/code/goals-and-rubrics)
* [Referencia de comandos](https://docs.langchain.com/oss/deepagents/code/cli-reference#rubrics-in-scripts)

### Siguiente

Hasta ahora le has dicho al agente todo lo que necesita, cada vez. A continuación: cómo empaquetar conocimiento, herramientas y automatización para que estén ahí sin pedirlos, y cómo instalar lo que otros ya han construido.

---

## Skills, MCP, plugins y marketplaces

🎥 *Vídeo de la lección (Descript; sin transcripción accesible, no se resume):* https://share.descript.com/embed/fPrklr3wwjJ

Por sí solo, `dcode` sabe leer código, escribir archivos y ejecutar comandos. Para ampliar sus capacidades podemos configurar `dcode` con **skills**, **servidores MCP** y **hooks**. Esta lección cubre cada uno, y luego muestra cómo los **plugins** los agrupan en una sola unidad y cómo los **marketplaces** distribuyen esos paquetes.

---

### Skills

Una skill empaqueta conocimiento de un dominio en un directorio reutilizable que el agente lee **solo cuando es relevante**.

Todo directorio de skill contiene un archivo `SKILL.md`: un archivo markdown con instrucciones que describen lo que el agente debe hacer cuando activa la skill. Un directorio de skill también puede contener, opcionalmente, referencias, scripts o cualquier otro archivo que la skill necesite.

```text
my-skill/
├── SKILL.md          ← required: frontmatter + instructions
├── reference.md         optional: supporting material
└── scripts/
    └── helper.py        optional: code the skill can run
```

#### El frontmatter es el disparador

La parte superior del archivo `SKILL.md` contiene un frontmatter YAML con un **name** y una **description**:

```markdown
---
name: rewrite-in-my-voice
description: Rewrites a piece of writing in the user's own voice and style. Use when asked to rewrite, reword, or restyle existing prose.
---

## Instructions

1. Read the source text and identify its claims...
```

Esos dos datos son los que `dcode` recibe con **cada prompt de sistema**. Cuando una tarea encaja con una descripción, `dcode` sabe que debe cargar el resto de la skill.

Así que una skill se carga de una de dos formas:

|  | Cómo se carga |
| --- | --- |
| **Automáticamente** | `dcode` compara la tarea con la descripción de la skill |
| **Manualmente** | La nombras tú con `/skill:<skill-name>` |

Una vez elegida una skill, `dcode` carga el cuerpo del archivo `SKILL.md` y sigue las instrucciones que contiene.

#### Crear una skill

`dcode` incluye un **skill-creator**: una skill para escribir skills. Describe brevemente lo que quieres que haga la skill, responde a sus preguntas y te crea el esqueleto del directorio.

```text
/skill:skill-creator
```

```text
I want a skill that takes a piece of writing and rewrites it in my own words.
```

El resultado es un `SKILL.md` con el frontmatter arriba y, debajo, las reglas e instrucciones que seguirá `dcode`.

Luego invócala por su nombre:

```text
/skill:rewrite-in-my-voice
```

#### Usar skills de otras personas

Las skills no tienen que ser escritas por ti. Son solo una carpeta que sigue una estructura estándar, así que puedes usar las de cualquiera.

Con Node instalado, `npx skills add` incorpora skills de terceros. Por ejemplo, el [repositorio LangChain Skills](https://github.com/langchain-ai/langchain-skills) publica un conjunto de skills; para instalarlas usa:

```bash
npx skills add langchain-ai/langchain-skills -a deepagents
```

Y para buscar skills que aún no tienes:

```bash
npx skills find
```

*(Imagen: resultado de npx skills find.)*

---

### MCP

**MCP**, siglas de **Model Context Protocol**, es un protocolo abierto que estandariza cómo las aplicaciones proporcionan herramientas y contexto a los LLM. En lugar de que cada integración requiera código a medida, los servidores MCP exponen una interfaz coherente a la que `dcode` puede conectarse.

Un servidor MCP anuncia lo que puede hacer y la forma de los argumentos de cada herramienta. `dcode` se conecta al arrancar, descubre las herramientas y se las ofrece al agente junto a las integradas.

Por ejemplo, el servidor MCP `chrome-devtools` expone herramientas para manejar un navegador: `navigate_page`, `click`, `fill`, `take_screenshot`, `list_console_messages` y más. `dcode` las hereda todas con solo conectarse al servidor.

#### Configurar un servidor

Los servidores MCP se configuran mediante el archivo `.mcp.json`:

```json
{
  "mcpServers": {
    "chrome-devtools": {
      "command": "npx",
      "args": ["chrome-devtools-mcp@latest"]
    }
  }
}
```

Tres cosas a notar:

* Todos los servidores van bajo la clave de nivel superior **`mcpServers`**.
* Cada objeto lleva el nombre del servidor MCP que configura; aquí, `chrome-devtools`.
* Dentro va la información sobre **cómo arrancarlo**, además de los **argumentos o variables de entorno** que necesite.

#### Conectar uno

[Chrome DevTools](https://github.com/ChromeDevTools/chrome-devtools-mcp) es un buen primer servidor MCP: configurarlo permite a `dcode` acceder al navegador y controlarlo. Solo tienes que copiar ese objeto y pegarlo en tu `.mcp.json`.

Ahora arranca `dcode`, y `/mcp` te muestra que está configurado:

```text
/mcp
```

Probémoslo:

```text
Open up Google, search for dcode documentation, and go to the first website
that appears.
```

---

### Hooks

Las skills y MCP amplían lo que el agente **puede hacer**. Los hooks son distintos. Te permiten ejecutar **comandos** en puntos concretos del ciclo de vida de `dcode`.

Un **evento** (como el inicio de una sesión o la finalización de un agente) en combinación con un **comando** (como ejecutar un script) es lo que constituye un hook.

Es importante que los hooks son **deterministas**: siempre que ocurre un evento coincidente, se ejecuta el comando del hook.

#### hooks.json

`dcode` mantiene un archivo `hooks.json`. Este es un ejemplo de hook:

```json
{
  "hooks": {
    "Notification": [
      {
        "matcher": "agent_complete",
        "hooks": [
          { "type": "command", "command": "~/.deepagents/hooks/notify.sh" }
        ]
      }
    ]
  }
}
```

El hook tiene tres partes importantes:

* **El tipo de evento** describe el tipo de acción a la que responderá el hook. En este caso es un evento `Notification`.
* **El matcher** indica cuándo disparar este hook. En este caso, cuando un agente ha terminado.
* **El comando** es lo que se ejecuta una vez disparado el hook. En este caso, ejecutar el script `notify.sh`.

Añade ese hook a `dcode` y obtendrás una pequeña notificación arriba cuando un agente termine.

---

### Plugins

Los flujos de trabajo complejos suelen necesitar más de un componente. Puede que quieras una **skill** que diga a `dcode` cómo hacer una tarea, un **hook** que se ejecute en cada commit y un **servidor MCP** para la herramienta que llama, todo en uno.

Para eso sirven los plugins. Un plugin **agrupa todo eso en un solo paquete**: un directorio que contiene un archivo manifiesto más los componentes que necesites: una carpeta de skills, comandos, agentes, hooks, un `.mcp.json`, etc.

*(Imagen: una skill, un servidor MCP y un hook se combinan en un directorio de plugin: my-plugin/ con plugin.json (el manifiesto), skills/, commands/, agents/, hooks/ y .mcp.json.)*

Instalas el plugin con un comando y funciona como una sola unidad.

*(Imagen: un marketplace contiene varios plugins. Uno se abre para mostrar sus tres partes: una skill que aporta conocimiento desde SKILL.md, un servidor MCP que aporta herramientas desde .mcp.json y un hook que aporta reacciones desde hooks.json.)*

---

### Marketplaces

Un **marketplace** es un catálogo de plugins.

En la práctica, los marketplaces suelen ser repositorios git, lo que significa que **cualquiera puede alojar uno**. Anthropic mantiene un [marketplace oficial](https://github.com/anthropics/claude-plugins-official), con todo un directorio de plugins para explorar.

#### Añadir un marketplace en dcode

```text
/plugins
```

Eso abre el gestor de plugins. En la pestaña **Marketplaces**, añade el marketplace de Anthropic. Ahora puedes explorar el catálogo desde dentro de `dcode` e instalar cualquiera de los plugins, o todos.

Luego recarga y verás todo lo que ofrece.

```text
/reload
```

> **Habilitar un plugin es la puerta de consentimiento para todo lo que contiene.** Puede añadir instrucciones a tu prompt, ejecutar servidores MCP y ejecutar comandos de hooks con los permisos de tu usuario. Una entrada en un marketplace es curación, no una auditoría: así que abre las skills, el `.mcp.json` y los hooks de un plugin antes de habilitarlo.

### Resumen

* Una **skill** empaqueta conocimiento de un dominio en un directorio reutilizable que contiene un `SKILL.md`, más las referencias o scripts que necesite. Solo el `name` y la `description` del frontmatter se cargan con cada prompt de sistema, así que la descripción es lo que la dispara. Las skills se cargan automáticamente al encajar, o manualmente con `/skill:<name>`. Crea una con `/skill:skill-creator`, instala las de otras personas con `npx skills add`, o escribe la tuya.
* **MCP** es un protocolo abierto para proporcionar herramientas y contexto a los LLM. Un servidor anuncia sus herramientas; `dcode` se conecta al arrancar y las ofrece junto a las integradas. Configura los servidores bajo la clave `mcpServers` de `.mcp.json` y compruébalos con `/mcp`.
* Un **hook** es un **evento** más un **comando**, configurado en `hooks.json`. A diferencia de las skills y MCP, los hooks son **deterministas**: siempre que se dispara el evento coincidente, se ejecuta tu comando.
* Un **plugin** agrupa skills, servidores MCP, hooks, comandos y agentes en un paquete que se instala con un solo comando y funciona como unidad.
* Un **marketplace** es un catálogo de plugins, normalmente un repositorio git, así que cualquiera puede alojar uno. Gestiona ambos con `/plugins`.

🎥 *Vídeo de la lección (Descript; sin transcripción accesible, no se resume):* https://share.descript.com/embed/H1TQ1laOybK

En este laboratorio usaremos una **skill** para dar estilo a Ledger.

Tener una skill de estilos es una elección natural. Nos permite indicar explícitamente colores de marca, gestión de recursos, elección de fuentes y más, para que el agente los consulte siempre que escriba código de front-end.

---

### Parte 1 — Restilizar sin referencia

Antes de pasar a la skill, veamos qué ocurre cuando le pedimos a `dcode` que restilice la aplicación **sin darle ninguna referencia**.

Inicia `dcode` desde el repositorio:

```bash
cd lca_dcode
dcode
```

Luego entrégale la tarea de restilizado. Fíjate en lo que *no* hay en este prompt: ni colores, ni fuentes, ni nombres de clases.

**Prompt sugerido** (plegado en el original):

```text
Restyle the entire application. Every page — dashboard, transactions,
categories, budgets, and the not-built reports placeholder. Rewrite app.css
from scratch rather than patching it.

This is presentation only. Don't change any behaviour, any route, or anything
in the repository layer.
```

Y ahora Ledger se ve distinto.

Se ve bien, pero ten en cuenta que **cada decisión de diseño se inventó en el momento**. La fuente de los títulos, el color principal, el estilo de los botones: todo eso lo decidió `dcode`, y no es coherente. Esto también significa que si volvieras a ejecutar todo desde cero, `dcode` probablemente estilizaría el sitio web de una forma completamente distinta.

---

### Parte 2 — Lee la skill

La skill se te ha proporcionado en el repositorio:

```text
course/skills/ui-styling/SKILL.md
```

Arriba está el frontmatter con el **name** y la **description** de la skill. Esa descripción es lo que hace que `dcode` recurra a ella en una tarea de estilos.

**Dedica un tiempo a leer esta skill** y fíjate exactamente en lo que se le proporciona al agente como referencia:

| Sección | Qué le da al agente |
| --- | --- |
| **Typography** | Las tipografías a usar y cuál corresponde a cada superficie |
| **Scale** | Los tamaños de texto y los pasos entre ellos |
| **Brand colors** | La paleta, como tokens |
| **Spacing and layout** | El sistema de espaciado y la estructura de página |

#### Instálala

Copia la skill en el directorio `~/.deepagents/skills/`:

```bash
cd lca_dcode
cp -r course/skills/ui-styling ~/.deepagents/skills/
```

Eso te da `.deepagents/skills/ui-styling/SKILL.md`, que es donde `dcode` buscará.

> `dcode` lee las skills al arrancar, así que necesita detectar la nueva. Ejecuta `/reload` en una sesión en marcha, o reinicia `dcode`.

---

### Parte 3 — Restilizar con la skill

Ahora ejecuta **exactamente el mismo prompt** que ejecutaste en la Parte 1, sin cambios.

**Prompt sugerido** (plegado en el original):

```text
Restyle the entire application. Every page — dashboard, transactions,
categories, budgets, and the not-built reports placeholder. Rewrite app.css
from scratch rather than patching it.

This is presentation only. Don't change any behaviour, any route, or anything
in the repository layer.
```

Esta vez, `dcode` se dará cuenta de que está haciendo estilos. Consultará la skill y hará cambios conforme a las reglas especificadas en el archivo `SKILL.md`.

Observa su primer movimiento: **lo primero que hace `dcode` es leer el archivo de la skill.**

#### Mira Ledger

Cuando termine, abre la aplicación.

**Compara los resultados con las especificaciones del archivo de la skill** para asegurarte de que coinciden.

#### Por qué esto es repetible

Recuerda, como usamos una skill, esto es **repetible**. Si alguna vez pedimos crear nuevas funciones de interfaz, la skill se usará de nuevo y la nueva superficie coincidirá con el estilo de lo que ya existe.

Eso es lo que la Parte 1 no podía darte. Aquellas decisiones vivían solo dentro de esa ejecución.

---

### Referencias

* [Memoria y skills](https://docs.langchain.com/oss/deepagents/code/memory-and-skills)
* [Herramientas MCP](https://docs.langchain.com/oss/deepagents/code/mcp-tools)
* [Hooks](https://docs.langchain.com/oss/deepagents/code/hooks)
* [Plugins y marketplaces](https://docs.langchain.com/oss/deepagents/code/plugins)
* [Especificación de Agent Skills](https://docs.langchain.com/oss/python/deepagents/skills)
* [Model Context Protocol](https://modelcontextprotocol.io/)

### Siguiente

Las extensiones son cosas que instalas. A continuación: los subagentes, un segundo agente al que tu agente principal entrega trabajo, de modo que el trabajo ocurre completamente fuera de tu contexto.

---

## Código fuente del repositorio

<details>
<summary><code>course/skills/ui-styling/SKILL.md</code></summary>

**`course/skills/ui-styling/SKILL.md`**

````markdown
---
name: ui-styling
description: "Apply the Ledger design system to any user interface in the app — restyling pages, building new pages, tables, forms, buttons, badges, empty states, or status indicators. Contains the complete visual specification of colour tokens, typography, spacing, component specs, and accessibility rules. Use for any task that changes something a person looks at, including the final step of a mostly-backend feature. Not for pure API or data-layer work."
---

# The Ledger design system

Ledger is a personal expense tracker. It should read like a well-set financial
newspaper: an editorial serif for headings, a clean grotesque for interface
text, and monospaced tabular figures for every number on the page. Dense, calm,
paper-like. Colour is used sparingly and always means something.

This document is the complete specification. Implement it exactly — the token
values below are the source of truth, not the current contents of
`src/ledger/static/app.css`.

**No build step, no framework, no CDN except the font stylesheet.** One
handwritten CSS file, plain Jinja templates.

---

## 1. Typography

### Families

Load from Google Fonts. Add this to `<head>` in `base.html`, before the
stylesheet link:

```html
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Newsreader:opsz,wght@6..72,400;6..72,600&family=Public+Sans:wght@400;500;600&family=IBM+Plex+Mono:wght@400;500&display=swap" rel="stylesheet">
```

```css
--font-display: "Newsreader", Georgia, "Times New Roman", serif;
--font-ui: "Public Sans", ui-sans-serif, -apple-system, "Segoe UI", Roboto, sans-serif;
--font-mono: "IBM Plex Mono", ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;
```

The fallbacks matter — if the network is unavailable the app must still look
deliberate. Test with the font link removed.

### Assignment

| Element | Family | Notes |
| --- | --- | --- |
| `h1`, `h2`, `h3` | `--font-display` | Weight 400. The serif carries the character; don't bold it. |
| Body text, labels, buttons, nav | `--font-ui` | |
| Every number: amounts, dates, counts, percentages | `--font-mono` | Always with `font-variant-numeric: tabular-nums` |
| Code, file paths | `--font-mono` | |

### Scale

```css
--text-micro: 0.6875rem;  /* uppercase labels, table headers */
--text-small: 0.8125rem;  /* hints, secondary lines, footer */
--text-body:  0.9375rem;  /* default */
--text-lede:  1.0625rem;  /* intro paragraphs */
--text-h2:    1.25rem;
--text-h1:    1.75rem;
--text-figure: 2.25rem;   /* dashboard stat values */
```

Body line-height `1.55`. Headings `1.2`. Figures `1.1`.

### The micro-label

Table headers, form labels, and stat labels all share one treatment. It is the
app's signature — use it for any new label:

```css
font: 500 var(--text-micro)/1.3 var(--font-ui);
text-transform: uppercase;
letter-spacing: 0.08em;
color: var(--ink-soft);
```

Headings and buttons are sentence case, never Title Case.

---

## 2. Colour

```css
/* Neutrals */
--surface:    #F6F7F5;  /* page background */
--raised:     #FFFFFF;  /* cards, table background */
--ink:        #14191C;  /* primary text, headings */
--ink-mid:    #545F68;  /* secondary text */
--ink-soft:   #838F99;  /* labels, placeholders, disabled */
--rule:       #E3E7E4;  /* hairline borders */
--rule-firm:  #C7CFCA;  /* emphasis borders, table header underline */

/* Brand */
--brand:      #14503C;  /* primary actions, links, active nav */
--brand-deep: #0D3628;  /* hover and pressed states */
--wash:       #EBF1EE;  /* selected rows, tinted panels */

/* Semantic */
--credit:     #14503C;  /* money in */
--debit:      #9E2B25;  /* money out */
--warn:       #8A5B00;  /* over budget, needs attention */
--warn-wash:  #FBF2E3;  /* background behind a warning */
```

### Rules

- **Never write a raw colour value** in a template or a new rule. Every colour
  comes from a token. If you need one that doesn't exist, stop and say so
  rather than inventing it.
- `--brand` and `--credit` are deliberately the same value. Money arriving is
  the product's happy path, so the brand colour *is* the positive colour. This
  is intentional; don't "fix" it by splitting them.
- `--debit` is for negative amounts only. It is not a general error or danger
  colour, and it is not for delete buttons.
- `--warn` is for states that need attention but aren't wrong — an over-budget
  category, a row that will be skipped on import.
- Three greys, and only three. Don't add a fourth.
- No gradients. No colour that isn't in this table.

---

## 3. Space, borders, elevation

```css
--space-1: 0.25rem;
--space-2: 0.5rem;
--space-3: 0.75rem;
--space-4: 1rem;
--space-5: 1.5rem;
--space-6: 2rem;
--space-7: 3rem;
--space-8: 4rem;

--radius-control: 3px;
--radius-card: 6px;
--radius-pill: 999px;

--border: 1px solid var(--rule);
--border-firm: 1px solid var(--rule-firm);

--shadow: 0 1px 2px rgba(20, 25, 28, 0.05);
```

Every margin, padding, and gap uses a space token. No `13px`, no `1.37rem`.

There is exactly one shadow, and it is nearly invisible. Use it on raised cards
only. Never on buttons, inputs, or table rows. No other elevation exists.

No transitions and no animation anywhere. The interface is static.

---

## 4. Layout

- Page content lives in `main`, `max-width: 64rem`, centred, with
  `padding: var(--space-7) var(--space-5) var(--space-8)`.
- The masthead and footer use the same max-width so their rules line up with the
  content edge.
- Prefer flexbox. Use grid only for genuine two-dimensional layouts, such as a
  budget card grid.
- Mobile: below `40rem`, the masthead stacks and tables scroll horizontally
  inside a wrapper rather than squashing. Never hide a column.

---

## 5. Components

Keep these exact class names. Existing templates already use most of them, and
renaming them turns a styling change into a markup change.

### Masthead — `.masthead`, `.wordmark`

Horizontal bar, `--border` on the bottom. The wordmark is `--font-display`,
weight 600, `--text-h2`, colour `--ink`. Nav links are `--font-ui`,
`--text-small`, `--ink-mid`; hover goes to `--ink`. The active link — the one
with `aria-current="page"` — is `--brand`, weight 500, with a 2px `--brand`
underline sitting on the masthead's bottom border.

### Page heading

`h1` in `--font-display` at `--text-h1`, weight 400, margin-bottom
`--space-5`. An optional `.eyebrow` above it uses the micro-label treatment.

### Data table — `.ledger`

The most important component in the app.

- Full width, `border-collapse: collapse`, background `--raised`.
- `thead th`: micro-label treatment, `--border-firm` underneath, padding
  `var(--space-2) var(--space-3)`.
- `tbody td`: padding `var(--space-3)`, `--border` underneath, vertical-align
  baseline.
- Row hover: background `--wash`.
- Numeric cells and their headers get `.num`: `--font-mono`, tabular figures,
  right-aligned, `white-space: nowrap`.
- Date cells get `.date`: `--font-mono`, tabular, `--ink-mid`.
- `.note` — a secondary line under a cell's main content: `--text-small`,
  `--ink-soft`, `display: block`.
- `.row-action` — a cell holding a row control: `width: 1%`, right-aligned.

### Amounts — `.positive`, `.negative`

Applied alongside `.num`. `.positive` is `--credit`, `.negative` is `--debit`.
Both weight 500. Always render money through the `money` Jinja filter; never
divide by 100 in a template.

### Stat block — `.summary`, `.stat`, `.stat-label`, `.stat-value`

`.summary` is a flex row, `gap: var(--space-7)`, wrapping. `.stat-label` uses
the micro-label treatment. `.stat-value` is `--font-mono`, `--text-figure`,
weight 500, tabular, colour `--ink` unless it carries `.positive`/`.negative`.

### Card — `.card`

New component. Background `--raised`, `--border`, `--radius-card`,
`padding: var(--space-4)`, `--shadow`. Use for budget entries, report panels,
and grouped content. A `.card-title` inside uses the micro-label treatment.

### Forms — `.entry`, `.field`, `.field.grow`

`.entry` is a horizontal flex row of fields in a `.card`, aligned to the
baseline of the controls, `gap: var(--space-3)`. `.field` is a column of label
plus input, `gap: var(--space-1)`. `.grow` flexes to fill.

Inputs and selects: `--font-ui`, `--text-body`, padding
`var(--space-2) var(--space-3)`, `--border`, `--radius-control`, background
`--raised`. On focus the border becomes `--brand`.

Every input has a `<label>` with a matching `for`/`id`.

### Buttons

| Class | Look |
| --- | --- |
| `button`, `.btn` | Background `--brand`, text `--raised`, weight 500, padding `var(--space-2) var(--space-4)`, `--radius-control`. Hover `--brand-deep`. |
| `.btn-secondary` | Transparent background, `--border-firm`, text `--ink`. Hover background `--wash`. |
| `.link-button` | Looks like a link: no background or border, `--ink-mid`, `--text-small`, underlined in `--rule`. Hover `--debit` for destructive row actions. |

### Badge — `.badge`

New component. Inline, `--radius-pill`, `--text-micro`, uppercase, letter-spacing
`0.06em`, padding `var(--space-1) var(--space-3)`. Variants: `.badge-warn`
(background `--warn-wash`, text `--warn`, `1px solid var(--warn)`), and
`.badge-neutral` (background `--wash`, text `--brand`).

Use `.badge-warn` for over-budget status. **A badge always contains a word** —
"over budget", "skipped", "uncategorised". Never a bare coloured dot.

### Supporting classes

`.hint` — muted line under a form, `--text-small`, `--ink-soft`.
`.empty` — centred empty state, `--ink-mid`, padding `var(--space-7)` vertical.
`.gap` — narrow column, `max-width: 34rem`, for placeholder pages.
`.lede` — `--text-lede`, `--ink-mid`.
`.more` — trailing "see everything →" link, `--text-small`, `--brand`.

### Links and focus

Body links are `--brand` with `text-decoration-color: var(--rule)` and
`text-underline-offset: 3px`; hover brings the underline to `currentColor`.

```css
:focus-visible {
  outline: 2px solid var(--brand);
  outline-offset: 2px;
}
```

Never remove it. A control with a custom focus style still needs a visible one.

---

## 6. Accessibility

- **Never encode meaning in colour alone.** Over budget, error, skipped, warning
  — each needs a word or a label next to the colour. A red number on its own is
  not a status. This is what `.badge` exists for.
- Contrast against `--surface`, measured:

  | Token | Ratio | Use |
  | --- | --- | --- |
  | `--ink` | 16.5:1 | Anything |
  | `--brand` | 8.7:1 | Anything |
  | `--debit` | 6.9:1 | Anything |
  | `--ink-mid` | 6.1:1 | Anything |
  | `--ink-soft` | 3.1:1 | **Labels and decorative text only** |

  `--ink-soft` fails AA for body text. That's why it's restricted to micro-labels
  and placeholders. Never use it for content someone has to read.
- One `h1` per page, `h2` for sections, no skipped levels, no fake headings made
  from styled paragraphs.
- Tables use a real `<thead>` with `<th>` cells.
- Nav links carry `aria-current="page"` on the active page. Adding a page to the
  nav means adding that conditional.
- A control that destroys data says what it destroys.
- No emoji and no icon font. The single `→` in the app is a literal character.

---

## 7. Implementation

- Everything lives in `src/ledger/static/app.css`. No `<style>` blocks, no
  `style="..."` attributes, no second stylesheet.
- Structure the file in this order: `:root` tokens, reset, base elements,
  layout, components, utilities. Section comments in the existing format:

  ```css
  /* Data table -------------------------------------------------------------- */
  ```

- Templates extend `base.html` and fill `{% block content %}`. Pass `title` in
  the context — it drives the `<title>` element and the nav's active state.
- Styling changes never change behaviour. No route changes, no repository
  changes, no template logic beyond adding classes and wrapper elements.

---

## Before you call it done

- [ ] Font link added to `base.html`; all three families in use
- [ ] Headings are the serif; every figure is mono with tabular numerals
- [ ] No raw colour values anywhere in the diff — tokens only
- [ ] All spacing from the scale
- [ ] `--debit` used only for negative amounts; `--warn` for attention states
- [ ] Every warning or status carries a word, not just a colour
- [ ] One shadow, on cards only; no transitions or animation
- [ ] Focus ring visible on every interactive element
- [ ] Active nav link styled and carrying `aria-current`
- [ ] Every page checked: dashboard, transactions, categories, budgets, reports,
      and the not-built placeholders
- [ ] Page still works with the font link removed
- [ ] `make check` still green — behaviour unchanged
````

</details>

<details>
<summary><code>.mcp.json.example</code></summary>

**`.mcp.json.example`**

```json
{
  "_comment": "Copy to .mcp.json (git-ignored) during the MCP lesson, then restart dcode. Project-level servers prompt for trust on first run.",
  "mcpServers": {
    "ledger-db": {
      "command": "uvx",
      "args": ["mcp-server-sqlite", "--db-path", "./ledger.db"],
      "allowedTools": ["read_query", "list_tables", "describe_table"]
    },
    "docs-langchain": {
      "type": "http",
      "url": "https://docs.langchain.com/mcp"
    },
    "playwright": {
      "_note": "Optional, for the final exercise. Needs Node and will download a browser on first run.",
      "command": "npx",
      "args": ["-y", "@playwright/mcp@latest"]
    }
  }
}
```

</details>

---

## Checklist

- [ ] Un goal convierte un objetivo medible en criterios de aceptación que revisas (Accept/Edit/Revise/Cancel) y que persisten: el trabajo se califica frente a ellos.
- [ ] `/goal amend|pause|resume|show|clear|model|max-iterations`; `/rubric` cuando ya conoces los criterios.
- [ ] Vigila criterios que faltan o son vagos al revisar el borrador.
- [ ] Una skill es un directorio con `SKILL.md`; solo el frontmatter (`name`, `description`) se carga siempre; se carga sola o con `/skill:<nombre>`.
- [ ] MCP: servidores configurados en `.mcp.json` bajo `mcpServers`; `/mcp` comprueba la conexión.
- [ ] Un hook = evento + comando, determinista (`hooks.json`).
- [ ] Plugin = paquete de skills/MCP/hooks/comandos/agentes; marketplace = catálogo (repositorio git). Habilitar un plugin es consentir todo lo que contiene.


## Siguiente

03-Subagentes-y-dcode-en-la-empresa.md

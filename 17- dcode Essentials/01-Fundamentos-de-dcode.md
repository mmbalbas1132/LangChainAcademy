# dcode Essentials (parte 1) · Bienvenida y fundamentos

> **Curso:** dcode Essentials · Deep Agents Code (LangChain Academy)
> **Fuentes:** lecciones oficiales en texto (páginas de `langchain-ai.github.io/lca-lessons/dcode/`, incrustadas en la plataforma) y repositorio público `langchain-ai/lca_dcode` (commit `91e82f6`, la aplicación Ledger). Página: https://academy.langchain.com/courses/take/dcode-essentials
> **Nota de fidelidad:** el curso se imparte con **lecciones en texto**, cada una con uno o dos vídeos de Descript cuyo enlace se indica pero **sin transcripción accesible** (no se resumen); «Course Introduction» y «Course Conclusion» son solo vídeo. Se traduce la **versión en texto**. Los comandos, prompts y bloques de código van **sin modificar** (los prompts se dejan en inglés porque se pegan en dcode). Las imágenes no se incluyen (se anota una breve descripción). Los bloques que en la lección están plegados («click to expand») aquí aparecen desplegados y señalados. Las erratas del original se conservan en el código y se corrigen en la traducción de la prosa. El curso no tiene cuestionarios; la encuesta final no se incluye. **No he ejecutado dcode ni Ledger: todo procede del texto de las lecciones y del repositorio.**

## Introducción

Qué es un agente de programación y dcode, instalación y primeras sesiones; los comandos de uso diario (`/auth`, `/model`, trazado, contexto, modos de aprobación); y los dos primeros laboratorios sobre la aplicación Ledger (arreglar un error de céntimos, categorías y búsqueda). Contiene 2 textos: «Welcome to dcode» y «dcode Essentials».

**Ideas clave**
- Un agente de programación es un LLM en bucle con herramientas sobre tus archivos y tu shell: pides resultados, y la cuestión es el control.
- dcode es un agente de terminal de código abierto sobre el Deep Agents SDK; funciona con cualquier LLM con llamadas a herramientas (en Windows, bajo WSL).
- `/auth` guarda credenciales (modelos, Tavily, LangSmith); `/install <provider>` añade integraciones; `/model` y `/effort` cambian de modelo conservando la conversación.
- `/context` y `/tokens` muestran el uso de la ventana; `/offload` resume y guarda lo antiguo; `/clear` empieza un hilo nuevo.
- Modos de aprobación: Manual (por defecto), Auto (`-y`), YOLO (`--yolo`); Shift+Tab alterna Manual/Auto.
- Lecturas sin pregunta (`ls`, `read_file`, `glob`, `grep`); escritura, ejecución, web y subagentes piden aprobación.
- En el modo Auto el criterio debe ir en el prompt: no hay paso que rechazar.

> Del repositorio `lca_dcode` (aplicación Ledger) se incluyen solo los archivos que las lecciones mencionan explícitamente. El resto (rutas, plantillas, migración, semillas…) no se reproduce. Estructura según el README: `src/ledger/` (código), `tests/`, `scripts/seed.py`, `course/` (skill y subagente del curso).

---

## Te damos la bienvenida a dcode

🎥 *Vídeo de la lección (Descript; sin transcripción accesible, no se resume):* https://share.descript.com/embed/MZKzs9kzTDR

### ¿Qué es un agente de programación?

Un agente de IA es un modelo de lenguaje grande ejecutándose en bucle, con acceso a herramientas que realizan acciones. Los agentes de programación (coding agents) son agentes cuyas herramientas se especializan en trabajar con código. Por ejemplo, pueden tener herramientas como `read_file` y `write_file`.

Una ventana de chat, como Claude o ChatGPT, te escribirá encantada una función en código, pero tú todavía tienes que pegar el código en tu sistema, ejecutarlo e informar al chat de lo que falló. Un agente de programación trabaja directamente con tu código base: lee tus archivos, escribe en ellos, ejecuta tu suite de pruebas, lee el fallo y lo intenta de nuevo.

*(Imagen: dos paneles. A la izquierda, una ventana de chat: LLM, luego TÚ, luego tus archivos apilados verticalmente, con tú pasando código hacia abajo e informando de errores hacia arriba. A la derecha, un agente de programación: el LLM está en un bucle de llamadas a herramientas conectado directamente a tus archivos, y tú a un lado solo aprobando.)*

Con los agentes de programación pides resultados en lugar de fragmentos. Prompts como «haz que este test pase» y «añade paginación a este endpoint» bastan por sí solos. El agente averigua qué archivos abrir y qué comandos ejecutar.

Por eso el tema de interés con los agentes de programación es el **control**: controlar lo que el agente puede hacer sin preguntar, controlar lo que el agente sabe de tu proyecto y controlar cómo compruebas su trabajo.

### ¿Qué es dcode?

**Deep Agents Code** (`dcode`) es un agente de programación de terminal de código abierto construido sobre el [Deep Agents SDK](https://docs.langchain.com/oss/python/deepagents/overview).

* **Funciona con cualquier LLM con llamadas a herramientas.** OpenAI, Anthropic y Google funcionan de serie; Groq, Fireworks, Bedrock, Ollama y cualquier otro que LangChain soporte están a un `/install` de distancia. Puedes cambiar de proveedor a mitad de sesión y conservar la conversación. El cambio de modelo te permite elegir el mejor modelo para la tarea.
* **Las skills moldean el comportamiento bajo demanda.** Directorios reutilizables de experiencia que el agente carga solo cuando la tarea encaja.
* **Los controles de aprobación filtran la ejecución.** Las acciones de lectura son automáticas; las de escritura y ejecución quedan, por defecto, a la espera de tu aprobación.

> `dcode` no tiene soporte oficial en Windows. Los usuarios de Windows deben ejecutarlo bajo [WSL](https://learn.microsoft.com/windows/wsl/install).

### ¿Por qué un agente de terminal?

`dcode` es un agente de programación basado en terminal. Al vivir en la terminal, **opera en el mismo entorno donde están sus herramientas**. Herramientas como `git`, `pytest`, linters y `curl` las hereda el agente a través del shell, sin escribir ninguna integración para ellas. Esto permite que un agente de programación ejecute comandos y pruebas por sí solo, lea los resultados y haga correcciones de forma autónoma hasta que considere que la tarea está completa.

Además, el directorio de trabajo es el proyecto; el agente tiene acceso directo a los archivos que necesita, así que puede abrir lo que haga falta por sí mismo, lo que significa que nunca necesitas pegar el contenido de archivos en un prompt.

Los agentes de terminal también son inspeccionables: todo lo importante aparece como un diff que apruebas o un comando que ves ejecutarse, lo que te permite tener el control.

---

### Instálalo

`dcode` se puede instalar con un comando curl:

```bash
curl -LsSf https://langch.in/dcode | bash
dcode
```

o clonando el [código fuente](https://github.com/langchain-ai/deepagents).

```bash
git clone https://github.com/langchain-ai/deepagents.git
cd deepagents/libs/code
```

### Añade una clave de proveedor

`dcode` necesita credenciales de al menos un proveedor de modelos. Dentro de la sesión:

```text
/auth
```

Aparecerá una lista de proveedores. Elige uno, pega la clave y se guarda para reutilizarla en todas las sesiones futuras.

OpenAI, Anthropic y Google Gemini no necesitan nada más que la clave. Los demás proveedores necesitan antes su paquete de integración, del que se encarga `/install <provider>`.

### Tu primer prompt

Enviemos nuestro primer prompt a `dcode`:

```text
Write a Python script that prints the first 10 digits of pi.
```

Observa lo que ocurre. Es probable que `dcode` haga algunas o todas de las siguientes cosas:

1. **Lee antes de escribir.** Puede ejecutar `ls` o abrir un archivo para ver dónde encaja un script. Las herramientas de solo lectura se ejecutan sin preguntarte.
2. **Te pide verificar un diff.** Crear el archivo con `write_file` requiere tu aprobación, así que `dcode` se detiene, te muestra exactamente lo que quiere escribir y espera.
3. **Prueba la ejecución del archivo.** Puede intentar ejecutarlo con `python`, y te pedirá aprobación para ello.

---

### Resumen

* Un **agente de programación** es un LLM en bucle con herramientas que llegan a tus archivos reales y a tu shell real: por eso pides resultados, no fragmentos, y las preguntas interesantes pasan a ser de control.
* **`dcode`** es un agente de programación de terminal de código abierto sobre el Deep Agents SDK: cualquier LLM con llamadas a herramientas, memoria persistente, skills bajo demanda y control de aprobaciones.
* Un agente de **terminal** hereda las herramientas de la terminal, trata el directorio de trabajo como el proyecto y sigue siendo inspeccionable.

🎥 *Vídeo de la lección (Descript; sin transcripción accesible, no se resume):* https://share.descript.com/embed/mh6oSdUWPpe

### Lo que vas a construir

A lo largo de los seis laboratorios de este módulo terminarás una aplicación real, usando un agente de programación para hacer el trabajo.

La aplicación es **Ledger**, un registro personal de gastos. Ledger tiene como página de inicio un panel que muestra las transacciones recientes, además de una página dedicada de transacciones que muestra las 200 más recientes.

*(Imagen: el panel de Ledger: un total acumulado, la actividad reciente y la barra de navegación.)*

A Ledger todavía le faltan algunas pestañas y funciones por implementar. A lo largo de los laboratorios, irás mejorando Ledger.

### Cómo funcionan los prompts

Los laboratorios describirán qué función implementar o qué error corregir. Para sacar el máximo partido, intenta determinar qué prompt o comando deberías darle a `dcode`. Si te atascas, habrá un prompt disponible que puedes copiar y pegar. Asegúrate de leer primero el prompt, porque **el prompt es la especificación**.

---

### Parte 1 — Preparación y orientación

#### Instala y ejecuta Ledger

Necesitas [uv](https://docs.astral.sh/uv/) y Python 3.11+. Clona el repositorio de Ledger:

```bash
git clone https://github.com/langchain-ai/lca_dcode.git
```

Luego instala las dependencias, genera los datos y levanta el sitio:

```bash
cd lca_dcode
make install
make seed
make test
make dev
```

`make seed` genera 228 transacciones a lo largo de ocho meses de historial. `make dev` sirve la aplicación en `http://127.0.0.1:8000`.

Ahora, inicia dcode desde el directorio del repositorio:

```bash
cd lca_dcode
dcode
```

#### Explora la aplicación

Antes de tocar nada, dedica unos minutos a la aplicación en ejecución en `http://127.0.0.1:8000`. Haz clic en cada elemento de la barra de navegación. **Categories** y **Reports** son marcadores de posición que construirás en laboratorios posteriores.

Luego ve a la pestaña **transactions** y añade una transacción propia.

*(Imagen: la página de transacciones de Ledger: el formulario para añadir una transacción sobre una lista de transacciones recientes.)*

#### Pide a dcode que te oriente

Pide a `dcode` que explique el código base *antes* de pedirle que cambie nada:

```text
Walk me through how a transaction gets from the web form into the database.
Which files are involved, and in what order?
```

Lee la respuesta, luego abre los archivos que nombra y sigue el orden que describe.

---

### Parte 2 — Encuentra el error

Algunos valores de transacciones se procesan incorrectamente; el valor introducido difiere del que aparece en la base de datos.

Ve a la pestaña **transactions** y añade la siguiente transacción: **Smoothie: -4.35**.

*(Imagen: añadir una transacción «Smoothie: -4.35».)*

Fíjate en que, tras hacer clic en **Add**, el importe de la transacción aparece en la tabla con el valor incorrecto **-4.34**.

*(Imagen: la lista de transacciones con la entrada Smoothie guardada como -4.34 en lugar de -4.35.)*

Puedes verificar que la propia base de datos contiene el valor incorrecto:

```bash
sqlite3 ledger.db "SELECT description, amount_cents FROM transactions ORDER BY id DESC LIMIT 5"
```

Este problema ocurre también con otros valores. También puedes probar **129.95**, que pasa a **129.94**, y **1050.10**, que pasa a **1050.09**.

**El error observado**: algunas transacciones parecen salir un céntimo desviadas. Ledger guarda el dinero como **céntimos enteros**, nunca como float, y algo en el camino de entrada no lo respeta.

---

### Parte 3 — Corrige el error

Con `dcode` en marcha, describe el error observado y pídele que lo corrija.

**Prompt sugerido** (en el original está plegado, «click to expand»):

```text
Amounts entered in the web form are sometimes a cent off. Fix it.
```

`dcode`, usando sus capacidades de búsqueda de archivos y patrones, debería diagnosticar el problema: ¡`int(float(cleaned) * 100)` trunca en lugar de redondear!

`dcode` puede hacer una o varias de las siguientes cosas para corregir el error:

1. Editar la función `parse_amount_to_cents` en `money.py`.
2. Escribir y ejecutar pruebas para verificar que el error está resuelto.

**Ejemplo de ejecución de dcode** (plegado en el original): *(imagen de una ejecución de ejemplo.)*

### Referencias

* [Visión general de Deep Agents Code](https://docs.langchain.com/oss/deepagents/code/overview)
* [Quickstart](https://docs.langchain.com/oss/deepagents/code/quickstart)
* [Proveedores de modelos](https://docs.langchain.com/oss/deepagents/code/providers)
* [Documentación de uv](https://docs.astral.sh/uv/)

### Siguiente

A continuación: los comandos que usarás a diario. Elegir un proveedor, cambiar de modelo, gestionar el contexto y controlar la autonomía del agente.

---

## Fundamentos de dcode

🎥 *Vídeo de la lección (Descript; sin transcripción accesible, no se resume):* https://share.descript.com/embed/NjLMdWuy50c

Esta lección cubre las acciones y comandos de uso frecuente: elegir un proveedor, cambiar de modelo, ver lo que hizo el agente, mantener bajo control la ventana de contexto y decidir cuánto puede hacer sin preguntar.

### Proveedores y credenciales: `/auth`

A diferencia de muchos otros agentes de programación, `dcode` no está atado a un único proveedor de modelos. Funciona con cualquier LLM con llamadas a herramientas. Para configurar un modelo, usa el comando `/auth`, donde puedes elegir un modelo y proporcionar claves de API.

```text
/auth
```

Las claves se guardan en un gestor de credenciales y se reutilizan entre sesiones, así que es un trabajo que se hace una vez por proveedor, no una vez por sesión.

Usa `/auth` también para gestionar claves de servicios que no son proveedores de modelos, como **Tavily** para búsqueda web y **LangSmith** para el trazado.

OpenAI, Anthropic y Google Gemini vienen listos para usar. Todo lo demás necesita su paquete de integración de LangChain, que se instala sin salir de la sesión:

```text
/install groq
```

Ejecuta `/install` sin argumento para ver los extras válidos.

### Cambiar de modelo: `/model`

Cuando tengas más de un proveedor configurado, usa el comando `/model`, que abre un selector interactivo de modelos:

```text
/model
```

*(Imagen: el selector interactivo de modelos de dcode, con modelos recientes y por proveedor y el modelo actual resaltado.)*

También puedes ir directamente a un modelo con el formato `provider:model-name`:

```text
/model anthropic:claude-opus-4-8
/model openai:gpt-5.5
```

Relacionado, usa `/effort` para fijar el esfuerzo de razonamiento en los modelos que lo admiten.

Tu conversación sobrevive al cambio de modelo y de nivel de esfuerzo. Esto significa que puedes empezar una tarea con un modelo y terminarla con otro sin perder el hilo.

También puedes fijar un modelo al lanzar o convertir uno en tu predeterminado permanente:

```bash
dcode --model anthropic:claude-opus-4-8     # this session only
dcode --default-model openai:gpt-5.5        # every future session
```

### Trazado con LangSmith

El agente te dirá lo que hizo, pero una traza *muestra* lo que *realmente hizo*. Las trazas contienen cada llamada al modelo y a herramientas, los argumentos, los recuentos de tokens y estadísticas de latencia. El trazado de LangSmith con dcode se puede configurar desde el panel `/auth`.

```text
/auth
```

Añade tu clave de API de LangSmith. El trazado se activa en el siguiente arranque y permanece activo entre sesiones.

Para ver una traza, usa el comando `/trace`, que la abre en LangSmith.

### Gestionar el contexto

El **contexto** es todo lo que el modelo puede ver cuando decide qué hacer a continuación. Es una ventana finita que contiene el prompt de sistema, los archivos que leyó el agente, todos los resultados de herramientas y aprobaciones, y las tareas que describes. El contexto puede verse como un presupuesto. Dos comandos ayudan a verlo en dcode:

```text
/context     # opens a color-coded report: model capacity, usage by category, headroom
/tokens      # prints the same breakdown as text, into the transcript
```

Tener el contexto lleno perjudica el rendimiento y aumenta el coste, así que conviene tener una forma de gestionarlo:

* **`/offload`** (alias `/compact`) resume los mensajes más antiguos y escribe los originales en almacenamiento, dejando un marcador en su lugar. El historial no desaparece: el agente puede ir a leer el archivo descargado si resulta que necesita algo. Úsalo cuando la conversación es larga pero sigue siendo relevante.
* **`/clear`** borra la conversación y empieza un hilo nuevo. Úsalo cuando pases a un trabajo no relacionado. La conversación se reinicia, pero la memoria, las skills y la configuración permanecen.

*(Imagen: una ventana de contexto como barra horizontal llena de prompt de sistema, archivos leídos por el agente, tráfico de aprobaciones y la tarea. Tras /offload, el medio se sustituye por un breve resumen y los originales pasan a un archivo que el agente puede volver a leer. Tras /clear solo queda el prompt de sistema.)*

> **TODO (nota que aparece así en el texto original):** Si decides no gestionar el contexto manualmente, `dcode` realizará automáticamente su propia gestión de contexto para mantener tu sesión eficiente.

### Modos de aprobación

Por defecto, `dcode` ejecuta algunas herramientas por sí solo y se detiene a preguntar por otras.

Las acciones que cambian algo, como `write_file`, `edit_file` o `web_search`, se llaman **acciones con control de aprobación (gated actions)**. `dcode` puede detenerse y esperar aprobación antes de ejecutarlas. Otras acciones de **solo lectura**, como `ls` y `grep`, no se detienen y se ejecutan sin aprobación.

|  | Herramientas | Comportamiento |
| --- | --- | --- |
| **Solo lectura** | `ls`, `read_file`, `glob`, `grep` | Se ejecutan siempre sin preguntar |
| **Con aprobación** | `write_file`, `edit_file`, `delete` | Pregunta — modificación de archivos |
| **Con aprobación** | `execute` | Pregunta — comandos de shell |
| **Con aprobación** | `web_search`, `fetch_url` | Pregunta — peticiones web salientes |
| **Con aprobación** | `task` | Pregunta — delegar en un subagente |

`dcode` tiene tres **modos de aprobación** que te permiten elegir cuánto control quieres.

| Modo | Cómo activarlo | Qué hace |
| --- | --- | --- |
| **Manual** | por defecto | Pregunta antes de cada acción con aprobación |
| **Auto** | `-y` / `--auto-approve` | Aprueba las acciones rutinarias; pide al modelo que revise lo dudoso; vuelve a ti tras denegaciones repetidas |
| **YOLO** | `--yolo` | Ejecuta las acciones con aprobación sin ninguna revisión |

`Shift+Tab` (o `Ctrl+T`) alterna entre Manual y Auto a mitad de sesión.

*(Imagen: las herramientas de solo lectura pasan directamente a ejecutarse. Las herramientas con aprobación se detienen en una puerta antes de ejecutarse. Debajo, los tres modos describen lo que hace la puerta: Manual te pregunta siempre, Auto deja pasar las acciones rutinarias y hace que el modelo revise el resto, YOLO nunca pregunta.)*

### Resumen

* **`/auth`** guarda las credenciales de proveedores de modelos y de servicios como Tavily y LangSmith, una vez, entre sesiones. **`/install <provider>`** añade un paquete de integración.
* **`/model`** cambia de modelo a mitad de sesión y tu conversación te acompaña. `--default-model` fija una elección permanente.
* El **trazado de LangSmith** se activa añadiendo una clave con `/auth`; `/trace` abre el hilo actual.
* **`/tokens`** y **`/context`** muestran en qué se gasta la ventana. **`/offload`** resume y almacena mensajes antiguos (recuperables); **`/clear`** empieza un hilo nuevo. Los archivos en disco sobreviven a ambos.
* Las **acciones con aprobación** son `write_file`, `edit_file`, `delete`, `execute`, `web_search`, `fetch_url` y `task`. `ls`, `read_file`, `glob` y `grep` nunca preguntan.
* **Manual / Auto / YOLO** eligen cómo se revisan esas puertas.

🎥 *Vídeo de la lección (Descript; sin transcripción accesible, no se resume):* https://share.descript.com/embed/jZqNsnE9l9u

En este laboratorio construirás dos funciones en Ledger: la gestión de categorías y la búsqueda de transacciones.

---

### Parte 1 — Construir la función de categorías

#### Por qué existen las categorías

Una categoría es una etiqueta en una transacción que responde a «¿qué tipo de gasto fue este?». Te permite agrupar tipos similares de transacciones.

*(Imagen: ejemplo de una transacción de fecha 2026-08-13 con descripción `Flowers` e importe `-$25.91`, con la categoría `Gifts`.)*

Ledger incluye doce, divididas por **tipo (kind)**:

| Tipo | Categorías |
| --- | --- |
| `income` | Salary, Freelance |
| `expense` | Rent, Groceries, Restaurants, Transit, Utilities, Health, Subscriptions, Travel, Home, Gifts |

Algunos ejemplos de transacciones y sus categorías:

| Descripción | Importe | Categoría |
| --- | --- | --- |
| Berkeley Bowl | -$62.40 | Groceries |
| Blue Bottle | -$6.75 | Restaurants |
| BART fare | -$5.70 | Transit |

#### Lo que las categorías necesitan hacer

Estos son los requisitos que queremos de la función de categorías:

| Requisito | Detalle |
| --- | --- |
| **Operaciones** | Poder listar, crear, renombrar y borrar categorías |
| **Campos** | Las categorías deben tener un nombre y un tipo (kind) que sea `expense` o `income` |
| **Unicidad** | Los nombres son únicos. Un duplicado devuelve un **409**, no un 500 |
| **Borrado** | Borrar una categoría *no* debe borrar sus transacciones; simplemente quedan sin categoría |
| **Conexión** | Una vez que funcione, el formulario de añadir transacción en `/transactions` necesita un selector de categoría |

Las categorías deben tener la misma forma que ya tienen las transacciones: páginas HTML *y* una API JSON en `/api/categories`, coherentes entre sí.

#### Objetivo final

Al final de este laboratorio, aspira a tener una pestaña de categorías parecida a esta:

*(Imagen: la página de categorías terminada.)*

Y la página de transacciones debería tener un selector de categorías:

*(Imagen: el selector de categorías.)*

#### Mira lo que falta

Nada de eso es accesible desde la aplicación en su estado actual. Visita la pestaña `categories` y verás un marcador de posición.

*(Imagen: página de categorías sin implementar.)*

Ya hay dos cosas esperándote en el repositorio:

* `src/ledger/repositories/categories.py` — esqueletos (stubs), con el contrato en cada docstring.
* `tests/test_categories_api.py` — los tests están escritos y omitidos tras un `pytestmark`.

La tabla `categories` ya está preparada en la base de datos. Solo queda implementar la función. Los tests de `test_categories_api.py` se omiten ahora al ejecutar `make test`; comenta la siguiente línea para que se ejecuten:

```python
pytestmark = pytest.mark.skip(reason="Category management is not built yet")
```

#### Constrúyelo

Para construirlo, le daremos a `dcode` un prompt que especifique todos nuestros requisitos. **Cualquier requisito que omitas, el agente no lo sabrá.**

Ten `dcode` en marcha:

```bash
cd lca_dcode
dcode
```

**Asegúrate de que `dcode` esté en modo Manual para esta parte.**

Luego elabora tu mejor prompt con los requisitos necesarios para la página de categorías y entrégaselo a `dcode`.

**Prompt sugerido** (plegado en el original):

```text
Transactions can be filed under a category but there's no way to manage categories from the app. The categories tab is unfinished.

Help build it out:
- The categories tab should allow me to list, create, rename, and delete categories.
- a category has a name and a kind, where kind is either "expense" or "income"
- names are unique; a duplicate should come back as a 409 error.
- deleting a category must not delete its transactions - they just become uncategorized.
- once this works, the add-transaction form on the transactions tab needs a category picker.

@src/ledger/repositories/categories.py has stubs with the contract in the docstrings.
@tests/test_categories_api.py has the tests already written and skipped, remove the skip marks and make them pass.
```

#### Cuenta tus aprobaciones

Mientras `dcode` se ejecuta, te pedirá aprobación *numerosas* veces, a menudo para editar archivos.

**Lleva la cuenta de cuántas veces tienes que responder.** Cada vez que el agente se detenga y pida aprobación, mira qué intenta hacer y aprueba o rechaza según corresponda.

No te sorprendas si tienes que aprobar 20 o más acciones: construir esta función toca unos ocho archivos: repositorio, esquemas, router, registro en `main.py`, una plantilla, un enlace de navegación, el formulario de transacciones y los tests.

---

### Parte 2 — Búsqueda, en modo Auto

#### Activa Auto

Inicia una sesión nueva:

```bash
dcode
```

Cambia al modo **Auto** con `SHIFT+TAB`.

#### Lo que la búsqueda necesita hacer

La pestaña `transactions` muestra solo las 200 transacciones más recientes, y no hay forma de encontrar nada más antiguo. No puedes ver algunas transacciones de principios de enero.

Estos son los requisitos que queremos de la función de transacciones mejorada:

| Requisito | Detalle |
| --- | --- |
| **Paginación** | La tabla de transacciones debe admitir paginación con 100 filas por página |
| **Búsqueda** | Texto libre, comparando con *ambos* campos: descripción y nota |
| **Dónde se ejecuta** | En la consulta SQL — **no** en Python tras traer las filas |
| **Tests** | Escritos sobre la marcha |

#### Objetivo final

La búsqueda debería aparecer en la pestaña de transacciones, y al proporcionar una consulta debería filtrarse la tabla:

*(Imagen: la función de búsqueda de transacciones.)*

La paginación debería estar disponible ahora en la tabla de transacciones (probablemente al final):

*(Imagen: paginación de la tabla de transacciones.)*

#### Constrúyelo

De nuevo, intenta elaborar tu mejor prompt con los requisitos necesarios y entrégaselo a `dcode`.

**Prompt sugerido** (plegado en el original):

```text
The transactions tab shows the 200 most recent rows and there's no way to find
anything older than that. I want to be able to access all the data.

Add pagination to the table such that each page has 100 rows.

Add a free-text search across both the description and the note fields. The search must occur in the SQL query, not in Python after fetching the rows.

Write tests as you go.
```

Luego déjalo correr. No intervengas a menos que claramente se esté desviando. Fíjate en el fuerte contraste en la cantidad de veces que `dcode` se detiene y pide tu aprobación. Idealmente, `dcode` debería detenerse 0 veces para esta función.

> En modo Manual, si `dcode` hubiera decidido escribir un filtro del lado de Python, habrías podido detectarlo y rechazarlo antes de que se escribiera. En modo Auto no hubo ningún paso que rechazar, así que **el criterio tuvo que pasar al prompt**, y confiamos en que dcode siga el prompt completo.

---

### Referencias

* [Credenciales de proveedores](https://docs.langchain.com/oss/deepagents/code/credentials)
* [Proveedores de modelos](https://docs.langchain.com/oss/deepagents/code/providers)
* [Modos de aprobación](https://docs.langchain.com/oss/deepagents/code/approval-modes)
* [Referencia de comandos](https://docs.langchain.com/oss/deepagents/code/cli-reference)
* [Trazar con LangSmith](https://docs.langchain.com/oss/deepagents/code/quickstart#trace-with-langsmith)

### Siguiente

Ya puedes dirigir al agente turno a turno. A continuación: cómo decirle qué significa «hecho» antes de que empiece, y hacer que califique su propio trabajo frente a eso.

---

## Código fuente del repositorio

<details>
<summary><code>src/ledger/money.py</code></summary>

**`src/ledger/money.py`**

```python
"""Money helpers.

Every amount in this codebase is an integer number of cents. Negative means
money out, positive means money in. See .deepagents/AGENTS.md.
"""

from __future__ import annotations


def parse_amount_to_cents(text: str) -> int:
    """Turn a user-typed amount like "12.50" or "-8.15" into cents."""
    cleaned = text.strip().replace("$", "").replace(",", "")
    if not cleaned:
        raise ValueError("amount is required")
    return int(float(cleaned) * 100)


def format_cents(cents: int) -> str:
    """Render cents for display: 1250 -> "$12.50", -815 -> "-$8.15"."""
    sign = "-" if cents < 0 else ""
    whole, part = divmod(abs(cents), 100)
    return f"{sign}${whole:,}.{part:02d}"
```

</details>

<details>
<summary><code>src/ledger/repositories/categories.py</code></summary>

**`src/ledger/repositories/categories.py`**

```python
"""Data access for categories.

NOT IMPLEMENTED. The categories table exists and transactions already point at
it, but nothing in the app can create, rename, or delete a category yet.

The signatures below are the contract the rest of the app expects. Fill them in
following the patterns in transactions.py.
"""

from __future__ import annotations

import sqlite3
from typing import Any

_NOT_BUILT = "Category management is not built yet."


def list_categories(conn: sqlite3.Connection) -> list[dict[str, Any]]:
    """Return every category ordered by name."""
    raise NotImplementedError(_NOT_BUILT)


def get_category(conn: sqlite3.Connection, category_id: int) -> dict[str, Any] | None:
    """Return one category, or None if it doesn't exist."""
    raise NotImplementedError(_NOT_BUILT)


def create_category(conn: sqlite3.Connection, *, name: str, kind: str) -> dict[str, Any]:
    """Insert a category.

    `kind` is either "expense" or "income" — the CHECK constraint in
    001_initial.sql enforces that. Names are unique; a duplicate should surface
    as a 409 at the router, not a 500.
    """
    raise NotImplementedError(_NOT_BUILT)


def update_category(conn: sqlite3.Connection, category_id: int, **fields: Any) -> dict[str, Any] | None:
    """Rename a category or change its kind. Returns None if it doesn't exist."""
    raise NotImplementedError(_NOT_BUILT)


def delete_category(conn: sqlite3.Connection, category_id: int) -> bool:
    """Delete a category. Returns True if a row was removed.

    Transactions in that category are not deleted — the foreign key is
    ON DELETE SET NULL, so they become uncategorised.
    """
    raise NotImplementedError(_NOT_BUILT)
```

</details>

<details>
<summary><code>tests/test_categories_api.py</code></summary>

**`tests/test_categories_api.py`**

```python
"""Specs for category management.

These are skipped because the feature doesn't exist yet. Remove the skip marks
as you build it — they're your definition of done.

This is the only feature in the course that ships with tests. For everything
after it, writing them is part of the work.
"""

import pytest

pytestmark = pytest.mark.skip(reason="Category management is not built yet")


def test_categories_page_lists_categories(client):
    client.post("/api/categories", json={"name": "Groceries", "kind": "expense"})

    response = client.get("/categories")

    assert response.status_code == 200
    assert "Groceries" in response.text


def test_create_category(client):
    response = client.post("/api/categories", json={"name": "Groceries", "kind": "expense"})

    assert response.status_code == 201
    assert response.json()["name"] == "Groceries"
    assert response.json()["kind"] == "expense"


def test_duplicate_name_is_a_conflict(client):
    client.post("/api/categories", json={"name": "Groceries", "kind": "expense"})

    response = client.post("/api/categories", json={"name": "Groceries", "kind": "expense"})

    assert response.status_code == 409


def test_invalid_kind_is_rejected(client):
    response = client.post("/api/categories", json={"name": "Groceries", "kind": "sideways"})

    assert response.status_code == 422


def test_rename_a_category(client):
    created = client.post("/api/categories", json={"name": "Food", "kind": "expense"}).json()

    response = client.patch(f"/api/categories/{created['id']}", json={"name": "Groceries"})

    assert response.status_code == 200
    assert response.json()["name"] == "Groceries"


def test_deleting_a_category_uncategorises_its_transactions(client):
    category = client.post("/api/categories", json={"name": "Groceries", "kind": "expense"}).json()
    transaction = client.post(
        "/api/transactions",
        json={
            "occurred_on": "2026-07-01",
            "description": "Berkeley Bowl",
            "amount_cents": -7422,
            "category_id": category["id"],
        },
    ).json()

    assert client.delete(f"/api/categories/{category['id']}").status_code == 204

    remaining = client.get(f"/api/transactions/{transaction['id']}").json()
    assert remaining["category_id"] is None


def test_transactions_can_be_filed_under_a_category(client):
    category = client.post("/api/categories", json={"name": "Groceries", "kind": "expense"}).json()

    created = client.post(
        "/api/transactions",
        json={
            "occurred_on": "2026-07-01",
            "description": "Berkeley Bowl",
            "amount_cents": -7422,
            "category_id": category["id"],
        },
    )

    assert created.status_code == 201
    assert created.json()["category_name"] == "Groceries"
```

</details>

<details>
<summary><code>Makefile</code></summary>

**`Makefile`**

```makefile
.PHONY: install dev test lint fmt seed reset check

install:          ## Create the venv and install everything
	uv sync --extra dev

dev:              ## Run the app at http://127.0.0.1:8000
	uv run uvicorn ledger.main:app --reload

test:             ## Run the test suite
	uv run pytest

lint:             ## Check formatting and lint rules
	uv run ruff check .
	uv run ruff format --check .

fmt:              ## Fix formatting and autofixable lint errors
	uv run ruff format .
	uv run ruff check --fix .

seed:             ## Create ledger.db and fill it with sample data
	uv run python scripts/seed.py

reset:            ## Delete the database and reseed from scratch
	rm -f ledger.db
	$(MAKE) seed

check: lint test  ## What "done" means before you hand work back
```

</details>

<details>
<summary><code>pyproject.toml</code></summary>

**`pyproject.toml`**

```toml
[project]
name = "ledger"
version = "0.1.0"
description = "A small personal expense tracker. Intentionally unfinished."
requires-python = ">=3.11"
dependencies = [
    "fastapi>=0.115",
    "uvicorn[standard]>=0.30",
    "jinja2>=3.1",
    "python-multipart>=0.0.9",
    "pydantic>=2.7",
]

[project.optional-dependencies]
dev = [
    "pytest>=8.0",
    "httpx>=0.27",
    "ruff>=0.6",
]

[build-system]
requires = ["hatchling"]
build-backend = "hatchling.build"

[tool.hatch.build.targets.wheel]
packages = ["src/ledger"]

[tool.pytest.ini_options]
testpaths = ["tests"]
addopts = "-q"

[tool.ruff]
line-length = 100
src = ["src", "tests"]

[tool.ruff.lint]
select = ["E", "F", "I", "UP", "B"]
```

</details>

---

## Checklist

- [ ] Un agente de programación es un LLM en bucle con herramientas sobre tus archivos y tu shell: pides resultados, y la cuestión es el control.
- [ ] dcode es un agente de terminal de código abierto sobre el Deep Agents SDK; funciona con cualquier LLM con llamadas a herramientas (en Windows, bajo WSL).
- [ ] `/auth` guarda credenciales (modelos, Tavily, LangSmith); `/install <provider>` añade integraciones; `/model` y `/effort` cambian de modelo conservando la conversación.
- [ ] `/context` y `/tokens` muestran el uso de la ventana; `/offload` resume y guarda lo antiguo; `/clear` empieza un hilo nuevo.
- [ ] Modos de aprobación: Manual (por defecto), Auto (`-y`), YOLO (`--yolo`); Shift+Tab alterna Manual/Auto.
- [ ] Lecturas sin pregunta (`ls`, `read_file`, `glob`, `grep`); escritura, ejecución, web y subagentes piden aprobación.
- [ ] En el modo Auto el criterio debe ir en el prompt: no hay paso que rechazar.


## Siguiente

02-Goals-skills-MCP-y-plugins.md

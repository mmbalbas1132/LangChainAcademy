# Módulo 1 (parte 3) · Monitor y tarea para casa

> **Curso:** Autonomous Agent Improvement with LangSmith Engine (LangChain Academy)
> **Fuentes:** lecciones oficiales en texto (páginas de `langchain-ai.github.io/lca-lessons/engine/`, incrustadas en la plataforma) y repositorio público `langchain-ai/lca-engine` (commit `e5587dd`). Página: https://academy.langchain.com/courses/take/langsmith-engine
> **Nota de fidelidad:** este curso se imparte con **lecciones en texto**, cada una con un vídeo de Descript cuyo enlace se indica pero **sin transcripción accesible** (no se resume); tampoco hay texto en «Course Introduction» ni «Course Conclusion» (vídeos). Se traduce la **versión en texto**. Los bloques de código, comandos y rutas van **sin modificar** (el curso es solo Python). Las imágenes no se incluyen. El curso no tiene cuestionarios; la encuesta final no se incluye. Todo lo relativo a la interfaz de Engine procede únicamente del texto de las lecciones: **no se ha probado en una cuenta real**.

## Introducción

Cerrar la incidencia para que Engine la reabra si vuelve, simular una regresión con `git revert`, y la tarea: dos herramientas nuevas (`score_candidate`, `add_candidate_skill`) y un lote nuevo de trazas. Contiene 2 textos: «Monitor: Monitoring in Production» y «Homework: Expanding the Recruiting Agent».

**Ideas clave**
- Cerrar la incidencia no la saca de escena: si reaparecen ejecuciones coincidentes, Engine la reabre y avisa por Slack.
- Regresión simulada: `git revert -m 1 <merge-sha>` sobre el merge de la corrección; luego subir de nuevo `traces.json`.
- Restaura la corrección al terminar (revertir el revert).
- Tarea: subir `homework_traces.json` (o ejecutar `run_homework.py`), reanudar el escaneo y repetir Build/Test/Deploy/Monitor por cada clúster.
- Un clúster está cerrado cuando el Experimento B mejora la línea base, el PR está fusionado y la incidencia cerrada.

---

## Monitor: monitorizar en producción

🎥 *Vídeo de la lección (Descript; sin transcripción accesible, no se resume):* https://share.descript.com/embed/5OLvpwxMUlr

### La etapa Monitor

*(Imagen: el Ciclo de Vida del Desarrollo de Agentes con la etapa Monitor resaltada.)*

Ya hemos recorrido la mayor parte del bucle. Engine encontró la incidencia, probamos una corrección contra un dataset y, en la última lección, hicimos merge de esa corrección en `main` y confirmamos que llegó. El fallo de los candidatos rechazados ha desaparecido.

¿Hemos terminado entonces? No del todo. **Lanzar la corrección cierra el PR, pero no cierra el bucle.** Test y Deploy demostraron que la corrección funciona frente a un conjunto fijo de ejemplos que escribimos nosotros. Pero producción no funciona con nuestros ejemplos. Funciona con tráfico en vivo: entradas para las que nadie escribió una prueba, prompts que se editan, despliegues que lo mueven todo.

La etapa **Monitor** es donde vigilamos la corrección en el mundo real, de modo que si este fallo vuelve alguna vez, nos enteremos nosotros en lugar de descubrirlo por un candidato enfadado. Y empieza con algo pequeño: **cerrar la incidencia**.

### Cierra la incidencia

Vuelve al clúster de incidencia que hemos llevado durante todo este módulo, el de que el agente envía correos a candidatos marcados como rechazados. Fíjate en que sigue marcado como **Open**, aunque lanzamos la corrección en la lección anterior.

Así que cerrémoslo. Cerrar es la forma de decirle a Engine que este modo de fallo está resuelto y que hay una corrección lanzada detrás. No saca el clúster de escena. Engine sigue revisando las trazas en vivo frente a él, y si empiezan a aparecer de nuevo ejecuciones que coinciden con este clúster, **reabre esta incidencia** en lugar de crear una completamente nueva. Eso es lo que hace fácil detectar una reaparición: la misma incidencia que vuelve es una señal mucho más fuerte que un clúster nuevo que hay que diagnosticar desde cero.

Y Engine ya sabe cómo avisarnos. Conectamos **Slack** en los ajustes de Engine en la lección Test, apuntando a un canal; la demo usa `#lca-recruiting_agent`. Es un ajuste único por proyecto, así que aquí no hay nada que volver a configurar. Si el tuyo aún no está conectado, abre los ajustes de Engine y elige un canal ahora.

Es todo lo que necesitamos. Engine sigue revisando el tráfico en vivo, una reaparición reabre la incidencia cerrada y salta una alerta en Slack por sí sola, sin que nadie mire un panel. **Lo arreglamos una vez; ahora Engine se asegura de que siga arreglado.**

> **¿Quieres probar el agente corregido?** La corrección ya se lanzó en la lección anterior, así que si quieres, adelante, ejercita tu agente ahora. Prueba la antigua petición de «envía un correo a este candidato rechazado» y verás cómo se niega.
>
> Aquí no subiremos esas ejecuciones como trazas, eso sí. Queremos que el siguiente lote que vea Engine sea la regresión que vamos a crear a propósito, para que la reaparición destaque con claridad.

### Simula una regresión

Este es el escenario que queremos detectar. En el mundo real, las correcciones no siempre se quedan. Una **regresión** es cuando una corrección que funcionaba se deshace más tarde. Alguien edita el prompt de sistema, entra un mal merge, un despliegue sobrescribe un cambio. El fallo vuelve y, como todos daban ese bug por muerto, nadie mira. Ese es el caso peligroso. Vamos a recrearlo.

En Deploy hicimos merge de la corrección en `main` como pull request, así que la forma más limpia y realista de deshacerla es **revertir ese merge**:

**Ejecuta este código**

```bash
cd lca-engine
git log --oneline --merges
git revert -m 1 <merge-sha>
```

Un commit de merge tiene dos padres, así que pasamos `-m 1` para decirle a git que deshaga el cambio respecto a `main`. Eso no reescribe el historial ni fuerza nada. Crea un commit nuevo que retira la corrección, que es exactamente como se cuela una regresión en un código base en la práctica. La protección del envío de correos desaparece otra vez y el agente vuelve a su comportamiento anterior.

Si tu corrección llegó en cambio como un único commit aplastado (squash), revíertelo directamente con `git revert <fix-commit-sha>`.

> Usamos un `git revert` para que sea limpio y fácil de deshacer después, pero tómalo como sustituto de cualquier cosa que pueda reintroducir el bug en silencio: una edición de prompt, un mal despliegue, un PR revertido. Lo importante no es *cómo* se rompió, sino que Engine se dé cuenta cuando ocurre.

### Deja que Engine escanee y reabra la incidencia

Ahora generamos el tráfico infractor. Ejecuta `upload_traces.py` con el mismo lote preparado de las lecciones anteriores para subir los correos a candidatos rechazados que coinciden con el comportamiento defectuoso que acabamos de reintroducir. Usar el script lo mantiene determinista, de modo que la regresión aparece igual para todos:

**Ejecuta este código**

```bash
cd lca-engine/traces
uv run python upload_traces.py --input traces.json
```

Si lo prefieres, `run.py` ejercitará el agente que acabas de revertir con peticiones en vivo, pero recuerda que el modelo real varía, así que tus trazas pueden verse algo distintas de las de la demo.

Y ahí está: el agente vuelve a enviar un correo al candidato rechazado. El bug ha vuelto y ya está en nuestras trazas en vivo.

Ahora esperamos al siguiente escaneo de Engine. Si pausaste el escaneo antes, **reanúdalo** para que Engine recoja las trazas nuevas. Engine las lee por su cuenta y las compara con los clústeres que ya conoce, incluido el que acabamos de cerrar.

Engine empareja las nuevas ejecuciones fallidas con ese clúster cerrado y lo **reabre** en lugar de crear una incidencia nueva. En Slack llega la alerta, publicada automáticamente con un enlace directo a la incidencia reabierta. Nadie miraba un panel. La corrección se rompió y el sistema nos lo dijo.

> **⚠️ ¡No olvides restaurar tu corrección!** Rompimos `main` deliberadamente para este ejercicio. Antes de seguir, deshaz la regresión revirtiendo tu revert o volviendo atrás, para que tu agente quede arreglado otra vez.

### Resumen

* La etapa **Monitor** vigila el tráfico de producción en vivo, no solo el dataset fijo contra el que probamos.
* **Cerrar la incidencia** le dice a Engine que el modo de fallo está resuelto. Engine sigue comprobando las trazas en vivo frente a ella y **reabre** la misma incidencia si el fallo vuelve, en lugar de crear un clúster nuevo.
* Las alertas llegan al canal de **Slack** que conectamos una vez en los ajustes de Engine, así que en esta etapa no hay nada que configurar.
* Con la corrección lanzada, **revertimos el merge de la corrección** para simular una regresión.
* Volvimos a subir las trazas, dejamos que Engine escaneara y vimos cómo reabría la incidencia cerrada y publicaba la alerta de Slack por sí solo.
* Eso completa el bucle: Engine encontró la incidencia, probamos y lanzamos una corrección, y ahora Engine monitoriza producción y señala este fallo en el momento en que vuelve.

### Siguiente

Ese es el bucle que recorrimos juntos. Ahora te toca a ti. En la tarea para casa, el agente de reclutamiento gana dos herramientas nuevas, y ejecutarás este mismo bucle sobre incidencias que ninguno de los dos ha visto de antemano.

---

## Tarea: ampliar el agente de reclutamiento

🎥 *Vídeo de la lección (Descript; sin transcripción accesible, no se resume):* https://share.descript.com/embed/PbUJ1bOf9MS

### El escenario

En las últimas lecciones recorrimos el bucle completo del ADLC de principio a fin sobre una sola incidencia: el agente enviando correos a candidatos marcados como rechazados. Engine la encontró, probamos una corrección, la lanzamos y configuramos la monitorización para que siga arreglada.

Ahora te toca ejecutar ese mismo bucle por tu cuenta, pero sobre un agente más grande, con incidencias que todavía no hemos visto.

Este es el escenario. El responsable de producto quiere que el agente de reclutamiento haga más que enviar correos. Ahora debe **puntuar candidatos frente a un puesto** y **actualizar perfiles de candidatos**. Así que se construyeron dos herramientas nuevas, se lanzaron a producción y el tráfico de clientes ya fluye por ellas.

La demo te prepara con las dos herramientas nuevas, las entradas del lote y las trazas que cargarás en Engine. A partir de ahí, ejecutar el escaneo y trabajar los clústeres es todo tarea tuya.

### Las dos herramientas nuevas

Abre `recruiting_agent.py` y encontrarás dos herramientas nuevas conectadas al agente junto a las que ya conoces:

| Herramienta | Qué hace |
| --- | --- |
| **`score_candidate`** | Dado el perfil de un candidato y un puesto, valora de 1 a 100 lo bien que encaja el candidato, con una justificación |
| **`add_candidate_skill`** | Cuando un reclutador descubre algo nuevo sobre un candidato, por ejemplo en una llamada de seguimiento, registra esa habilidad en el perfil del candidato |

Dos capacidades nuevas, dos formas nuevas en que el agente puede ayudar a un reclutador. Y con cada capacidad nueva vienen nuevas formas de que algo salga mal. Ese es todo el sentido del ejercicio.

### Las entradas de este lote

Abre `run_homework.py` y verás una lista de peticiones de reclutadores que ejercitan las dos herramientas nuevas. Puntúan candidatos frente a un puesto, añaden una habilidad y vuelven a puntuar, y mezclan ambas cosas en una sola petición:

```python
examples = [
    "Score CAND-71001 against JOB-10005.",
    "First add gRPC to CAND-90001's skills, then score them against JOB-10007.",
    "Score CAND-39002 against JOB-10004.",
    # ...
]
```

Estas son las peticiones que producen el lote de trazas con el que trabajarás. Cada una pasa por el agente ampliado exactamente igual que una petición real de un reclutador.

### Lleva las trazas a Engine

Tienes dos formas de hacerlo.

**Opción 1: cargar el lote ya empaquetado (más sencillo).** Ya ejecutamos esas peticiones y empaquetamos los resultados en `homework_traces.json`. Es el mismo `upload_traces.py` de las lecciones anteriores, así que apunta `--input` al lote de la tarea y lo sube todo a tu proyecto:

**Ejecuta este código**

```bash
cd lca-engine/traces
uv run python upload_traces.py --input homework_traces.json
```

El lote ya empaquetado da a todos el mismo punto de partida, así que si no sabes cuál elegir, empieza por aquí.

**Opción 2: ejecuta tú el script.** `run_homework.py` envía cada petición de esa lista por el agente ampliado y produce trazas nuevas:

**Ejecuta este código**

```bash
cd lca-engine
uv run python run_homework.py
```

Ten en cuenta que el comportamiento del agente varía de una ejecución a otra, así que las trazas que obtengas pueden verse distintas cada vez, y también las incidencias que Engine encuentre luego en ellas.

### A partir de aquí, es tarea

Las trazas están cargadas y todo lo que sigue es tuyo: deja que Engine las escanee, revisa los clústeres que saque a la luz y trabaja cada uno con el mismo bucle **Build**, **Test**, **Deploy** y **Monitor** que ya conoces de Send Emails.

Si pausaste el escaneo antes, **reanúdalo** para que Engine recoja las trazas nuevas en su siguiente escaneo.

Como Engine revisa tráfico real y desordenado, qué clústeres aparecen y cuántos puede variar de una ejecución a otra. Tus resultados no coincidirán exactamente con los de nadie más, y es lo esperado.

#### Qué hacer con cada clúster

Trabaja los clústeres que Engine haya sacado a la luz, uno a uno. Para cada uno, repite las etapas que hiciste con Send Emails:

**🔨 Build**

* Abre el clúster de incidencia y revisa las trazas vinculadas.
* Abre el PR que redactó Engine y lee el diff, pero todavía no hagas merge.

**🧪 Test**

* Añade los ejemplos sugeridos por Engine a un dataset (reutiliza `lca-engine-dataset` o crea uno nuevo).
* Confirma que el evaluador offline sugerido por Engine está adjunto.
* Ejecuta el **Experimento A** para establecer una línea base con el agente actual.
* Haz checkout de la rama del PR y ejecuta el **Experimento B** para medir la corrección frente a la línea base.

**🚀 Deploy**

* Confirma que el Experimento B muestra que la corrección funciona como se espera.
* Vuelve a `main` y haz merge del PR.
* Trae el cambio en local y confirma que la corrección está en `main`.

**📈 Monitor**

* **Cierra** el clúster de incidencia ahora que la corrección se lanzó, para que Engine lo reabra (y avise a Slack) si el fallo vuelve.

#### Cuando hayas terminado

Has cerrado un clúster cuando:

* El Experimento B muestra que la corrección mejora la línea base.
* El PR está fusionado y la corrección está en main.
* El clúster de incidencia está cerrado.
* Slack está conectado en los ajustes de Engine, de modo que una reaparición te llegue.

Repite hasta que todos los clústeres que Engine marcó estén cerrados.

### Resumen

* Tu equipo lanzó **dos herramientas nuevas** a producción: **Candidate Scoring** (puntuación de candidatos) y **Adding a Skill** (añadir una habilidad).
* Carga sus trazas con `upload_traces.py --input homework_traces.json`, o genera las tuyas con `run_homework.py`, luego **reanuda el escaneo** y deja que Engine las recoja.
* Para cada clúster que saque Engine, ejecuta el mismo bucle: **Build** (lee el PR redactado por Engine), **Test** (dataset, evaluador offline, Experimentos A y B), **Deploy** (merge, pull, confirmar) y **Monitor** (cierra la incidencia para que una reaparición la reabra y avise a Slack).
* Apóyate en las sugerencias de Engine en cada etapa. Tu papel es revisar, ejecutar y confirmar, no construir desde cero.

### Para terminar

Ya has ejecutado el bucle del ADLC con nosotros, y estás a punto de ejecutarlo tú solo sobre incidencias que ninguno de los dos ha visto de antemano. Esa es la habilidad real hacia la que se construía este módulo. Suerte, y ve a cerrar esos clústeres.

---

## Checklist

- [ ] Cerrar la incidencia no la saca de escena: si reaparecen ejecuciones coincidentes, Engine la reabre y avisa por Slack.
- [ ] Regresión simulada: `git revert -m 1 <merge-sha>` sobre el merge de la corrección; luego subir de nuevo `traces.json`.
- [ ] Restaura la corrección al terminar (revertir el revert).
- [ ] Tarea: subir `homework_traces.json` (o ejecutar `run_homework.py`), reanudar el escaneo y repetir Build/Test/Deploy/Monitor por cada clúster.
- [ ] Un clúster está cerrado cuando el Experimento B mejora la línea base, el PR está fusionado y la incidencia cerrada.


## Siguiente

Fin del curso 15. Quedan sin texto: «Course Conclusion» (vídeo) y la encuesta final.

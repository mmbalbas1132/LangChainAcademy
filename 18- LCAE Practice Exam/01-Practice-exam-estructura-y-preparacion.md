# LCAE Practice Exam: estructura y preparación

> **Fuentes:** lección «Welcome to the LCAE Practice Exam» ([original](https://langchain-ai.github.io/lca-lessons/lcae-practice-exam/m0-get-started/m0.1-welcome.html)) y repositorio [langchain-samples/lcae-practice-exam](https://github.com/langchain-samples/lcae-practice-exam).
> **Nota de fidelidad:** la bienvenida está traducida. Los cuestionarios **no se han respondido ni se reproducen** (hacerlo registraría intentos en tu cuenta y le quitaría valor); solo se documenta la estructura y la primera pregunta visible de cada sección. El resto lo haces tú en la plataforma.

## Introducción

Es el examen de práctica de la certificación LCAE: sirve para comprobar tu nivel antes del examen real. Sigue la misma estructura (una sección por etapa del ciclo de vida del agente). Cada sección es de tipo test y está «calibrada con la misma dificultad que el examen real». La guía oficial es la fuente autoritativa sobre alcance, formato y preparación; léela antes.

## Estructura

| Sección | Tema | Preguntas |
|---|---|---|
| 1. Build | arquitectura del agente, herramientas, middleware, subagentes, skills y memoria | 5 |
| 2. Test | datasets, evaluadores, experimentos y alineación de evaluadores | 5 |
| 3. Deploy | despliegues, assistants, threads, autenticación y double texting | 5 |
| 4. Monitor | trazas, feedback, atribución de costes, alertas, insights y colas de anotación | 5 |

Tipos de pregunta: *«Choose only ONE best answer»* o *«Choose ALL answers that apply»* (multirrespuesta; la pregunta 1 de Monitor lo es). El examen real tiene 40 preguntas (10 por sección): el practice es más corto.

## Preparar la sección 4 (Monitor)

La sección 4 pide investigar trazas ya generadas en un proyecto de LangSmith. **Hazlo antes de llegar a ella**; las preguntas asumen que el proyecto `customer-support` existe en tu workspace.

```bash
git clone https://github.com/langchain-samples/lcae-practice-exam
cd lcae-practice-exam
cp .env.example .env        # y pon tu LANGSMITH_API_KEY en .env
uv sync
uv run python upload_traces.py
```

Tarda ≈1 min y crea el proyecto `customer-support`. (Pasos tomados del README del repo; requiere Python ≥ 3.10.)

<details><summary>Código fuente del repositorio (resumen revisado)</summary>

- `traces.json` (1,2 MB), `upload_traces.py`, `scripts/gen_traces.py`, `README.md`, `.env.example` (`LANGSMITH_API_KEY=`), `pyproject.toml` (deps `langsmith>=0.4.0`, `python-dotenv>=1.0.0`), `uv.lock`.
- El docstring de `gen_traces.py` describe tres escenarios sobre los que se hacen las preguntas:
  - **A. `tool_error_rate`:** `get_order_status` falla en ≈50 % de las llamadas; el resto de herramientas, bien.
  - **B. `hallucination_v3_v4`:** la v3 alucina en ≈37 % de las trazas; la v4 en ≈12 %.
  - **C. `cost_attribution`:** agente principal + subagente `research` + subagente `draft_response`; `research` domina el coste.
- Cada ejecución LLM lleva `ls_model_name`, `ls_provider` y `usage_metadata` para que LangSmith calcule el coste; los errores de herramienta están en el campo `error` de la ejecución de la herramienta.
- `gen_traces.py` contiene una ruta fija del autor; no la copies (no hace falta ejecutarlo, basta `upload_traces.py`).
</details>

## Primera pregunta visible de cada sección (solo enunciado, en inglés + traducción)

> Son únicamente los enunciados. **No se indica la respuesta correcta**; resuélvelas tú.

1. **Build.** Un agente de soporte creado con `create_agent`; el departamento legal exige que SSN y números de tarjeta se eliminen antes de llegar al modelo. Opciones: A) middleware de redacción de PII; B) una herramienta `redact_pii` + instruir al modelo; C) un subagente de saneamiento; D) un skill `pii-handling.md`; E) middleware de resumen propio que elimine PII del estado.
2. **Test.** *«Which of the following is NOT a reason to align an LLM-as-judge evaluator?»* A) las puntuaciones no correlacionan con revisores humanos; B) el PM no se fía de los números al decidir un release; C) el juez tarda demasiado en un dataset de 1000 ejemplos; D) trazas claramente fallidas reciben puntuaciones de aprobado.
3. **Deploy.** Mismo agente para usuarios de retail EE. UU., salud EE. UU. y retail Canadá, todos servidos desde LangSmith Cloud US, cada uno con prompt ligeramente distinto. A) tres deployments; B) un deployment con tres assistants; C) un deployment con tres graphs; D) un deployment con tres threads; E) dos deployments (EE. UU./Canadá).
4. **Monitor (multirrespuesta).** ¿Para qué objetivos es Insights la herramienta adecuada? A) tono profesional; B) descubrir una categoría nueva de pregunta en los últimos días; C) temas que preguntan los usuarios esta semana; D) puntuar cada traza de producción como útil o no; E) productos y funciones más mencionados; F) latencia por hora en 7 días.

> **Aviso:** pistas sobre dónde repasar cada una están en `02-…`; son orientación del asistente, **no** claves oficiales.

## Cómo sacarle partido

1. Léete la guía oficial (`00-…`).
2. Haz cada sección sin mirar apuntes primero; luego revisa lo fallado en la documentación permitida (`docs.langchain.com`), como en el examen.
3. Apunta los temas flojos y repásalos con `02-…`.
4. Repite pasadas el tiempo de reloj: 120 min / 40 preguntas ≈ 3 min por pregunta.

## Checklist

- [ ] Guía oficial leída
- [ ] Trazas subidas (`customer-support` visible en LangSmith) antes de la sección 4
- [ ] Sección 1 · 2 · 3 · 4 completadas
- [ ] Temas débiles anotados y repasados

**Siguiente:** `02-Plan-de-estudio-y-mapa-de-temas.md`

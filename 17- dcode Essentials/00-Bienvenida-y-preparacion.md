# Bienvenida y preparación · dcode Essentials

> **Curso:** dcode Essentials · Deep Agents Code (LangChain Academy)
> **Fuentes:** lecciones oficiales en texto (páginas de `langchain-ai.github.io/lca-lessons/dcode/`, incrustadas en la plataforma) y repositorio público `langchain-ai/lca_dcode` (commit `91e82f6`, la aplicación Ledger). Página: https://academy.langchain.com/courses/take/dcode-essentials
> **Nota de fidelidad:** el curso se imparte con **lecciones en texto**, cada una con uno o dos vídeos de Descript cuyo enlace se indica pero **sin transcripción accesible** (no se resumen); «Course Introduction» y «Course Conclusion» son solo vídeo. Se traduce la **versión en texto**. Los comandos, prompts y bloques de código van **sin modificar** (los prompts se dejan en inglés porque se pegan en dcode). Las imágenes no se incluyen (se anota una breve descripción). Los bloques que en la lección están plegados («click to expand») aquí aparecen desplegados y señalados. Las erratas del original se conservan en el código y se corrigen en la traducción de la prosa. El curso no tiene cuestionarios; la encuesta final no se incluye. **No he ejecutado dcode ni Ledger: todo procede del texto de las lecciones y del repositorio.**

## Qué es este curso

Curso de LangChain Academy sobre **Deep Agents Code (`dcode`)**, el agente de programación de terminal de código abierto de LangChain. Se aprende construyendo funciones sobre **Ledger**, una aplicación de gastos personales deliberadamente incompleta, con seis laboratorios.

| Parte | Lecciones | Laboratorio (Ledger) |
|---|---|---|
| 1 | Welcome to dcode; dcode Essentials | Arreglar el error de céntimos; categorías (modo Manual) y búsqueda/paginación (modo Auto) |
| 2 | The Goal Command; Skills, MCP, Plugins, and Marketplaces | Presupuestos con `/goal`; restilizar con una skill |
| 3 | Subagents; dcode in Enterprise | Página de informes con subagente analista y auditoría con workflow |

«Course Introduction» (vídeo, 2 min) y «Course Conclusion» (vídeo) no tienen texto accesible. «dcode in Enterprise» no tiene laboratorio.

## Preparación

No hay una lección de preparación aparte: la instalación está al principio de «Welcome to dcode» (en `01-Fundamentos-de-dcode.md`). Resumen de requisitos que se desprenden de las lecciones y del README del repositorio:

- [uv](https://docs.astral.sh/uv/) y Python 3.11+ para ejecutar Ledger (`make install`, `make seed`, `make test`, `make dev`).
- Instalar dcode: `curl -LsSf https://langch.in/dcode | bash` (en Windows, no soportado oficialmente: usar WSL).
- Una clave de al menos un proveedor de modelos, añadida con `/auth` dentro de dcode. Repositorio de los laboratorios: `https://github.com/langchain-ai/lca_dcode.git`.
- Node, solo si quieres instalar skills de terceros con `npx skills add`.
- Los pasos con coste (por ejemplo `/goal`) se avisan como «caros» en la lección.

## Adaptación a tu configuración (DeepSeek) — sugerencia mía, NO probada

La lección dice que dcode funciona con cualquier LLM con llamadas a herramientas y que otros proveedores (Groq, Fireworks, Bedrock, Ollama…) se añaden con `/install <provider>`, y que se puede fijar un modelo con el formato `provider:model-name`. **El texto no menciona DeepSeek.** Si existe integración, sería algo como `/install deepseek` y `/model deepseek:deepseek-chat`, pero **no lo he comprobado ni probado**; la lección también describe cómo registrar un proveedor propio en `config.toml` con `class_path` (clase que hereda de `BaseChatModel`). La clave `DEEPSEEK_API_KEY` (la que usas en otros cursos) tendría que añadirse con `/auth`. Los resultados de los laboratorios dependerán del modelo.

## Siguiente

`01-Fundamentos-de-dcode.md`

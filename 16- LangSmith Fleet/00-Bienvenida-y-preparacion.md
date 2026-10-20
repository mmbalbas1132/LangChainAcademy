# Bienvenida y preparación · LangSmith Fleet (Build No-Code Agents)

> **Curso:** LangSmith Fleet · «Build No-Code Agents» (LangChain Academy, `quickstart-agent-builder`). Página: https://academy.langchain.com/courses/take/quickstart-agent-builder
> **Fuentes:** únicamente el **texto de la plataforma**: la lección de texto «Getting Set Up», las notas escritas bajo cada vídeo (prompts) y la lista de lecciones. No hay repositorio de código.
> **Nota de fidelidad:** este curso es **casi todo vídeo**. Los vídeos **no tienen transcripción accesible** (no hay lección de transcripciones), así que **no se resume ni se infiere su contenido**: solo se traducen los textos que sí existen. Los títulos de las lecciones indican los temas, pero no lo que se muestra en cada una. El «Course Feedback Survey» no se incluye.

## Qué es este curso

Curso de LangChain Academy sobre **LangSmith Fleet** (la plataforma también lo llama «Agent Builder»), la herramienta sin código para crear agentes. En el curso se construye paso a paso un agente SDR (representante de desarrollo de ventas) de ejemplo.

## Lecciones (según la plataforma)

| # | Lección | Formato | Material de texto disponible |
|---|---|---|---|
| – | Overview | Vídeo, 2 min | Ninguno |
| – | Getting Set Up | Vídeo, <1 min + texto | Texto traducido abajo |
| – | Forum & Slack Community | Texto | Sin contenido de texto accesible (solo enlaces de comunidad) |
| 1 | Building An Agent | Vídeo | Prompt inicial |
| 2 | Human-In-The-Loop | Vídeo | Prompt |
| 3 | What Can Agents Do? | Vídeo | Ninguno |
| 4 | Skills | Vídeo | Prompts de dos skills y prompt de prueba |
| 5 | MCP | Vídeo | Enlace a documentación y prompt |
| 6 | Ambient Agents | Vídeo | Ninguno |
| 7 | Sub-Agents | Vídeo | Prompt |
| 8 | Computer Use (Sandboxes) | Vídeo | Artículo y prompts |
| 9 | Templates | Vídeo | Ninguno |
| – | Congratulations! | Vídeo | Ninguno |

## Preparación (lección de texto «Getting Set Up»)

¡Te damos la bienvenida al curso Agent Builder de LangChain Academy! 🚀

### Configuración

**Navegador.** Recomendamos Chrome.

**Cuenta de LangSmith.** Puedes crear una cuenta gratuita para empezar con Agent Builder. [Empieza aquí a configurar una cuenta para Agent Builder](https://smith.langchain.com/agents?skipOnboarding=true). Consulta los detalles de precios en la [página de precios](https://www.langchain.com/pricing).

**Cuenta de API de LLM.** Necesitarás una clave de API de un modelo de lenguaje de tu elección. **El curso usa modelos de Anthropic.** Ve a la [consola de Anthropic](https://console.anthropic.com/) para crear una cuenta de desarrollador y obtener una clave de API. Ojo: no es lo mismo que una «cuenta de Claude»; es independiente y da acceso a la API.

Nota: se recomienda Chrome. Hay usuarios que han tenido problemas al registrarse con otros navegadores.

Nota: el proveedor del modelo te facturará aparte por el uso de modelos de tu agente.

### Lecturas adicionales

* [Información sobre servidores MCP de terceros](https://docs.langchain.com/langsmith/agent-builder-remote-mcp-servers)
* [Documentación del servidor MCP de Notion](https://developers.notion.com/docs/get-started-with-mcp), que el texto de la plataforma indica que se usa en la «Lección 6». (Ojo: el prompt con Notion aparece en las notas de la Lección 5, «MCP»; la discrepancia es del original.)

## Adaptación a tu configuración (DeepSeek) — sugerencia mía, NO probada

El curso usa **Anthropic**. Fleet es una herramienta sin código y el curso no incluye código ni repositorio, así que no hay un `init_chat_model` que cambiar. **No sé si Fleet permite elegir DeepSeek u otro proveedor, ni cómo**; habría que comprobarlo en la propia interfaz (ajustes del agente o del workspace). No lo he probado.

## Siguiente

`01-Material-de-las-lecciones.md`

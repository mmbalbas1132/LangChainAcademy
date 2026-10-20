# Resumen con ejemplos · LangSmith Fleet

> **Fuentes:** los documentos de estudio de esta carpeta (`00-…` en adelante) y el código recopilado en `91-Codigo-del-curso.md`. Curso de vídeo: solo existe el texto escrito bajo cada vídeo.
> **Nota de fidelidad:** este resumen condensa tus documentos de estudio; los fragmentos de código están copiados **literalmente** de ellos (nada reescrito ni probado de nuevo). Las explicaciones en español son resúmenes de lo que dicen las lecciones. **Los vídeos no tienen transcripción accesible, por lo que no se resumen.**

## De qué va

Curso (en vídeo) sobre cómo crear agentes sin código en LangSmith Fleet. Las lecciones son:

1. Building An Agent · 2. Human-In-The-Loop · 3. What Can Agents Do? · 4. Skills · 5. MCP · 6. Ambient Agents · 7. Sub-Agents · 8. Computer Use (Sandboxes) · 9. Templates

## Ejemplo (Lección 2 · Human-In-The-Loop)

El prompt que se pega en el agente, tal cual en el original:

```text
When I receive a meeting invitation (formal or casual), check my calendar for the proposed date and time. If I have no conflicts, create a Google Calendar event and draft an acceptance email for my review. If I have a conflict, do NOT create a calendar event: instead, draft a regrets email for my review. Always handle both cases, even if the conflict is only partial.
```

## Qué hay y qué no

- Hay prompts de texto de las lecciones 1, 2 y 4 (ver `01-Material-de-las-lecciones.md`).
- No hay código ejecutable; no se documenta lo que muestran los vídeos.

## Checklist
- [ ] Vi los vídeos en la plataforma
- [ ] Probé los prompts sustituyendo los marcadores `*insert …*`

## Dónde profundizar

- Teoría y transcripciones: documentos `00-…` a `0X-…` de esta carpeta.
- Todo el código (sin repetir): `91-Codigo-del-curso.md`.

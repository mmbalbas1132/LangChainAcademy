# Resumen con ejemplos · dcode Essentials

> **Fuentes:** los documentos de estudio de esta carpeta (`00-…` en adelante) y el código recopilado en `91-Codigo-del-curso.md`. Aplicación de práctica «Ledger» del repositorio `lca_dcode`.
> **Nota de fidelidad:** este resumen condensa tus documentos de estudio; los fragmentos de código están copiados **literalmente** de ellos (nada reescrito ni probado de nuevo). Las explicaciones en español son resúmenes de lo que dicen las lecciones. 

## De qué va

**dcode**: agente de programación de terminal, de código abierto, sobre el Deep Agents SDK.

| Documento | Tema |
|---|---|
| 01 | fundamentos: `/auth`, `/model`, contexto, modos de aprobación; primeros laboratorios |
| 02 | `/goal` y `/rubric`; skills, MCP, hooks, plugins, marketplaces |
| 03 | subagentes y dcode en la empresa (`config.toml`, `managed_config.toml`, gateways) |

## Ejemplos

### Una skill (`SKILL.md`): solo el frontmatter se carga siempre

```markdown
---
name: rewrite-in-my-voice
description: Rewrites a piece of writing in the user's own voice and style. Use when asked to rewrite, reword, or restyle existing prose.
---

## Instructions

1. Read the source text and identify its claims...
```

### Un subagente (`.deepagents/agents/<nombre>/AGENTS.md`)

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

### MCP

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

### Hook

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

## Ideas para recordar

- Modos de aprobación: Manual (por defecto), Auto (`-y`), YOLO (`--yolo`).
- Un goal convierte un objetivo en criterios de aceptación que revisas antes de construir.
- Habilitar un plugin es consentir todo lo que contiene.
- `managed_config.toml` = política de solo lectura y máxima precedencia.

## Checklist
- [ ] Instalé dcode y configuré `/auth`
- [ ] Sé elegir modo de aprobación y vigilar el contexto
- [ ] Sé escribir una skill y un subagente
- [ ] Sé configurar MCP y hooks

## Dónde profundizar

- Teoría y transcripciones: documentos `00-…` a `0X-…` de esta carpeta.
- Todo el código (sin repetir): `91-Codigo-del-curso.md`.

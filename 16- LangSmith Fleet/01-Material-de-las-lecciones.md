# Material de texto de las lecciones · LangSmith Fleet

> **Fuente:** notas de texto escritas bajo cada vídeo en la plataforma (https://academy.langchain.com/courses/take/quickstart-agent-builder). Los **vídeos no tienen transcripción accesible**: no se resume lo que muestran ni se inventa. Cada lección enlaza al vídeo en la plataforma.
> **Los prompts se dejan en inglés, tal cual**, porque son entradas que se pegan en el agente. Solo se traduce el texto que los rodea. Donde el original lleva marcadores (`*insert ...*`, `*notion page link here*`) se mantienen: hay que sustituirlos por tus propios datos.

## Lección 1 · Building An Agent
Vídeo: https://academy.langchain.com/courses/take/quickstart-agent-builder/lessons/75460605-lesson-1-building-an-agent

**Prompt inicial:**

```text
Create an agent that acts as an outbound SDR for a B2B SaaS company. We sell a no-code workflow automation tool for RevOps teams that eliminates manual data entry between tools like HubSpot, Stripe, and Jira. Our customers are mid-market SaaS companies (50–500 employees) and we target Heads of Operations and RevOps Managers. For now, the agent should only do two things: read my Gmail inbox and draft personalized outreach emails to any prospects it finds. No lead generation, no scheduling, no additional tools.
```

Nota de la plataforma: más adelante se edita dentro de las instrucciones del agente para que sea un agente SDR tanto entrante (inbound) como saliente (outbound).

## Lección 2 · Human-In-The-Loop
Vídeo: https://academy.langchain.com/courses/take/quickstart-agent-builder/lessons/75460662-lesson-2-human-in-the-loop

**Prompt:**

```text
When I receive a meeting invitation (formal or casual), check my calendar for the proposed date and time. If I have no conflicts, create a Google Calendar event and draft an acceptance email for my review. If I have a conflict, do NOT create a calendar event: instead, draft a regrets email for my review. Always handle both cases, even if the conflict is only partial.
```

## Lección 3 · What Can Agents Do?
Vídeo: https://academy.langchain.com/courses/take/quickstart-agent-builder/lessons/75460688-lesson-3-what-can-agents-do

Sin material de texto.

## Lección 4 · Skills
Vídeo: https://academy.langchain.com/courses/take/quickstart-agent-builder/lessons/75460752-lesson-4-skills

**Prompt de la skill «Product FAQ»:**

```text
Create a skill called "Product FAQ". This skill should make the agent an expert on our product, pricing, and policies so it can respond accurately to prospect and customer questions.
Pricing tiers:
Starter: $299/month — up to 3 users, 10 workflows, HubSpot + Stripe integrations only
Growth: $799/month — up to 10 users, unlimited workflows, all integrations
Enterprise: custom pricing — SSO, dedicated support, SLA, custom integrations
Key policies: annual contracts only on Enterprise, 14-day free trial on Starter and Growth, no refunds after 30 days.
When a prospect asks a pricing or product question, the agent should answer confidently and concisely, and always offer to book a 15-minute call if they want to learn more.
```

**Prompt de la skill «PO Handling»** (el texto de la plataforma se leyó en dos tramos que se solapan en «contract length»; si notas algo raro, compáralo con la lección):

```text
Create a skill called "PO Handling". When the agent receives a purchase order email, it should extract the following fields: company name, contact name and email, PO number, product tier requested, contract length, and any special requirements or notes.
Once extracted, the agent should confirm the details back to the sender in a reply draft, and flag the PO internally by forwarding a summary to *insert your email account* for processing. If any required fields are missing from the PO, the agent should draft a reply asking for the missing information before proceeding.
```

**Prompt de prueba:**

```text
Check my Gmail inbox for an email from *insert specific email/company* containing a purchase order. Extract all relevant fields using the PO Handling skill and draft a confirmation reply acknowledging receipt and confirming next steps.
```

## Lección 5 · MCP
Vídeo: https://academy.langchain.com/courses/take/quickstart-agent-builder/lessons/75461004-lesson-5-mcp

También puedes consultar la página de documentación con otras formas de conectarte mediante MCP: https://docs.langchain.com/langsmith/fleet/remote-mcp-servers

**Prompt:**

```text
Read my Gmail inbox, identify all prospect emails, and create a structured table on this Notion page logging each prospect:*notion page link here*
The table should include: name, company, email address, outreach status, and any relevant notes from the email thread.
```

## Lección 6 · Ambient Agents
Vídeo: https://academy.langchain.com/courses/take/quickstart-agent-builder/lessons/75461055-lesson-6-ambient-agents

Sin material de texto.

## Lección 7 · Sub-Agents
Vídeo: https://academy.langchain.com/courses/take/quickstart-agent-builder/lessons/75461073-lesson-7-sub-agents

**Prompt:**

```text
Add a prospect researcher sub-agent. Its job is to research the sender of any prospect email (using the name, company, and job title found in the email signature or email address) by searching LinkedIn. It should return a structured summary of their role, likely pain points, and relevant context for outreach. It should also identify 2-3 similar prospects at comparable companies who fit the same profile, as additional outreach targets (using only Exa, no other tools). The main agent should call this sub-agent automatically after reading each email, before drafting a reply.
```

## Lección 8 · Computer Use (Sandboxes)
Vídeo: https://academy.langchain.com/courses/take/quickstart-agent-builder/lessons/75688403-lesson-8-computer-use-sandboxes

Artículo de Harrison Chase (enlace de la plataforma): https://www.langchain.com/blog/the-two-patterns-by-which-agents-connect-sandboxes

**Prompts** (se usan en este orden, según aparecen en la plataforma):

```text
Create an agent called "SDR Analytics" that analyzes SDR pipeline data from uploaded CSV files and generates reports and charts.
```

```text
Show me the overall reply rate for this dataset
```

```text
Using plotly, create a side-by-side dashboard with two charts: on the left, a bubble chart where each bubble represents an industry: X axis is total emails sent, Y axis is reply rate, bubble size is total pipeline value, color is industry. On the right, a line graph showing cumulative emails sent per week over time, with separate lines for each email template. Make sure all labels are fully visible and text does not overlap (clean legends and proper spacing). Save the whole thing as a single HTML file I can download. use edit_file. For each step, show me the Python code you're going to run before you run it. Then execute it and show me the result.
```

```text
Build a lead scoring model that weights reply rate at 40%, meeting booked at 30%, pipeline value at 20%, and company size at 10%. Score every prospect and return the top 10. Show me the Python code you're going to run before you run it. Then execute it and show me the result.
```

No he visto ningún archivo de datos (CSV) adjunto en el texto de esta lección.

## Lección 9 · Templates
Vídeo: https://academy.langchain.com/courses/take/quickstart-agent-builder/lessons/75461083-lesson-9-templates

Sin material de texto.

## Checklist

- [ ] Tener cuenta de LangSmith (plan gratuito vale para empezar) y una clave de API de Anthropic
- [ ] Ver los vídeos en la plataforma (sin transcripción disponible)
- [ ] Probar los prompts de las lecciones 1, 2, 4, 5, 7 y 8 con tus propios datos (sustituye los marcadores `*...*`)

## Siguiente

Fin del curso 16. Quedan sin incluir: los vídeos y el «Course Feedback Survey».

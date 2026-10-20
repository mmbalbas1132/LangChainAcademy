# Código usado en el curso: dcode Essentials

> Recopilación **automática** de los bloques de código de los documentos de estudio de esta carpeta, copiados literalmente y agrupados por documento y sección (sin reescribir ni probar). Los bloques repetidos se omiten. Los fragmentos son los de los documentos de estudio; para el código completo y ejecutable usa el repositorio del curso (enlazado en `00-Bienvenida`).

---

## Documento: `01-Fundamentos-de-dcode.md`

### Te damos la bienvenida a dcode › Instálalo

```bash
curl -LsSf https://langch.in/dcode | bash
dcode
```

```bash
git clone https://github.com/langchain-ai/deepagents.git
cd deepagents/libs/code
```

### Te damos la bienvenida a dcode › Parte 1 — Preparación y orientación

```bash
git clone https://github.com/langchain-ai/lca_dcode.git
```

```bash
cd lca_dcode
make install
make seed
make test
make dev
```

```bash
cd lca_dcode
dcode
```

### Te damos la bienvenida a dcode › Parte 2 — Encuentra el error

```bash
sqlite3 ledger.db "SELECT description, amount_cents FROM transactions ORDER BY id DESC LIMIT 5"
```

### Fundamentos de dcode › Cambiar de modelo: `/model`

```bash
dcode --model anthropic:claude-opus-4-8     # this session only
dcode --default-model openai:gpt-5.5        # every future session
```

### Fundamentos de dcode › Parte 1 — Construir la función de categorías

```python
pytestmark = pytest.mark.skip(reason="Category management is not built yet")
```

### Fundamentos de dcode › Parte 2 — Búsqueda, en modo Auto

```bash
dcode
```

### Código fuente del repositorio › Siguiente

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

---

## Documento: `02-Goals-skills-MCP-y-plugins.md`

### Skills, MCP, plugins y marketplaces › Skills

```markdown
---
name: rewrite-in-my-voice
description: Rewrites a piece of writing in the user's own voice and style. Use when asked to rewrite, reword, or restyle existing prose.
---

## Instructions

1. Read the source text and identify its claims...
```

```bash
npx skills add langchain-ai/langchain-skills -a deepagents
```

```bash
npx skills find
```

### Skills, MCP, plugins y marketplaces › MCP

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

### Skills, MCP, plugins y marketplaces › Hooks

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

### Skills, MCP, plugins y marketplaces › Parte 2 — Lee la skill

```bash
cd lca_dcode
cp -r course/skills/ui-styling ~/.deepagents/skills/
```

### Código fuente del repositorio › Siguiente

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

---

## Documento: `03-Subagentes-y-dcode-en-la-empresa.md`

### Subagentes › Definir un subagente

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

### Subagentes › Parte 1 — Trae al subagente analista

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

```bash
cd lca_dcode
mkdir -p ~/.deepagents/agents
cp -r course/agents/analyst ~/.deepagents/agents/
```

### dcode en la empresa › Convenciones: AGENTS.md

```markdown
## Communication
Be terse. Skip the preamble.

## Style
Type hints on every public function.
Prefer composition over inheritance.
```

```markdown
## Architecture
Handlers in api/, domain logic in core/.

## Testing
pytest — run make check before a commit.
One test file per module.
```

### dcode en la empresa › Configuración: config.toml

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

```toml
[models.providers.ollama]
base_url = "http://ollama.acme-internal.com:11434"
```

### dcode en la empresa › Política: managed\_config.toml

```toml
[startup]
mode = "manual"
yolo_switcher = false

[shell]
allow_list = ["git", "make"]

[models]
allowed = ["acme:production", "openai:*"]
```

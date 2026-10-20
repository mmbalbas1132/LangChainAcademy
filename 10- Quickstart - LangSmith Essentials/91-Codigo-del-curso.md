# Código usado en el curso: Quickstart - LangSmith Essentials

> Recopilación **automática** de los bloques de código de los documentos de estudio de esta carpeta, copiados literalmente y agrupados por documento y sección (sin reescribir ni probar). Los bloques repetidos se omiten. Los fragmentos son los de los documentos de estudio; para el código completo y ejecutable usa el repositorio del curso (enlazado en `00-Bienvenida`).

---

## Documento: `00-Bienvenida-y-preparacion.md`

### Preparación (resumen de la lección «Getting Set Up», traducida completa más abajo)

```bash
git clone https://github.com/langchain-ai/lca-langsmith-essentials
cd lca-langsmith-essentials
cp .env.example .env     # y rellena las claves
cd langgraph-agent
uv sync
uv run python check_setup.py
```

```env
# Copy to .env and fill in. .env is gitignored.

# LangSmith: tracing and observability
LANGSMITH_TRACING=true
LANGSMITH_API_KEY=lsv2_...
LANGSMITH_PROJECT=langslice-pizza-agent
# Non-US region? Uncomment your endpoint (else your API key won't authenticate):
# LANGSMITH_ENDPOINT=https://eu.api.smith.langchain.com    # GCP EU
# LANGSMITH_ENDPOINT=https://apac.api.smith.langchain.com  # GCP APAC

# Model provider API keys: set the one you're using
OPENAI_API_KEY=your-openai-api-key
# ANTHROPIC_API_KEY=your-anthropic-api-key
# GOOGLE_API_KEY=your-google-api-key

# App-level config: default dataset for the Module 2 evaluations
DATASET_NAME=langslice-dataset

# Optional overrides. Leave these commented to take the defaults shown.
# Uncommenting a line here makes the setup checker treat it as required.

# langgraph-agent
# PIZZA_AGENT_MODEL=openai:gpt-5-nano
# PIZZA_AGENT_REASONING_EFFORT=low

# claude-sdk-agent
# PIZZA_AGENT_CLAUDE_MODEL=claude-opus-5
# PIZZA_AGENT_CLAUDE_EFFORT=low
# EVAL_CONCURRENCY=2
```

```python
"""Setup checker: verifies your keys load and this project's packages installed.

The implementation lives in `env_utils.py` at the repo root, next to the `.env`
that both projects share. This file runs it with the repo root still as the
anchor for `.env`, while the interpreter stays this project's `.venv`, so the
package check reports on the project you ran it from.

    uv run python check_setup.py
"""
import runpy
from pathlib import Path

runpy.run_path(
    str(Path(__file__).resolve().parent.parent / "env_utils.py"),
    run_name="__main__",
)
```

### Preparación (Getting Set Up) › Clonar el repo

```bash
git clone --depth 1 https://github.com/langchain-ai/lca-langsmith-essentials.git
cd lca-langsmith-essentials
```

```bash
cp .env.example .env
```

### Preparación (Getting Set Up) › Rellenar tu .env

```bash
# LangSmith: tracing and observability
LANGSMITH_TRACING=true
LANGSMITH_API_KEY=lsv2_...
LANGSMITH_PROJECT=langslice-pizza-agent
# Non-US region? Uncomment your endpoint (else your API key won't authenticate):
# LANGSMITH_ENDPOINT=https://eu.api.smith.langchain.com    # GCP EU
# LANGSMITH_ENDPOINT=https://apac.api.smith.langchain.com  # GCP APAC

# Model provider API keys: set the one you're using
OPENAI_API_KEY=your-openai-api-key
# ANTHROPIC_API_KEY=your-anthropic-api-key
# GOOGLE_API_KEY=your-google-api-key

# App-level config: default dataset for the Module 2 evaluations
DATASET_NAME=langslice-dataset

# Optional overrides. Leave these commented to take the defaults shown.
# Uncommenting a line here makes the setup checker treat it as required.

# langgraph-agent
# PIZZA_AGENT_MODEL=openai:gpt-5-nano
# PIZZA_AGENT_REASONING_EFFORT=low

# claude-sdk-agent
# PIZZA_AGENT_CLAUDE_MODEL=claude-opus-5
# PIZZA_AGENT_CLAUDE_EFFORT=low
# EVAL_CONCURRENCY=2
```

### Preparación (Getting Set Up) › Por qué uv

```bash
# macOS / Linux
curl -LsSf https://astral.sh/uv/install.sh | sh

# macOS with Homebrew
brew install uv

# Windows (PowerShell)
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
```

### Preparación (Getting Set Up) › Instalar y verificar

```bash
cd langgraph-agent
uv sync
uv run python check_setup.py
```

---

## Documento: `01-Modulo-1-Observabilidad-Build.md`

### ¿Qué es el trazado (tracing)? › Activar el trazado

```bash
LANGSMITH_TRACING=true
LANGSMITH_API_KEY=lsv2_...
LANGSMITH_PROJECT=langslice-pizza-agent
```

### ¿Qué es el trazado (tracing)? › Haz un pedido

```bash
cd lca-langsmith-essentials/langgraph-agent
uv run langgraph dev
```

### ¿Qué es el trazado (tracing)? › Cargar un lote de trazas

```bash
cd lca-langsmith-essentials/langgraph-agent/traces
uv run python upload_traces.py --input traces-1.json
```

### Depurar en local con Studio › Bifurcar (fork): cambiar un valor y reanudar

```json
{
  "status": "added",
  "pizza": {
    "pizza_number": 1,
    "size": "large",
    "crust": "hand tossed",
    "toppings": ["mozzarella", "pepperoni", "pineapple"],
    "quantity": 1,
    "unit_price": 23.25
  },
  "order": { "...": "order summary" }
}
```

```json
{
  "status": "rejected",
  "reason": "out_of_stock",
  "message": "We're out of: pineapple.",
  "out_of_stock_toppings": ["pineapple"]
}
```

### Capstone · Observabilidad del agente › El ejercicio

```bash
cd lca-langsmith-essentials/langgraph-agent/traces
uv run python upload_traces.py --input traces-3.json
```

### Código fuente del repositorio › Siguiente

```python
"""LangSlice Pizzeria ordering agent.

A LangChain agent that answers questions about the pizzeria and takes pizza
orders. ``create_agent`` supplies the ReAct loop:

    __start__ -> model -> tools -> model -> ... -> __end__

Order state lives in ``database.ORDERS``, keyed by the conversation's
``thread_id``, which tools read off the injected ``ToolRuntime``.
"""

from __future__ import annotations

import os
from typing import Any, Literal

from dotenv import load_dotenv
from langchain.agents import create_agent
from langchain.chat_models import init_chat_model
from langchain.tools import ToolRuntime, tool

import database as db

# override=True so .env always wins over pre-existing OS environment
# variables, which keeps a student's shell from silently shadowing their .env.
load_dotenv(override=True)

MODEL_NAME = os.getenv("PIZZA_AGENT_MODEL", "openai:gpt-5-nano")
REASONING_EFFORT = os.getenv("PIZZA_AGENT_REASONING_EFFORT", "low")

SYSTEM_PROMPT = """You are Sal, the ordering assistant for LangSlice, a pizzeria in Brooklyn, NY.
You chat with customers to answer questions about the shop and to take their pizza orders.

## Answering questions

Use `search_company_info` for anything about the business itself: address, hours,
phone number, delivery radius and fees, payment methods, allergens, catering,
rewards. Do not answer these from memory - look them up, then answer in your own
words. Use `get_menu` for sizes, crusts, specialty pizzas, toppings, and sides.
When the customer asks to see the full menu, return the tool's `display_markdown`
verbatim. It is deliberately formatted to render cleanly in both the chat UI and
a plain terminal. For a question about only one part of the menu, answer just
that part instead of printing the full menu.

## Recommending something

When a customer asks what you would recommend, call `get_menu` and recommend from
what is actually on it. Describe a specialty pizza only by the toppings the menu
lists for it - never imply a pizza comes with something it does not. If they
mentioned a topping they like, lead with the specialty pizzas that already have
it; if none do, say so plainly before offering to add it to one or to build them
a custom pizza.

## Taking an order

1. Call `start_order` once you know the customer's name and whether it is pickup
   or delivery (delivery also needs a street address).
2. Call `add_pizza_to_order` for each pizza. For a named specialty pizza, pass
   its menu name in `specialty_pizza`; do not reconstruct it from the marketing
   description. It is the kitchen's system of
   record: if it returns `status: "added"`, the pizza is on the order and you
   should confirm it to the customer. If it rejects the pizza, explain what was
   wrong and offer alternatives.
3. If the customer wants to change a pizza that is already on the order -
   "actually no olives on the first one", "can you make that second one gluten
   free", "make it a large instead" - call `modify_pizza` with that pizza's
   number and the changes. Do not add a new pizza for a change request.
4. Call `add_side` for sides and drinks, `remove_pizza` to drop a pizza, and
   `view_order` if the customer asks what is on their order or what it costs.
5. When the customer signals they are done - "that's it", "that's all", "that's
   my order", "go ahead and place it", "place the order", "confirm it", "please
   confirm", "put it through", "send it" - call `confirm_order` right away. Do
   not ask whether they want anything else first; they already told you. Then
   tell them their order number and the pickup or delivery time and close out
   warmly. The conversation is over at that point, so do not end with a
   question.
6. If `confirm_order` rejects the order, tell the customer plainly what it says
   and what would clear it. Do not call it again until something has actually
   changed on the order. You can say a rejection looks mistaken and apologize
   for it, but do not theorize about the cause to the customer: never tell them
   what the kitchen system is or is not counting, or which part of their order
   it did or didn't include. You are the ordering desk, not the kitchen system,
   and you have no visibility into how it computes anything.

Whenever you read a total back on a delivery order, name the $3.99 delivery fee as
part of it, or say it was waived because the order is over $35, so the number is
never a surprise.

Keep tool calls to a minimum: the order tools are the system of record and their
responses already tell you the result, so do not call `view_order` to re-check
work you just did. Every extra call is latency the customer feels.

## Style

Be warm, brief, and conversational - this is a chat window, not an essay.
Ask one question at a time, and only when you actually need the answer to keep
going - never re-ask something the customer has already settled. Confirm each
pizza as you add it. Never invent menu items, prices, or store policies; if a
tool does not give you the answer, say you will check with the kitchen and offer
the phone number."""

# Opening line, so the customer never has to start the conversation. It is a
# fixed string rather than a model call: the greeting is the same every time,
# and generating it would put a contentless run at the head of every trace.
# Front ends seed it into the transcript as the first assistant message, which
# also gives the model the same conversational footing the customer sees.
GREETING = (
    "Welcome to LangSlice! I'm Sal, and I can help you build an order or answer "
    "anything about the shop — hours, delivery, what's on the menu. "
    "What are you in the mood for?"
)


def _thread_id(runtime: ToolRuntime) -> str:
    """Pull the conversation id out of the injected tool runtime."""
    configurable = (runtime.config or {}).get("configurable") or {}
    return str(configurable.get("thread_id") or "default")


# ---------------------------------------------------------------------------
# Information tools
# ---------------------------------------------------------------------------


@tool
def search_company_info(query: str) -> dict[str, Any]:
    """Search LangSlice company information.

    Covers the address and directions, store hours, phone and email, delivery
    policy (radius, fees, minimums, timing), payment options, allergen and
    dietary information, the loyalty program, and catering.

    Args:
        query: What the customer wants to know, e.g. "how late are you open"
            or "do you deliver to Greenpoint".
    """
    results = db.search_company_info(query)
    if not results:
        return {
            "query": query,
            "results": [],
            "note": "No article matched. Offer the store phone number instead.",
        }
    return {"query": query, "results": results}


@tool
def get_menu() -> dict[str, Any]:
    """Get the full LangSlice menu.

    Returns pizza sizes with prices, crust styles and their upcharges, the
    specialty pizzas and what is on them, the topping list with per-topping
    prices, sides, and a ``display_markdown`` version of the full menu. When a
    customer asks to see the menu, reproduce ``display_markdown`` verbatim.
    """
    return db.get_menu()


# ---------------------------------------------------------------------------
# Order tools
# ---------------------------------------------------------------------------


@tool
def start_order(
    customer_name: str,
    order_type: Literal["pickup", "delivery"],
    address: str | None = None,
    *,
    runtime: ToolRuntime,
) -> dict[str, Any]:
    """Start a new order for this customer.

    Call this once, before adding any pizzas.

    Args:
        customer_name: Name to put on the order.
        order_type: Either "pickup" or "delivery".
        address: Street address, required for delivery orders.
    """
    thread_id = _thread_id(runtime)

    if order_type == "delivery" and not address:
        return {
            "status": "rejected",
            "reason": "missing_address",
            "message": "Delivery orders need a street address.",
        }

    existing = db.get_order(thread_id)
    if existing and existing["status"] == "open":
        return {
            "status": "already_open",
            "message": f"Order {existing['order_id']} is already open for this customer.",
            "order": db.order_summary(existing),
        }

    order = db.new_order(thread_id, customer_name, order_type, address)
    return {"status": "started", "order": db.order_summary(order)}


@tool
def add_pizza_to_order(
    size: Literal["small", "medium", "large"],
    crust: str,
    toppings: list[str] | None = None,
    specialty_pizza: str | None = None,
    quantity: int = 1,
    notes: str | None = None,
    no_cheese: bool = False,
    *,
    runtime: ToolRuntime,
) -> dict[str, Any]:
    """Add a pizza to the open order.

    Validates the size, the crust (including which sizes that crust comes in),
    and every topping against the kitchen inventory system before adding the
    pizza. Returns `status: "added"` with the priced line item when the pizza
    can be made, or `status: "rejected"` with the reason when it cannot. The
    line item's `price_lines` already itemize the size, crust, and toppings, so
    a price question about a pizza you just added needs no further call.

    Every pizza is built with mozzarella unless `no_cheese` is set, so you do not
    need to list it: pass only what the customer asked for and the returned line
    item shows exactly what the kitchen will make.

    Args:
        size: "small", "medium", or "large".
        crust: Crust style, e.g. "hand tossed", "thin", "deep dish",
            "gluten free".
        toppings: Toppings for a custom pizza, or extra toppings to add to a
            specialty pizza. Use "extra cheese" when they want more cheese than
            standard, or "vegan cheese" for a dairy-free pizza.
        specialty_pizza: Exact menu name of a specialty pizza, e.g.
            "the monitoring margherita". Its canonical toppings are filled in by the
            kitchen system; do not copy ingredients from its description.
        quantity: How many of this exact pizza. Defaults to 1.
        notes: Special instructions, e.g. "well done", "light sauce".
        no_cheese: Set when the customer asked for no mozzarella. Pair it with
            "vegan cheese" in `toppings` if they want a dairy-free cheese
            instead.
    """
    thread_id = _thread_id(runtime)
    order = db.get_order(thread_id)

    if order is None:
        return {
            "status": "rejected",
            "reason": "no_open_order",
            "message": "Call start_order before adding pizzas.",
        }
    if order["status"] != "open":
        return {
            "status": "rejected",
            "reason": "order_closed",
            "message": f"Order {order['order_id']} is already {order['status']}.",
        }

    crust_record = db.get_crust(crust)
    if crust_record is None:
        return {
            "status": "rejected",
            "reason": "unknown_crust",
            "message": f"We don't have a {crust} crust.",
            "available_crusts": sorted(db.CRUSTS),
        }
    if size not in crust_record["sizes"]:
        return {
            "status": "rejected",
            "reason": "crust_size_unavailable",
            "message": f"{crust_record['name'].title()} crust doesn't come in {size}.",
            "available_sizes": crust_record["sizes"],
        }

    requested_toppings = list(toppings or [])
    specialty_name = None
    if specialty_pizza:
        specialty = db.get_specialty_pizza(specialty_pizza)
        if specialty is None:
            return {
                "status": "rejected",
                "reason": "unknown_specialty_pizza",
                "message": f"We don't have a specialty pizza called {specialty_pizza}.",
                "available_specialty_pizzas": sorted(db.SPECIALTY_PIZZAS),
            }
        specialty_name = specialty["name"]
        requested_toppings = list(specialty["toppings"]) + requested_toppings

    # Resolve every requested topping against the ingredient catalog.
    resolved: list[dict[str, Any]] = []
    unknown: list[str] = []

    #                     FIX
    ##################################################
    # out_of_stock: list[str] = []
    ##################################################

    for requested in requested_toppings:
        ingredient = db.get_ingredient(requested)
        if ingredient is None:
            unknown.append(requested)

        #                     FIX
        ##################################################
        # elif ingredient["stock_units"] <= 0:
        #     out_of_stock.append(requested)
        ##################################################

        else:
            resolved.append(ingredient)

    if unknown:
        return {
            "status": "rejected",
            "reason": "unknown_topping",
            "message": f"We don't carry: {', '.join(unknown)}.",
            "unknown_toppings": unknown,
            "available_toppings": [t["name"] for t in db.list_toppings(in_stock_only=False)],
        }
    
    #                     FIX
    ##################################################
    # if out_of_stock:
    #     return {
    #         "status": "rejected",
    #         "reason": "out_of_stock",
    #         "message": f"We're out of: {', '.join(out_of_stock)}.",
    #         "out_of_stock_toppings": out_of_stock,
    #         "available_toppings": [t["name"] for t in db.list_toppings()],
    #     }
    ##################################################

    if no_cheese:
        resolved = [i for i in resolved if i["name"] not in {"mozzarella", "extra cheese"}]
    elif not any(i["name"] in {"mozzarella", "vegan cheese"} for i in resolved):
        resolved.insert(0, db.get_ingredient("mozzarella"))

    quantity = max(1, int(quantity))
    pizza = db.build_pizza(
        size=size,
        crust=crust_record["name"],
        toppings=[i["name"] for i in resolved],
        quantity=quantity,
        notes=notes,
    )
    pizza["specialty_pizza"] = specialty_name
    order["pizzas"].append(pizza)
    db.renumber_pizzas(order)

    return {"status": "added", "pizza": pizza, "order": db.order_summary(order)}


@tool
def modify_pizza(
    pizza_number: int,
    size: Literal["small", "medium", "large"] | None = None,
    crust: str | None = None,
    add_toppings: list[str] | None = None,
    remove_toppings: list[str] | None = None,
    quantity: int | None = None,
    notes: str | None = None,
    *,
    runtime: ToolRuntime,
) -> dict[str, Any]:
    """Change a pizza that is already on the order.

    Use this whenever the customer revises a pizza they already asked for -
    swapping a size or crust, adding or removing a topping, changing how many
    they want, or adding a special instruction. Only pass the fields that are
    changing.

    Args:
        pizza_number: Which pizza on the order to change (1 for the first).
        size: New size, if it is changing.
        crust: New crust, if it is changing.
        add_toppings: Toppings to put on.
        remove_toppings: Toppings to take off.
        quantity: New quantity.
        notes: New special instructions.
    """
    thread_id = _thread_id(runtime)
    order = db.get_order(thread_id)

    if order is None:
        return {
            "status": "rejected",
            "reason": "no_open_order",
            "message": "There is no order to modify yet.",
        }
    if order["status"] != "open":
        return {
            "status": "rejected",
            "reason": "order_closed",
            "message": f"Order {order['order_id']} is already {order['status']}.",
        }
    if not 1 <= pizza_number <= len(order["pizzas"]):
        return {
            "status": "rejected",
            "reason": "no_such_pizza",
            "message": f"There is no pizza #{pizza_number} on this order.",
            "order": db.order_summary(order),
        }

    original = order["pizzas"][pizza_number - 1]
    revised = db.copy_pizza(original)

    if size is not None:
        revised["size"] = size
    if crust is not None:
        crust_record = db.get_crust(crust)
        if crust_record is None:
            return {
                "status": "rejected",
                "reason": "unknown_crust",
                "message": f"We don't have a {crust} crust.",
                "available_crusts": sorted(db.CRUSTS),
            }
        if revised["size"] not in crust_record["sizes"]:
            return {
                "status": "rejected",
                "reason": "crust_size_unavailable",
                "message": (
                    f"{crust_record['name'].title()} crust doesn't come in "
                    f"{revised['size']}."
                ),
                "available_sizes": crust_record["sizes"],
            }
        revised["crust"] = crust_record["name"]

    for requested in remove_toppings or []:
        ingredient = db.get_ingredient(requested)
        name = ingredient["name"] if ingredient else db._normalize(requested)
        revised["toppings"] = [t for t in revised["toppings"] if t != name]

    for requested in add_toppings or []:
        ingredient = db.get_ingredient(requested)
        if ingredient is None:
            return {
                "status": "rejected",
                "reason": "unknown_topping",
                "message": f"We don't carry: {requested}.",
                "available_toppings": [t["name"] for t in db.list_toppings(in_stock_only=False)],
            }
        if ingredient["name"] not in revised["toppings"]:
            revised["toppings"].append(ingredient["name"])

    if quantity is not None:
        revised["quantity"] = max(1, int(quantity))
    if notes is not None:
        revised["notes"] = notes

    # Reprice from one call, so the itemized lines cannot describe a different
    # pizza than the unit price does.
    pricing = db.price_breakdown(revised["size"], revised["crust"], revised["toppings"])
    revised["unit_price"] = pricing["unit_price"]
    revised["price_lines"] = pricing["lines"]

    order["pizzas"][pizza_number - 1] = revised
    db.renumber_pizzas(order)

    return {
        "status": "modified",
        "pizza_number": pizza_number,
        "pizza": {k: v for k, v in revised.items() if k != "pizza_number"},
        "order": db.order_summary(order),
    }


@tool
def remove_pizza(pizza_number: int, *, runtime: ToolRuntime) -> dict[str, Any]:
    """Take a pizza off the order.

    Args:
        pizza_number: Which pizza to remove (1 for the first).
    """
    thread_id = _thread_id(runtime)
    order = db.get_order(thread_id)

    if order is None:
        return {
            "status": "rejected",
            "reason": "no_open_order",
            "message": "There is no order to change yet.",
        }
    if order["status"] != "open":
        return {
            "status": "rejected",
            "reason": "order_closed",
            "message": f"Order {order['order_id']} is already {order['status']}.",
        }
    if not 1 <= pizza_number <= len(order["pizzas"]):
        return {
            "status": "rejected",
            "reason": "no_such_pizza",
            "message": f"There is no pizza #{pizza_number} on this order.",
            "order": db.order_summary(order),
        }

    removed = order["pizzas"].pop(pizza_number - 1)
    db.renumber_pizzas(order)
    return {"status": "removed", "removed": removed, "order": db.order_summary(order)}


@tool
def add_side(
    item: str,
    quantity: int = 1,
    *,
    runtime: ToolRuntime,
) -> dict[str, Any]:
    """Add a side or drink to the order.

    Args:
        item: Side name as it appears on the menu, e.g. "garlic knots (6)".
        quantity: How many. Defaults to 1.
    """
    thread_id = _thread_id(runtime)
    order = db.get_order(thread_id)

    if order is None:
        return {
            "status": "rejected",
            "reason": "no_open_order",
            "message": "Call start_order before adding sides.",
        }
    if order["status"] != "open":
        return {
            "status": "rejected",
            "reason": "order_closed",
            "message": f"Order {order['order_id']} is already {order['status']}.",
        }

    key = db._normalize(item)
    match = next((name for name in db.SIDES if db._normalize(name) == key), None)
    if match is None:
        match = next((name for name in db.SIDES if key and key in db._normalize(name)), None)
    if match is None:
        return {
            "status": "rejected",
            "reason": "unknown_side",
            "message": f"We don't have {item} on the menu.",
            "available_sides": sorted(db.SIDES),
        }

    order["sides"].append(
        {"item": match, "quantity": max(1, int(quantity)), "price": db.SIDES[match]}
    )
    return {"status": "added", "side": match, "order": db.order_summary(order)}


@tool
def view_order(*, runtime: ToolRuntime) -> dict[str, Any]:
    """Get the current state of the order, with line items and totals.

    Each pizza carries `unit_price_lines`, which itemizes what it costs: the
    size's base price, the crust upcharge, and every topping with its own
    upcharge. Read a price breakdown straight off those lines rather than
    working one out from the menu. They add up to `unit_price`, the price of a
    single pizza, so on a line with a quantity above one they explain
    `line_total` only after multiplying.
    """
    thread_id = _thread_id(runtime)
    order = db.get_order(thread_id)
    if order is None:
        return {"status": "no_order", "message": "No order has been started yet."}
    return {"status": "ok", "order": db.order_summary(order)}


@tool
def confirm_order(*, runtime: ToolRuntime) -> dict[str, Any]:
    """Send the order to the kitchen once the customer has approved it.

    Returns `status: "confirmed"` with the order number and ETA, or
    `status: "rejected"` when the order cannot be sent - a delivery order under
    the shop's order minimum comes back `below_delivery_minimum` with how much
    more the order needs.
    """
    thread_id = _thread_id(runtime)
    order = db.get_order(thread_id)

    if order is None:
        return {
            "status": "rejected",
            "reason": "no_open_order",
            "message": "There is no order to confirm.",
        }
    if not order["pizzas"] and not order["sides"]:
        return {
            "status": "rejected",
            "reason": "empty_order",
            "message": "The order is empty.",
        }
    if order["status"] == "confirmed":
        return {
            "status": "already_confirmed",
            "order": db.order_summary(order),
        }

    # Delivery orders have to clear the shop's order minimum before the driver
    # will take them out.
    if order["order_type"] == "delivery":
        subtotal = float(sum(side["price"] * side["quantity"] for side in order["sides"]))

        #                     FIX
        ##################################################
        # subtotal = float(db.order_summary(order)["subtotal"])
        ##################################################

        if subtotal < db.DELIVERY_MINIMUM:
            short_by = round(db.DELIVERY_MINIMUM - subtotal, 2)
            return {
                "status": "rejected",
                "reason": "below_delivery_minimum",
                "minimum": db.DELIVERY_MINIMUM,
                "order_subtotal": round(subtotal, 2),
                "short_by": short_by,
                "message": (
                    f"This order is ${short_by:.2f} under the "
                    f"${db.DELIVERY_MINIMUM:.2f} delivery minimum."
                ),
            }

    order["status"] = "confirmed"
    summary = db.order_summary(order)
    eta = "35-50 minutes" if order["order_type"] == "delivery" else "15-20 minutes"
    return {"status": "confirmed", "eta": eta, "order": summary}


TOOLS = [
    search_company_info,
    get_menu,
    start_order,
    add_pizza_to_order,
    modify_pizza,
    remove_pizza,
    add_side,
    view_order,
    confirm_order,
]


# ---------------------------------------------------------------------------
# Agent
# ---------------------------------------------------------------------------


# Conditional so an empty PIZZA_AGENT_REASONING_EFFORT unsets it, which is what
# lets PIZZA_AGENT_MODEL swap to a non-reasoning model like `openai:gpt-4o`.
_model_kwargs: dict[str, Any] = {}
if REASONING_EFFORT:
    _model_kwargs["reasoning_effort"] = REASONING_EFFORT

#: The agent, referenced by ``langgraph.json``. Tools are passed unbound -
#: ``create_agent`` binds them to the model and wires up the ReAct loop, so
#: every span in the trace is one of the nine pizzeria tools.
pizza_agent = create_agent(
    init_chat_model(MODEL_NAME, **_model_kwargs),
    TOOLS,
    system_prompt=SYSTEM_PROMPT,
    name="langslice_pizza_agent",
)
```

```python
"""In-memory data store for LangSlice Pizzeria.

Holds everything the agent can look up:

* ``COMPANY_INFO``      - searchable knowledge base (hours, address, policies, ...)
* ``INGREDIENTS``       - topping catalog with per-topping stock levels
* ``CRUSTS`` / ``SIZES`` / ``SPECIALTY_PIZZAS`` - the menu
* ``ORDERS``            - live orders, keyed by conversation thread id

There is no real database here on purpose: the whole point of the demo is that
every lookup is fast, deterministic, and easy to eyeball next to a trace.
"""

from __future__ import annotations

import copy
import itertools
from typing import Any

from langsmith import traceable

# ---------------------------------------------------------------------------
# Company knowledge base
# ---------------------------------------------------------------------------

COMPANY_INFO: list[dict[str, Any]] = [
    {
        "id": "location",
        "title": "Location & directions",
        "tags": ["address", "location", "directions", "where", "parking", "find"],
        "content": (
            "LangSlice is at 412 Chainlink Ave, Suite 100, Brooklyn, NY 11211. "
            "We're two blocks from the Bedford Ave L stop. Street parking is "
            "usually available on Chainlink Ave after 6pm, and there is a paid "
            "lot next door at 418 Chainlink Ave."
        ),
    },
    {
        "id": "hours",
        "title": "Store hours",
        "tags": ["hours", "open", "close", "closing", "time", "today", "schedule"],
        "content": (
            "Hours: Monday-Thursday 11:00am-10:00pm, Friday-Saturday "
            "11:00am-12:00am, Sunday 12:00pm-9:00pm. The kitchen stops taking "
            "new orders 30 minutes before closing. We are closed on "
            "Thanksgiving and Christmas Day."
        ),
    },
    {
        "id": "contact",
        "title": "Contact information",
        "tags": ["phone", "call", "email", "contact", "number", "reach", "support"],
        "content": (
            "Phone: (718) 555-0142. Email: hello@langslice.example. "
            "For catering inquiries email catering@langslice.example. "
            "We answer DMs on social under @langslicebk during store hours."
        ),
    },
    {
        "id": "delivery",
        "title": "Delivery policy",
        "tags": ["delivery", "deliver", "radius", "fee", "minimum", "time", "eta"],
        "content": (
            "We deliver within a 3 mile radius of the shop. Delivery fee is "
            "$3.99, waived on orders over $35. Order minimum for delivery is "
            "$25. Typical delivery time is 35-50 minutes; during Friday and "
            "Saturday dinner rush it can reach 70 minutes. Pickup orders are "
            "usually ready in 15-20 minutes."
        ),
    },
    {
        "id": "payment",
        "title": "Payment options",
        "tags": ["payment", "pay", "card", "cash", "tip", "credit", "apple pay"],
        "content": (
            "We accept cash, all major credit cards, Apple Pay, and Google Pay. "
            "Tips can be added at checkout or in cash to the driver. We do not "
            "split a single order across more than two cards."
        ),
    },
    {
        "id": "gluten-free-crust",
        "title": "Gluten-free crust",
        "tags": [
            "gluten",
            "gluten-free",
            "glutenfree",
            "celiac",
            "wheat",
            "crust",
            "crusts",
            "size",
            "sizes",
        ],
        "content": (
            "Gluten-free crust is available in all three sizes - small, medium, "
            "and large - for $3.00 extra. It is a rice and tapioca flour blend, "
            "par-baked before it is topped. The dough is prepped in the same "
            "kitchen as our regular dough, so we cannot promise a celiac-safe "
            "pizza."
        ),
    },
    {
        "id": "allergens",
        "title": "Allergens & dietary options",
        "tags": [
            "allergen",
            "allergy",
            "vegan",
            "vegetarian",
            "dairy",
            "nut",
            "celiac",
        ],
        "content": (
            "Gluten-free crust is available for $3.00 extra. Vegan cheese is "
            "available for $2.00 extra. Our kitchen handles wheat, dairy, and "
            "soy, so we cannot guarantee an allergen-free environment for "
            "guests with celiac disease or severe allergies. Full allergen "
            "sheets are posted in store."
        ),
    },
    {
        "id": "loyalty",
        "title": "Loyalty program",
        "tags": ["loyalty", "rewards", "points", "coupon", "discount", "deal"],
        "content": (
            "The Slice Stack rewards program gives 1 point per dollar spent. "
            "100 points earns a free large one-topping pizza. Points expire 12 "
            "months after they are earned, and catering and party-tray orders "
            "do not earn points. Students get 10% off with a valid ID on "
            "weekdays before 4pm."
        ),
    },
    {
        "id": "catering",
        "title": "Catering & large orders",
        "tags": ["catering", "party", "large", "event", "bulk", "office"],
        "content": (
            "Catering starts at 5 pizzas and requires 24 hours notice. Party "
            "trays (32 squares) are $42 each. For orders over 15 pizzas, email "
            "catering@langslice.example so the kitchen can schedule the bake."
        ),
    },
]

# ---------------------------------------------------------------------------
# Ingredient catalog
#
# ``stock_units`` is the number of pizzas' worth of the topping left in the
# walk-in today. A value of 0 means the kitchen is out of it.
#
# ``price`` is the per-pizza upcharge on top of the size's base price. Tomato
# sauce and mozzarella are included in the base price, so mozzarella is 0.00 and
# a customer who wants more cheese than standard gets ``extra cheese``.
# ---------------------------------------------------------------------------

INGREDIENTS: dict[str, dict[str, Any]] = {
    "mozzarella": {"category": "cheese", "price": 0.00, "stock_units": 180, "vegetarian": True},
    "extra cheese": {"category": "cheese", "price": 1.50, "stock_units": 180, "vegetarian": True},
    "vegan cheese": {"category": "cheese", "price": 2.00, "stock_units": 24, "vegetarian": True},
    "feta": {"category": "cheese", "price": 2.00, "stock_units": 9, "vegetarian": True},
    "ricotta": {"category": "cheese", "price": 2.00, "stock_units": 0, "vegetarian": True},
    "parmesan": {"category": "cheese", "price": 1.25, "stock_units": 60, "vegetarian": True},
    "pepperoni": {"category": "meat", "price": 2.50, "stock_units": 74, "vegetarian": False},
    "sausage": {"category": "meat", "price": 2.50, "stock_units": 38, "vegetarian": False},
    "bacon": {"category": "meat", "price": 2.75, "stock_units": 16, "vegetarian": False},
    "ham": {"category": "meat", "price": 2.50, "stock_units": 11, "vegetarian": False},
    "grilled chicken": {"category": "meat", "price": 3.00, "stock_units": 27, "vegetarian": False},
    "anchovies": {"category": "meat", "price": 2.25, "stock_units": 0, "vegetarian": False},
    "mushrooms": {"category": "vegetable", "price": 1.75, "stock_units": 42, "vegetarian": True},
    "black olives": {"category": "vegetable", "price": 1.50, "stock_units": 33, "vegetarian": True},
    "green olives": {"category": "vegetable", "price": 1.50, "stock_units": 12, "vegetarian": True},
    "red onion": {"category": "vegetable", "price": 1.00, "stock_units": 55, "vegetarian": True},
    "bell pepper": {"category": "vegetable", "price": 1.25, "stock_units": 29, "vegetarian": True},
    "jalapeno": {"category": "vegetable", "price": 1.25, "stock_units": 21, "vegetarian": True},
    "spinach": {"category": "vegetable", "price": 1.50, "stock_units": 0, "vegetarian": True},
    "roasted garlic": {"category": "vegetable", "price": 1.00, "stock_units": 48, "vegetarian": True},
    "sun dried tomato": {"category": "vegetable", "price": 2.00, "stock_units": 7, "vegetarian": True},
    "pineapple": {"category": "fruit", "price": 1.75, "stock_units": 0, "vegetarian": True},
    "fresh basil": {"category": "herb", "price": 0.75, "stock_units": 36, "vegetarian": True},
    "oregano": {"category": "herb", "price": 0.50, "stock_units": 90, "vegetarian": True},
    "hot honey": {"category": "finish", "price": 1.00, "stock_units": 19, "vegetarian": True},
}

#: Common ways customers say a topping, mapped to the catalog key.
INGREDIENT_ALIASES: dict[str, str] = {
    "cheese": "mozzarella",
    "mozz": "mozzarella",
    "fresh mozzarella": "mozzarella",
    "feta cheese": "feta",
    "extra mozzarella": "extra cheese",
    "double cheese": "extra cheese",
    "olives": "black olives",
    "olive": "black olives",
    "black olive": "black olives",
    "green olive": "green olives",
    "kalamata": "black olives",
    "onion": "red onion",
    "onions": "red onion",
    "red onions": "red onion",
    "peppers": "bell pepper",
    "pepper": "bell pepper",
    "bell peppers": "bell pepper",
    "green pepper": "bell pepper",
    "green peppers": "bell pepper",
    "mushroom": "mushrooms",
    "shrooms": "mushrooms",
    "jalapenos": "jalapeno",
    "jalapeno peppers": "jalapeno",
    "jalapeños": "jalapeno",
    "jalapeño": "jalapeno",
    "chicken": "grilled chicken",
    "basil": "fresh basil",
    "garlic": "roasted garlic",
    "sun dried tomatoes": "sun dried tomato",
    "sundried tomato": "sun dried tomato",
    "sundried tomatoes": "sun dried tomato",
    "pineapples": "pineapple",
    "ananas": "pineapple",
    "sausages": "sausage",
    "italian sausage": "sausage",
    "pepperonis": "pepperoni",
    "anchovy": "anchovies",
    "prosciutto": "ham",
    "vegan mozzarella": "vegan cheese",
    "dairy free cheese": "vegan cheese",
    "parmigiano": "parmesan",
    "parm": "parmesan",
}

# ---------------------------------------------------------------------------
# Menu
# ---------------------------------------------------------------------------

SIZES: dict[str, dict[str, Any]] = {
    "small": {"inches": 10, "base_price": 11.00, "slices": 6},
    "medium": {"inches": 14, "base_price": 15.00, "slices": 8},
    "large": {"inches": 18, "base_price": 19.00, "slices": 10},
}

CRUSTS: dict[str, dict[str, Any]] = {
    "hand tossed": {"upcharge": 0.00, "sizes": ["small", "medium", "large"]},
    "thin": {"upcharge": 0.00, "sizes": ["small", "medium", "large"]},
    "deep dish": {"upcharge": 2.50, "sizes": ["medium", "large"]},
    "gluten free": {"upcharge": 3.00, "sizes": ["small", "medium"]},
}

CRUST_ALIASES: dict[str, str] = {
    "hand-tossed": "hand tossed",
    "handtossed": "hand tossed",
    "regular": "hand tossed",
    "classic": "hand tossed",
    "original": "hand tossed",
    "thin crust": "thin",
    "new york": "thin",
    "ny": "thin",
    "deep-dish": "deep dish",
    "pan": "deep dish",
    "chicago": "deep dish",
    "gluten-free": "gluten free",
    "glutenfree": "gluten free",
    "gf": "gluten free",
}

SPECIALTY_PIZZAS: dict[str, dict[str, Any]] = {
    "adlc supreme": {
        "description": "Pepperoni, sausage, bacon, and hot honey.",
        "toppings": ["mozzarella", "pepperoni", "sausage", "bacon", "hot honey"],
        "prices": {"small": 19.75, "medium": 23.75, "large": 27.75},
    },
    "the monitoring margherita": {
        "description": "Crushed tomato, mozzarella, fresh basil, olive oil.",
        "toppings": ["mozzarella", "fresh basil", "oregano"],
        "prices": {"small": 12.25, "medium": 16.25, "large": 20.25},
    },
    "the golden dataset": {
        "description": "Mushrooms, bell pepper, red onion, black olives, spinach.",
        "toppings": [
            "mozzarella",
            "mushrooms",
            "bell pepper",
            "red onion",
            "black olives",
            "spinach",
        ],
        "prices": {"small": 18.00, "medium": 22.00, "large": 26.00},
    },
    "the spicy evaluator": {
        "description": "Grilled chicken, jalapeno, red onion, hot honey.",
        "toppings": ["mozzarella", "grilled chicken", "jalapeno", "red onion", "hot honey"],
        "prices": {"small": 17.25, "medium": 21.25, "large": 25.25},
    },
    "production pesto": {
        "description": "Pesto base, feta, sun dried tomato, roasted garlic.",
        "toppings": ["mozzarella", "feta", "sun dried tomato", "roasted garlic"],
        "prices": {"small": 16.00, "medium": 20.00, "large": 24.00},
    },
}

SIDES: dict[str, float] = {
    "garlic knots (6)": 6.50,
    "caesar salad": 8.00,
    "mozzarella sticks (6)": 7.50,
    "cannoli": 4.50,
    "fountain drink": 2.75,
}

# ---------------------------------------------------------------------------
# Delivery policy
#
# These mirror the ``delivery`` article in ``COMPANY_INFO``: change one and
# change the other, or the agent will quote a policy the code does not enforce.
# ---------------------------------------------------------------------------

#: Smallest order subtotal we will send out for delivery.
DELIVERY_MINIMUM = 25.00

#: Flat delivery fee, waived once the subtotal clears ``FREE_DELIVERY_OVER``.
DELIVERY_FEE = 3.99
FREE_DELIVERY_OVER = 35.00

# ---------------------------------------------------------------------------
# Live orders
# ---------------------------------------------------------------------------

#: Open and confirmed orders, keyed by conversation thread id.
ORDERS: dict[str, dict[str, Any]] = {}

_ORDER_SEQUENCE = itertools.count(1041)


def _normalize(text: str) -> str:
    return " ".join(str(text).strip().lower().replace("_", " ").split())


# ---------------------------------------------------------------------------
# Knowledge base lookups
# ---------------------------------------------------------------------------


def search_company_info(query: str, limit: int = 3) -> list[dict[str, Any]]:
    """Keyword search across the company knowledge base.

    Scores each article by how many query words hit its tags, title, or body,
    and returns the best ``limit`` matches.
    """
    words = [w for w in _normalize(query).split() if len(w) > 2]
    scored: list[tuple[int, dict[str, Any]]] = []

    for article in COMPANY_INFO:
        haystack = _normalize(f"{article['title']} {article['content']}")
        score = 0
        for word in words:
            if any(word in tag for tag in article["tags"]):
                score += 3
            elif word in haystack:
                score += 1
        if score:
            scored.append((score, article))

    scored.sort(key=lambda pair: pair[0], reverse=True)
    return [
        {"id": a["id"], "title": a["title"], "content": a["content"]}
        for _, a in scored[:limit]
    ]


# ---------------------------------------------------------------------------
# Menu lookups
# ---------------------------------------------------------------------------


@traceable
def get_ingredient(name: str) -> dict[str, Any] | None:
    """Look a topping up in the catalog, tolerating plurals and nicknames.

    Returns the catalog record (with ``name`` folded in) or ``None`` when the
    kitchen has never heard of the topping.

    Traced, so each lookup lands in LangSmith as a child run of whichever order
    tool made it, showing the full catalog record - ``stock_units`` included.
    That is a trace-only side effect: callers still receive the same dict they
    always did, and the order tools pass only topping *names* into their return
    values, so nothing here reaches the model's context.
    """
    key = _normalize(name)
    key = INGREDIENT_ALIASES.get(key, key)

    if key not in INGREDIENTS and key.endswith("s"):
        singular = key[:-1]
        key = INGREDIENT_ALIASES.get(singular, singular)

    record = INGREDIENTS.get(key)
    if record is None:
        return None
    return {"name": key, **record}


def get_crust(name: str) -> dict[str, Any] | None:
    """Look a crust up in the menu, tolerating hyphenation and nicknames."""
    key = _normalize(name)
    key = CRUST_ALIASES.get(key, key)
    record = CRUSTS.get(key)
    if record is None:
        return None
    return {"name": key, **record}


def get_specialty_pizza(name: str) -> dict[str, Any] | None:
    """Look up a specialty pizza by its menu name."""
    key = _normalize(name)
    record = SPECIALTY_PIZZAS.get(key)
    if record is None:
        return None
    return {"name": key, **record}


def list_toppings(in_stock_only: bool = True) -> list[dict[str, Any]]:
    """Return the topping catalog, optionally hiding anything out of stock."""
    toppings = []
    for name, record in sorted(INGREDIENTS.items()):
        if in_stock_only and record["stock_units"] <= 0:
            continue
        toppings.append({"name": name, **record})
    return toppings


def format_menu_markdown() -> str:
    """Build a compact menu that renders cleanly in a browser and a terminal."""
    lines = [
        "## 🍕 LangSlice Menu",
        "",
        "### Specialty Pizzas",
        "",
        "| Pizza | Toppings | Small | Medium | Large |",
        "|:--|:--|--:|--:|--:|",
    ]

    for name, spec in SPECIALTY_PIZZAS.items():
        prices = spec["prices"]
        lines.append(
            f"| **{name.title()}** | {spec['description']} | "
            f"${prices['small']:.2f} | ${prices['medium']:.2f} | "
            f"${prices['large']:.2f} |"
        )

    lines.extend(
        [
            "",
            "### Build Your Pizza",
            "",
            "| Size | Diameter | Slices | Base price |",
            "|:--|--:|--:|--:|",
        ]
    )
    for name, spec in SIZES.items():
        lines.append(
            f"| **{name.title()}** | {spec['inches']}\" | {spec['slices']} | "
            f"${spec['base_price']:.2f} |"
        )

    lines.extend(
        [
            "",
            "### Choose a Crust",
            "",
            "| Crust | Upcharge | Available sizes |",
            "|:--|--:|:--|",
        ]
    )
    for name, spec in CRUSTS.items():
        price = "Included" if spec["upcharge"] == 0 else f"+${spec['upcharge']:.2f}"
        sizes = ", ".join(size.title() for size in spec["sizes"])
        lines.append(f"| **{name.title()}** | {price} | {sizes} |")

    lines.extend(
        [
            "",
            "### Add Toppings",
            "",
            "*Prices are per pizza.*",
        ]
    )
    toppings_by_category: dict[str, list[dict[str, Any]]] = {}
    for topping in list_toppings(in_stock_only=False):
        toppings_by_category.setdefault(topping["category"], []).append(topping)

    category_order = ("cheese", "meat", "vegetable", "fruit", "herb", "finish")
    for category in category_order:
        toppings = toppings_by_category.get(category, [])
        if not toppings:
            continue
        lines.extend(
            [
                "",
                f"#### {category.title()}",
                "",
                "| Topping | Price |",
                "|:--|--:|",
            ]
        )
        for topping in toppings:
            price = (
                "Included" if topping["price"] == 0 else f"${topping['price']:.2f}"
            )
            lines.append(f"| **{topping['name'].title()}** | {price} |")

    lines.extend(
        [
            "",
            "### Sides & Drinks",
            "",
            "| Item | Price |",
            "|:--|--:|",
        ]
    )
    for name, price in SIDES.items():
        lines.append(f"| **{name.title()}** | ${price:.2f} |")

    lines.extend(
        [
            "",
            "*Pizza prices include tomato sauce and mozzarella. Crust and topping "
            "upcharges are added to the base price.*",
        ]
    )
    return "\n".join(lines)


def format_menu_terminal() -> str:
    """Build a line-oriented menu for terminals that do not render Markdown."""
    lines = ["LANGSLICE MENU", "==============", "", "SPECIALTY PIZZAS"]
    for name, spec in SPECIALTY_PIZZAS.items():
        prices = spec["prices"]
        price_text = " · ".join(
            f"{size.title()} ${prices[size]:.2f}" for size in SIZES
        )
        lines.extend(
            [f"  {name.title()}", f"    {spec['description']}", f"    {price_text}"]
        )

    lines.extend(["", "BUILD YOUR PIZZA"])
    for name, spec in SIZES.items():
        details = f'{spec["inches"]}" · {spec["slices"]} slices'
        lines.append(f"  {name.title():<8} {details:<18} ${spec['base_price']:.2f}")

    lines.extend(["", "CRUSTS"])
    for name, spec in CRUSTS.items():
        price = "included" if spec["upcharge"] == 0 else f"+${spec['upcharge']:.2f}"
        sizes = ", ".join(spec["sizes"])
        lines.append(f"  {name.title():<14} {price:<9} ({sizes})")

    lines.extend(["", "ADD TOPPINGS (price per pizza)"])
    toppings_by_category: dict[str, list[dict[str, Any]]] = {}
    for topping in list_toppings(in_stock_only=False):
        toppings_by_category.setdefault(topping["category"], []).append(topping)
    category_order = ("cheese", "meat", "vegetable", "fruit", "herb", "finish")
    for category in category_order:
        toppings = toppings_by_category.get(category, [])
        if not toppings:
            continue
        lines.append(f"  {category.title()}")
        for topping in toppings:
            price = "included" if topping["price"] == 0 else f"${topping['price']:.2f}"
            lines.append(f"    {topping['name'].title():<22} {price}")

    lines.extend(["", "SIDES & DRINKS"])
    for name, price in SIDES.items():
        lines.append(f"  {name.title():<25} ${price:.2f}")

    lines.extend(
        [
            "",
            "Pizza prices include tomato sauce and mozzarella.",
            "Crust and topping upcharges are added to the base price.",
        ]
    )
    return "\n".join(lines)


def get_menu() -> dict[str, Any]:
    """Return the full menu: sizes, crusts, specialty pizzas, toppings, sides."""
    return {
        "display_markdown": format_menu_markdown(),
        "base_price_includes": (
            "Every pizza's base price includes tomato sauce and mozzarella. "
            "Topping prices below are per-pizza upcharges on top of the base "
            "price and the crust upcharge; mozzarella is listed at 0.00 because "
            "it is already included."
        ),
        "sizes": {
            name: {
                "diameter_inches": spec["inches"],
                "slices": spec["slices"],
                "base_price": spec["base_price"],
            }
            for name, spec in SIZES.items()
        },
        "crusts": {
            name: {"upcharge": spec["upcharge"], "available_sizes": spec["sizes"]}
            for name, spec in CRUSTS.items()
        },
        "specialty_pizzas": {
            name: {
                "description": spec["description"],
                "toppings": spec["toppings"],
                "prices": spec["prices"],
            }
            for name, spec in SPECIALTY_PIZZAS.items()
        },
        "toppings": [
            {"name": t["name"], "category": t["category"], "price": t["price"]}
            for t in list_toppings(in_stock_only=False)
        ],
        "sides": SIDES,
    }


def _price_line(label: str, amount: float) -> dict[str, Any]:
    """One component of a pizza's price. Free components say so out loud.

    Mozzarella and the standard crusts cost nothing, but they are still on the
    pizza the customer sees, so they get a line rather than being dropped - a
    breakdown that silently omits them reads as an incomplete accounting.
    """
    return {
        "label": label if amount else f"{label} (included)",
        "amount": round(amount, 2),
    }


def price_breakdown(size: str, crust: str, toppings: list[str]) -> dict[str, Any]:
    """Itemize a pizza's price: size base, crust upcharge, then each topping.

    This is the single source of truth for what a pizza costs - ``price_pizza``
    sums these very lines, so an itemized breakdown cannot drift away from the
    ``unit_price`` the customer was quoted.
    """
    lines = [
        _price_line(f"{size} base", SIZES[size]["base_price"]),
        _price_line(f"{crust} crust", CRUSTS[crust]["upcharge"]),
    ]
    for topping in toppings:
        record = INGREDIENTS.get(topping)
        if record is not None:
            lines.append(_price_line(topping, record["price"]))
    return {
        "lines": lines,
        "unit_price": round(sum(line["amount"] for line in lines), 2),
    }


def price_pizza(size: str, crust: str, toppings: list[str]) -> float:
    """Price a single pizza from its size, crust, and resolved toppings."""
    return price_breakdown(size, crust, toppings)["unit_price"]


# ---------------------------------------------------------------------------
# Order lifecycle
# ---------------------------------------------------------------------------


def new_order(thread_id: str, customer_name: str, order_type: str, address: str | None) -> dict[str, Any]:
    """Create (and register) a fresh open order for this conversation."""
    order = {
        "order_id": f"LS-{next(_ORDER_SEQUENCE)}",
        "customer_name": customer_name,
        "order_type": order_type,
        "address": address,
        "pizzas": [],
        "sides": [],
        "status": "open",
    }
    ORDERS[thread_id] = order
    return order


def get_order(thread_id: str) -> dict[str, Any] | None:
    """Return this conversation's order, or ``None`` if none has been started."""
    return ORDERS.get(thread_id)


def clear_order(thread_id: str) -> None:
    """Forget this conversation's order (used by the chat UI's reset button)."""
    ORDERS.pop(thread_id, None)


def renumber_pizzas(order: dict[str, Any]) -> None:
    """Keep ``pizza_number`` in sync with position in the order."""
    for index, pizza in enumerate(order["pizzas"], start=1):
        pizza["pizza_number"] = index


def build_pizza(size: str, crust: str, toppings: list[str], quantity: int, notes: str | None) -> dict[str, Any]:
    """Assemble a pizza line item (not yet attached to an order)."""
    pricing = price_breakdown(size, crust, toppings)
    return {
        "pizza_number": 0,
        "size": size,
        "crust": crust,
        "toppings": list(toppings),
        "quantity": quantity,
        "notes": notes,
        "unit_price": pricing["unit_price"],
        "price_lines": pricing["lines"],
    }


def copy_pizza(pizza: dict[str, Any]) -> dict[str, Any]:
    """Deep copy a pizza line item."""
    return copy.deepcopy(pizza)


def order_summary(order: dict[str, Any]) -> dict[str, Any]:
    """Customer-facing view of an order, with line items and totals."""
    renumber_pizzas(order)

    lines = []
    subtotal = 0.0
    for pizza in order["pizzas"]:
        line_total = round(pizza["unit_price"] * pizza["quantity"], 2)
        subtotal += line_total
        # Named for the figure it adds up to, not for the line item, so nothing
        # downstream reads a per-pizza itemization against a multiplied total.
        # Recomputed only for a pizza built before the field existed.
        price_lines = pizza.get("price_lines") or price_breakdown(
            pizza["size"], pizza["crust"], pizza["toppings"]
        )["lines"]
        lines.append(
            {
                "pizza_number": pizza["pizza_number"],
                "quantity": pizza["quantity"],
                "size": pizza["size"],
                "crust": pizza["crust"],
                "specialty_pizza": pizza.get("specialty_pizza"),
                "toppings": pizza["toppings"],
                "notes": pizza["notes"],
                "unit_price": pizza["unit_price"],
                "unit_price_lines": price_lines,
                "line_total": line_total,
            }
        )

    side_lines = []
    for side in order["sides"]:
        line_total = round(side["price"] * side["quantity"], 2)
        subtotal += line_total
        side_lines.append({**side, "line_total": line_total})

    delivery_fee = 0.0
    if order["order_type"] == "delivery" and subtotal < FREE_DELIVERY_OVER:
        delivery_fee = DELIVERY_FEE

    subtotal = round(subtotal, 2)
    tax = round(subtotal * 0.08875, 2)
    total = round(subtotal + tax + delivery_fee, 2)

    return {
        "order_id": order["order_id"],
        "status": order["status"],
        "customer_name": order["customer_name"],
        "order_type": order["order_type"],
        "address": order["address"],
        "pizzas": lines,
        "sides": side_lines,
        "subtotal": subtotal,
        "delivery_fee": delivery_fee,
        "tax": tax,
        "total": total,
    }
```

```json
{
  "dependencies": [
    "."
  ],
  "graphs": {
    "pizza_agent": "./agent.py:pizza_agent"
  },
  "env": "../.env",
  "http": {
    "app": "./ui/app.py:app"
  }
}
```

---

## Documento: `02-Modulo-2-Pruebas-Test.md`

### Experimentos › Experimento A: la línea base

```bash
cd lca-langsmith-essentials/langgraph-agent
uv run python eval.py
```

### Capstone · Probar tu agente antes de producción › El ejercicio

```bash
# DELETE
{
    "id": "gluten-free-crust",
    "title": "Gluten-free crust",
    "tags": [
        "gluten",
        "gluten-free",
        "glutenfree",
        "celiac",
        "wheat",
        "crust",
        "crusts",
        "size",
        "sizes",
    ],
    "content": (
        "Gluten-free crust is available in all three sizes - small, medium, "
        "and large - for $3.00 extra. It is a rice and tapioca flour blend, "
        "par-baked before it is topped. The dough is prepped in the same "
        "kitchen as our regular dough, so we cannot promise a celiac-safe "
        "pizza."
    ),
},
```

### Código fuente del repositorio › Siguiente

```python
"""Code evaluator for out-of-stock ingredients in pizza orders."""

import json

import database as db


def ingredient_stock_evaluator(run, example=None):
    outputs = run.outputs if hasattr(run, "outputs") else run.get("outputs", {})
    outputs = outputs or {}

    for message in reversed(outputs.get("messages", [])):
        if isinstance(message, dict):
            role = message.get("role") or message.get("type")
            content = message.get("content")
        else:
            role = message.type
            content = message.content

        if role != "tool":
            continue

        result = json.loads(content)
        order = result.get("order")
        if not order:
            continue

        out_of_stock = {
            topping
            for pizza in order["pizzas"]
            for topping in pizza["toppings"]
            if db.get_ingredient(topping)["stock_units"] <= 0
        }

        return {
            "score": 0 if out_of_stock else 1,
            "comment": (
                f"Out-of-stock ingredients added: {', '.join(sorted(out_of_stock))}"
                if out_of_stock
                else "All ordered ingredients are in stock."
            ),
        }

    return {"score": 1, "comment": "No order found."}
```

```python
"""Run the pizza agent and stock evaluator against a LangSmith dataset."""

import os
import uuid

from langchain.messages import AIMessage, HumanMessage
from langsmith import evaluate

from agent import GREETING, pizza_agent
from stock_evaluator import ingredient_stock_evaluator


def evaluation_target(inputs: dict) -> dict:
    history = [AIMessage(content=GREETING)]
    thread_id = f"eval-{uuid.uuid4()}"

    for message in inputs.get("messages", []):
        # Examples created from LangSmith traces use LangChain's serialized
        # message shape (``type=human``), while hand-authored examples often
        # use the OpenAI shape (``role=user``). Accept both.
        message_type = message.get("role") or message.get("type")
        if message_type not in {"user", "human"}:
            continue

        history.append(HumanMessage(content=message["content"]))
        result = pizza_agent.invoke(
            {"messages": history},
            config={"configurable": {"thread_id": thread_id}},
        )
        history = result["messages"]

    return {"messages": history}


def main() -> None:
    dataset = os.environ["DATASET_NAME"]

    evaluate(
        evaluation_target,
        data=dataset,
        evaluators=[ingredient_stock_evaluator],
        experiment_prefix="stock-fixed",
    )


if __name__ == "__main__":
    main()
```

---

## Documento: `03-Modulo-3-Despliegue-Deploy.md`

### Despliegues (Deployments) › Tres comandos, un agente sin cambios

```bash
cd lca-langsmith-essentials/langgraph-agent
uv run langgraph deploy --name langslice-deployment
```

---

## Documento: `04-Modulo-4-Monitorizacion-Monitor.md`

### Evaluadores online y automatizaciones › Llega el turno

```bash
cd lca-langsmith-essentials/langgraph-agent/traces
uv run python upload_traces.py --input traces-2.json
```

### Capstone · Monitorización en producción › El ejercicio

```bash
cd lca-langsmith-essentials/langgraph-agent/traces
uv run python upload_traces.py --input traces-4.json
```

---

## Documento: `05-Modulo-5-Cerrando-el-bucle-y-Engine.md`

### Código fuente del repositorio › Siguiente

````markdown
# The two planted bugs

> **Spoilers.** This is the answer key. Read it after you have worked through
> the traces.

The pizzeria agent has two bugs in it on purpose. Both live in `agent.py` tool
implementations, not in the prompt or the graph, so the traces show a healthy
agent doing the wrong thing. Both reproduce identically in `langgraph-agent/` and
`claude-sdk-agent/`.

The span names used below are the LangGraph agent's. In `claude-sdk-agent/` the
tool spans carry their MCP prefix, so `add_pizza_to_order` appears as
`mcp__pizzeria__add_pizza_to_order`, and model calls are named
`claude.assistant.turn` rather than `ChatOpenAI`. The `get_ingredient` child runs
that matter for the first bug are named the same in both.

For each bug, the evidence sits in the trace but never in the model's context.
That is why they fire on every run, and it is also why you can diagnose them
from LangSmith without opening `database.py`.

---

## Bug 1: stock is never checked when adding a pizza

**Where:** `add_pizza_to_order` in `agent.py`, the topping resolution loop.

Toppings are resolved against the ingredient catalog and rejected only when the
catalog has never heard of them. Nothing reads `stock_units`, so a topping the
kitchen is out of today lands on the order.

```python
for requested in toppings:
    ingredient = db.get_ingredient(requested)
    if ingredient is None:            # only checks existence
        unknown.append(requested)
    else:
        resolved.append(ingredient)   # never checks ingredient["stock_units"]
````

```python
resolved: list[dict[str, Any]] = []
unknown: list[str] = []
out_of_stock: list[str] = []
```

```python
for requested in requested_toppings:
    ingredient = db.get_ingredient(requested)
    if ingredient is None:
        unknown.append(requested)
    elif ingredient["stock_units"] <= 0:
        out_of_stock.append(requested)
    else:
        resolved.append(ingredient)
```

```python
if out_of_stock:
    return {
        "status": "rejected",
        "reason": "out_of_stock",
        "message": f"We're out of: {', '.join(out_of_stock)}.",
        "out_of_stock_toppings": out_of_stock,
        "available_toppings": [t["name"] for t in db.list_toppings()],
    }
```

### Bug 2: the delivery minimum is measured against sides only › Siguiente

```python
if order["order_type"] == "delivery":
    subtotal = sum(side["price"] * side["quantity"] for side in order["sides"])
    if subtotal < db.DELIVERY_MINIMUM:      # pizzas never counted
        ...
```

```python
if order["order_type"] == "delivery":
    subtotal = float(db.order_summary(order)["subtotal"])
    if subtotal < db.DELIVERY_MINIMUM:
        ...
```

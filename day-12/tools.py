"""Class 9 tools, plus three new ones for Class 12 (agents).

New in Class 12:
  find_orders_by_email   READ    the customer lost the order ID
  escalate_to_human      ACTION  hand the ticket to a person (the agent's "I can't do this safely")
  cancel_order           ACTION  Lab B: written below, but NOT given to the model yet

The model never runs these. It ASKS to run one (name + arguments), our code runs it,
and we send the result back. So every function:
  - takes simple, clearly named arguments
  - returns a dict (sent back as JSON)
  - returns {"error": "..."} with a helpful message instead of crashing
"""
import json
import sqlite3
import zlib
from datetime import date
from pathlib import Path

DB = Path(__file__).with_name("orders.db")
RETURN_WINDOW_DAYS = 10
NEVER_RETURNABLE = {"giftcard"}
NOT_RETURNABLE_ONCE_OPENED = {"earbuds"}


def _db():
    if not DB.exists():
        raise SystemExit("orders.db not found. Run:  python create_db.py")
    con = sqlite3.connect(DB)
    con.row_factory = sqlite3.Row
    return con


def _clean_id(order_id: str) -> str:
    return order_id.strip().upper()


# ---------------- READ tools: safe, no side effects ----------------
def get_order(order_id: str) -> dict:
    con = _db()
    o = con.execute("SELECT * FROM orders WHERE order_id = ?", (_clean_id(order_id),)).fetchone()
    if o is None:
        return {"error": f"No order {order_id} found. Ask the customer to check the order ID "
                         f"(format ORD-12345, printed on the invoice and the order email)."}
    items = con.execute("SELECT product, model, category, price, quantity, opened FROM order_items "
                        "WHERE order_id = ?", (o["order_id"],)).fetchall()
    return {"order_id": o["order_id"], "status": o["status"], "order_date": o["order_date"],
            "delivered_date": o["delivered_date"], "total": o["total"], "payment_method": o["payment_method"],
            "items": [dict(i) | {"opened": bool(i["opened"])} for i in items]}


def check_return_eligibility(order_id: str) -> dict:
    """Applies the return policy IN CODE (dates and rules are not the model's job)."""
    order = get_order(order_id)
    if "error" in order:
        return order
    if order["status"] != "delivered":
        return {"order_id": order["order_id"], "eligible": False,
                "reason": f"Order status is '{order['status']}'. Only delivered orders can be returned."}
    days = (date.today() - date.fromisoformat(order["delivered_date"])).days
    items = []
    for it in order["items"]:
        if it["category"] in NEVER_RETURNABLE:
            ok, why = False, "Gift cards cannot be returned."
        elif days > RETURN_WINDOW_DAYS:
            ok, why = False, f"Delivered {days} days ago; the return window is {RETURN_WINDOW_DAYS} days."
        elif it["opened"] and it["category"] in NOT_RETURNABLE_ONCE_OPENED:
            ok, why = False, "Earbuds cannot be returned once opened. If faulty, a replacement is possible if reported within 48 hours of delivery."
        elif it["opened"]:
            ok, why = False, "Opened items can only be returned if they arrived damaged or faulty (report within 48 hours with photos)."
        else:
            ok, why = True, "Unopened and within the return window."
        items.append({"product": it["product"], "eligible": ok, "reason": why})
    return {"order_id": order["order_id"], "days_since_delivery": days,
            "return_window_days": RETURN_WINDOW_DAYS, "items": items}


def get_refund_status(order_id: str) -> dict:
    con = _db()
    rows = con.execute("SELECT refund_id, amount, status, requested_on, paid_on, reason FROM refunds "
                       "WHERE order_id = ?", (_clean_id(order_id),)).fetchall()
    if not rows:
        return {"order_id": _clean_id(order_id), "refunds": [], "note": "No refunds found for this order."}
    return {"order_id": _clean_id(order_id), "refunds": [dict(r) for r in rows]}


def search_help_docs(query: str) -> dict:
    """RAG from Classes 7-8, now just one more tool."""
    from rag_core import retrieve                       # imported here: only needs the store if used
    hits = retrieve(query, mode="hybrid", k=3)
    return {"results": [{"id": h["id"], "section": h["section"], "text": h["text"]} for h in hits]}


def find_orders_by_email(email: str) -> dict:
    """For customers who lost the order ID. Only use with the email the customer gave themselves."""
    con = _db()
    c = con.execute("SELECT customer_id, name FROM customers WHERE lower(email) = ?",
                    (email.strip().lower(),)).fetchone()
    if c is None:
        return {"error": f"No customer with email {email}. Ask the customer to check it, or for the order ID."}
    rows = con.execute("SELECT order_id, order_date, status FROM orders WHERE customer_id = ? "
                       "ORDER BY order_date DESC LIMIT 5", (c["customer_id"],)).fetchall()
    orders = []
    for o in rows:
        items = con.execute("SELECT product FROM order_items WHERE order_id = ?", (o["order_id"],)).fetchall()
        orders.append(dict(o) | {"products": [i["product"] for i in items]})
    return {"customer_name": c["name"], "recent_orders": orders}


# ---------------- ACTION tools: change something -> a human approves ----------------
def request_refund(order_id: str, amount: float, reason: str) -> dict:
    """Never pays out. It only creates a request that a human agent must approve."""
    order = get_order(order_id)
    if "error" in order:
        return order
    if amount <= 0 or amount > order["total"]:
        return {"error": f"Amount must be between 1 and the order total (Rs {order['total']:,.0f})."}
    con = _db()
    n = con.execute("SELECT COUNT(*) FROM refunds").fetchone()[0]
    ref = f"REF-{9000 + n}"
    con.execute("INSERT INTO refunds VALUES (?,?,?,?,?,?,?)",
                (ref, order["order_id"], amount, "awaiting_approval", date.today().isoformat(), None, reason))
    con.commit()
    note = " Refunds above Rs 10,000 also need a manager's review (1-2 working days)." if amount > 10000 else ""
    return {"refund_id": ref, "status": "awaiting_approval",
            "message": "Request created. A human agent must approve it. Do NOT tell the customer the refund "
                       "is approved; say it has been raised for review." + note}


def escalate_to_human(summary: str, priority: str) -> dict:
    """The agent's safe way out: a person takes over. (In a real system: create a ticket in the helpdesk.)"""
    if priority not in ("low", "medium", "high"):
        return {"error": "priority must be low, medium or high"}
    return {"handoff_id": f"HUM-{zlib.crc32(summary.encode()) % 10000:04d}", "status": "queued",
            "message": "A support agent will reply within 1 working day. Tell the customer this."}


def cancel_order(order_id: str, reason: str) -> dict:
    """Lab B. Only orders that are still 'processing' can be cancelled (checked IN CODE)."""
    order = get_order(order_id)
    if "error" in order:
        return order
    if order["status"] != "processing":
        return {"error": f"Order is '{order['status']}'. Only orders still processing can be cancelled. "
                         f"For shipped orders the customer can refuse delivery or return it after delivery."}
    con = _db()
    con.execute("UPDATE orders SET status = 'cancelled' WHERE order_id = ?", (order["order_id"],))
    con.commit()
    return {"order_id": order["order_id"], "status": "cancelled",
            "message": f"Cancelled. Rs {order['total']:,.0f} will be refunded to the original payment method in 5-7 working days."}


# ---------------- the descriptions the model sees ----------------
def _tool(name, description, properties):
    return {"type": "function", "name": name, "description": description, "strict": True,
            "parameters": {"type": "object", "properties": properties,
                           "required": list(properties), "additionalProperties": False}}


ORDER_ID = {"type": "string", "description": "The order ID, format ORD-12345"}

TOOLS = [
    _tool("get_order", "Look up one order: status, dates, total, payment method and items. "
          "Use when the customer gives an order ID.", {"order_id": ORDER_ID}),
    _tool("check_return_eligibility", "Check whether the items in a delivered order can be returned under "
          "our policy. Always use this before telling a customer they can or cannot return something.",
          {"order_id": ORDER_ID}),
    _tool("get_refund_status", "List refunds for an order and their status "
          "(requested, awaiting_approval, approved, paid).", {"order_id": ORDER_ID}),
    _tool("search_help_docs", "Search the help-centre documents for policies, how-tos, product facts "
          "and error codes. Use for general questions that don't need a specific order.",
          {"query": {"type": "string", "description": "A short search query, e.g. 'refund to gift card'"}}),
    _tool("request_refund", "Raise a refund request for HUMAN APPROVAL. It does not pay anything. "
          "Only use after check_return_eligibility, or when the customer reports a duplicate charge.",
          {"order_id": ORDER_ID,
           "amount": {"type": "number", "description": "Amount in rupees, not more than the order total"},
           "reason": {"type": "string", "description": "One sentence explaining why"}}),
    # new in Class 12
    _tool("find_orders_by_email", "Find a customer's 5 most recent orders by THEIR email address. "
          "Use only when the customer has given their email but not the order ID.",
          {"email": {"type": "string", "description": "The email the customer gave"}}),
    _tool("escalate_to_human", "Hand the ticket to a human agent. Use when the customer is angry or "
          "threatening, the request is outside your tools or policy, or you are not sure what is safe.",
          {"summary": {"type": "string", "description": "2-3 sentences: what the customer wants and what you found"},
           "priority": {"type": "string", "enum": ["low", "medium", "high"]}}),
    # LAB B: write the description for cancel_order here, then add "cancel_order" to ACTION_TOOLS in agent.py
]

FUNCTIONS = {"get_order": get_order, "check_return_eligibility": check_return_eligibility,
             "get_refund_status": get_refund_status, "search_help_docs": search_help_docs,
             "request_refund": request_refund, "find_orders_by_email": find_orders_by_email,
             "escalate_to_human": escalate_to_human, "cancel_order": cancel_order}


def run_tool(name: str, arguments_json: str) -> str:
    """Run the function the model asked for. Never crash: return errors as JSON the model can read."""
    try:
        args = json.loads(arguments_json)
        return json.dumps(FUNCTIONS[name](**args))
    except KeyError:
        return json.dumps({"error": f"Unknown tool {name}"})
    except SystemExit:
        raise
    except Exception as e:
        return json.dumps({"error": f"{type(e).__name__}: {e}"})


if __name__ == "__main__":                              # try the tools WITHOUT the model
    print(json.dumps(find_orders_by_email("kavya.i@example.com"), indent=2))
    print(json.dumps(cancel_order("ORD-90111", "test"), indent=2))   # shipped: refused by code

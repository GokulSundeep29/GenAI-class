"""Class 9 (reused in Class 12) - Creates orders.db: a small SQLite database of customers, orders, items and refunds.

Run:   python create_db.py        (once; run again any time to reset the data)

Dates are set relative to TODAY, so the demo orders always behave the same way:
  ORD-88213  delivered 4 days ago, customer says she was charged twice (a refund is pending)
  ORD-90111  shipped 9 days ago, still not delivered
  ORD-77120  laptop delivered 2 days ago, Rs 79,990 (a large refund needs a manager)
  ORD-66501  earbuds delivered 6 days ago, OPENED (earbuds can't be returned once opened)
  ORD-55012  phone delivered 15 days ago (outside the 10-day window)
  ORD-44120  paid by gift card, already returned and refunded
  ORD-93007  phone ordered yesterday, still 'processing' (can be cancelled: Class 12 Lab B)
"""
import random
import sqlite3
from datetime import date, timedelta
from pathlib import Path

DB = Path(__file__).with_name("orders.db")
TODAY = date.today()


def d(days_ago: int | None) -> str | None:
    return None if days_ago is None else (TODAY - timedelta(days=days_ago)).isoformat()


CUSTOMERS = [
    (1, "Priya Sharma", "priya.s@example.com", "Chennai"), (2, "Rahul Verma", "rahul.v@example.com", "Delhi"),
    (3, "Kavya Iyer", "kavya.i@example.com", "Bengaluru"), (4, "Arjun Nair", "arjun.n@example.com", "Kochi"),
    (5, "Meera Pillai", "meera.p@example.com", "Chennai"), (6, "Sanjay Rao", "sanjay.r@example.com", "Hyderabad"),
    (7, "Divya Menon", "divya.m@example.com", "Mumbai"), (8, "Vikram Singh", "vikram.s@example.com", "Pune"),
    (9, "Ananya Das", "ananya.d@example.com", "Kolkata"), (10, "Karthik Raj", "karthik.r@example.com", "Coimbatore"),
]

CATALOG = [  # product, model, category, price
    ("Nova X5 phone", "NX5-128", "phone", 18999), ("Nova X6 Pro phone", "NX6P-256", "phone", 31999),
    ("Nova X3 phone", "NX3-64", "phone", 9999), ("Zentro 14 Plus laptop", "ZT14P-i7", "laptop", 79990),
    ("Zentro 12 laptop", "ZT12-i5", "laptop", 46990), ("AirBeat 3 earbuds", "AB3", "earbuds", 2499),
    ("AirBeat 4 Pro earbuds", "AB4P", "earbuds", 6499), ("Phone case", "CASE-01", "accessory", 499),
    ("33W charger", "CHG-33", "accessory", 1499), ("CleanWave washing machine", "CW-7FL", "appliance", 32990),
    ("FrostAir split AC", "FA-15I", "appliance", 38990), ("Gift card Rs 1,000", "GC-1000", "giftcard", 1000),
]
BY_MODEL = {m: (p, m, c, pr) for p, m, c, pr in CATALOG}

# order_id, customer, order_days_ago, status, delivered_days_ago, payment, [(model, qty, opened)]
DEMO_ORDERS = [
    ("ORD-88213", 1, 7, "delivered", 4, "card", [("CASE-01", 2, 1), ("CHG-33", 1, 0)]),
    ("ORD-90111", 2, 9, "shipped", None, "upi", [("AB4P", 1, 0)]),
    ("ORD-77120", 6, 5, "delivered", 2, "card", [("ZT14P-i7", 1, 1)]),
    ("ORD-66501", 3, 9, "delivered", 6, "upi", [("AB3", 1, 1)]),
    ("ORD-55012", 4, 19, "delivered", 15, "netbanking", [("NX5-128", 1, 1)]),
    ("ORD-44120", 5, 25, "returned", 21, "giftcard", [("NX3-64", 1, 0)]),
    ("ORD-93007", 7, 1, "processing", None, "upi", [("NX6P-256", 1, 0)]),
]
# refund_id, order_id, amount, status, requested_days_ago, paid_days_ago, reason
DEMO_REFUNDS = [
    ("REF-3001", "ORD-88213", 2497.0, "requested", 2, None, "Customer reports a duplicate charge"),
    ("REF-2950", "ORD-44120", 9999.0, "paid", 18, 16, "Returned unopened within 10 days"),
]


def main():
    if DB.exists():
        DB.unlink()
    con = sqlite3.connect(DB)
    con.executescript("""
    CREATE TABLE customers (customer_id INTEGER PRIMARY KEY, name TEXT, email TEXT, city TEXT);
    CREATE TABLE orders (order_id TEXT PRIMARY KEY, customer_id INTEGER, order_date TEXT, status TEXT,
                         delivered_date TEXT, total REAL, payment_method TEXT);
    CREATE TABLE order_items (order_id TEXT, product TEXT, model TEXT, category TEXT, price REAL,
                              quantity INTEGER, opened INTEGER);
    CREATE TABLE refunds (refund_id TEXT PRIMARY KEY, order_id TEXT, amount REAL, status TEXT,
                          requested_on TEXT, paid_on TEXT, reason TEXT);
    """)
    con.executemany("INSERT INTO customers VALUES (?,?,?,?)", CUSTOMERS)

    rng = random.Random(9)
    orders = list(DEMO_ORDERS)
    for n in range(40):                                    # background orders for the SQL questions
        status = rng.choice(["delivered"] * 6 + ["shipped", "processing", "cancelled", "returned"])
        order_ago = rng.randint(1, 60)
        delivered_ago = max(order_ago - rng.randint(2, 6), 0) if status in ("delivered", "returned") else None
        items = [(rng.choice(CATALOG)[1], rng.choice([1, 1, 1, 2]), rng.choice([0, 1])) for _ in range(rng.randint(1, 3))]
        orders.append((f"ORD-{60000 + n * 637}", rng.randint(1, 10), order_ago, status, delivered_ago,
                       rng.choice(["card", "upi", "netbanking", "cod", "giftcard"]), items))

    for oid, cust, o_ago, status, d_ago, pay, items in orders:
        total = sum(BY_MODEL[m][3] * q for m, q, _ in items)
        con.execute("INSERT INTO orders VALUES (?,?,?,?,?,?,?)", (oid, cust, d(o_ago), status, d(d_ago), total, pay))
        for m, q, opened in items:
            p, model, cat, price = BY_MODEL[m]
            con.execute("INSERT INTO order_items VALUES (?,?,?,?,?,?,?)", (oid, p, model, cat, price, q, opened))

    refunds = list(DEMO_REFUNDS)
    for i, (oid, _, o_ago, status, d_ago, pay, items) in enumerate(orders[len(DEMO_ORDERS):]):
        if status in ("returned", "cancelled"):
            total = sum(BY_MODEL[m][3] * q for m, q, _ in items)
            paid = rng.choice([True, True, False])
            refunds.append((f"REF-{4000 + i}", oid, float(total), "paid" if paid else "approved",
                            max(o_ago - 3, 1), max(o_ago - 6, 0) if paid else None, f"Order {status}"))
    con.executemany("INSERT INTO refunds VALUES (?,?,?,?,?,?,?)",
                    [(r, o, a, s, d(rq), d(pd), why) for r, o, a, s, rq, pd, why in refunds])
    con.commit()
    counts = {t: con.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0]
              for t in ("customers", "orders", "order_items", "refunds")}
    con.close()
    print(f"Created {DB.name}: {counts}")


if __name__ == "__main__":
    main()

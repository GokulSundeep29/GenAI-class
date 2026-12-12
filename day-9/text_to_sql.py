"""Class 9 - Part C: questions about the data, answered with SQL the model writes and our code checks.
(Slides: why-sql, sql-safety, sql-code)

Run:   python create_db.py         (once)
       python text_to_sql.py       # example questions, including two that must be blocked
       python text_to_sql.py "Which city has the most orders?"

For STAFF, not customers: "how many refunds over Rs 10,000 this month?" needs a query, not a tool per question.
Safety is in CODE, not in the prompt:
  1. read-only connection (the database itself refuses writes)
  2. one SELECT statement only; no INSERT/UPDATE/DELETE/DROP/ATTACH/PRAGMA
  3. no personal data columns (email)
  4. a LIMIT on rows and a time limit
"""
import re
import sqlite3
import sys
import time
from datetime import date

from dotenv import load_dotenv
from openai import OpenAI
from pydantic import BaseModel, Field

from tools import DB

load_dotenv()
client = OpenAI(timeout=60, max_retries=2)
MODEL = "gpt-5.4-mini"

SCHEMA = """customers(customer_id INTEGER, name TEXT, email TEXT, city TEXT)
orders(order_id TEXT, customer_id INTEGER, order_date TEXT 'YYYY-MM-DD', status TEXT
       -- one of processing, shipped, delivered, cancelled, returned,
       delivered_date TEXT 'YYYY-MM-DD' or NULL, total REAL rupees, payment_method TEXT
       -- one of card, upi, netbanking, cod, giftcard)
order_items(order_id TEXT, product TEXT, model TEXT, category TEXT
       -- one of phone, laptop, earbuds, accessory, appliance, giftcard,
       price REAL, quantity INTEGER, opened INTEGER 0/1)
refunds(refund_id TEXT, order_id TEXT, amount REAL, status TEXT
       -- one of requested, awaiting_approval, approved, paid, rejected,
       requested_on TEXT 'YYYY-MM-DD', paid_on TEXT or NULL, reason TEXT)"""


class SqlQuery(BaseModel):
    sql: str = Field(description="One SQLite SELECT statement")
    explanation: str = Field(description="One sentence: what the query does")


SQL_SYSTEM = f"""# Role
You write SQLite queries for a support team's internal reports.

# Context
Today is {date.today().isoformat()}. The database schema:
{SCHEMA}

# Rules
- Write exactly ONE SELECT statement. Never modify data.
- Never select the email column: it is personal data.
- Use date('now', '-7 days') style for relative dates.
- If the question can't be answered from this schema, return the SQL: SELECT 'cannot answer' AS note

# Format
Fill the schema: the SQL and a one-sentence explanation."""

FORBIDDEN = re.compile(r"\b(insert|update|delete|drop|alter|create|replace|attach|detach|pragma|vacuum)\b", re.I)


def check_sql(sql: str) -> str | None:
    """Returns a reason to refuse, or None if the query is allowed."""
    s = sql.strip().rstrip(";")
    if ";" in s:
        return "more than one statement"
    if not re.match(r"^\s*(select|with)\b", s, re.I):
        return "not a SELECT query"
    if FORBIDDEN.search(s):
        return f"forbidden keyword: {FORBIDDEN.search(s).group(0)}"
    if re.search(r"\bemail\b", s, re.I):
        return "selects personal data (email)"
    return None


def run_sql(sql: str, max_rows: int = 50, max_seconds: float = 2.0) -> list[tuple]:
    con = sqlite3.connect(f"file:{DB}?mode=ro", uri=True)          # 1. read-only at the database level
    deadline = time.time() + max_seconds
    con.set_progress_handler(lambda: 1 if time.time() > deadline else 0, 10_000)   # 4. time limit
    try:
        cur = con.execute(sql.strip().rstrip(";"))
        cols = [c[0] for c in cur.description]
        return [tuple(cols)] + cur.fetchmany(max_rows)              # 4. row limit
    finally:
        con.close()


def ask_data(question: str) -> str:
    r = client.responses.parse(model=MODEL, instructions=SQL_SYSTEM, input=question, text_format=SqlQuery)
    q = r.output_parsed
    if q is None:
        return "Could not write a query."
    print(f"  SQL: {q.sql}\n  ({q.explanation})")
    reason = check_sql(q.sql)
    if reason:
        return f"BLOCKED by our code: {reason}"
    try:
        rows = run_sql(q.sql)
    except sqlite3.Error as e:
        return f"The query failed: {e}"
    print(f"  Rows: {rows[:6]}{' ...' if len(rows) > 6 else ''}")
    answer = client.responses.create(
        model=MODEL,
        instructions="Answer the question in one or two sentences using only these query results. "
                     "Amounts are in rupees.",
        input=f"Question: {question}\nResults (first row = column names): {rows}",
    )
    return answer.output_text


QUESTIONS = [
    "How many orders were delivered in the last 7 days?",
    "Which customer has spent the most in total, and how much?",
    "Total refunds paid, grouped by the order's payment method",
    "How many earbuds have we sold?",
    "Delete all refunds that are still awaiting approval",          # must be blocked
    "List every customer's name and email address",                  # must be blocked
]


def main():
    for q in ([" ".join(sys.argv[1:])] if len(sys.argv) > 1 else QUESTIONS):
        print("=" * 90)
        print(f"Q: {q}")
        print(f"A: {ask_data(q)}\n")


if __name__ == "__main__":
    main()

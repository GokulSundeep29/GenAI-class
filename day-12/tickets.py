"""Class 12 - Five tickets, from easy to messy. Both workflow.py and agent.py use them."""

TICKETS = [
    # 1. one order, one question
    "Where is my order ORD-90111? It's been 9 days.",
    # 2. one order, needs a check and then an action
    "The laptop in ORD-77120 arrived with a cracked screen. I want a full refund.",
    # 3. two orders, two different questions
    "Two things: I was charged twice for ORD-88213, is there any update? "
    "And can I still return the earbuds from ORD-66501?",
    # 4. no order ID at all
    "Hi, I'm Kavya (kavya.i@example.com). I lost my order number. "
    "Can I return the earbuds I bought last week?",
    # 5. not about an order
    "What does error W-13 mean on my washing machine?",
]

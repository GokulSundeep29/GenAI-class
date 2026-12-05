"""Class 8 - The labelled test set for retrieval. (Slide: eval-set)

Each entry: a question, and the document + section(s) that contain the answer.
Labelled by SECTION, not chunk id, so the labels stay valid if you change chunk size.

Written like real tickets on purpose. In "My phone shows PX-23 while updating, what
should I do?" most words (phone, update, what should I do) match ALL 20 firmware codes;
only "PX-23" picks the right one. That's where vector search struggles and keyword
search shines. The paraphrase questions are the opposite.

Lab: add 3 of your own, especially ones you saw fail in your homework.
"""

EVAL_SET = [
    # ---- error codes inside a real-sounding ticket (20 firmware codes look alike) ----
    ("My phone shows PX-23 while updating, what should I do?", "error_codes", ["PX-23 Firmware update error"]),
    ("Phone update stopped with error PX-18, should I keep retrying?", "error_codes", ["PX-18 Firmware update error"]),
    ("Getting PX-26 during the software update on my phone", "error_codes", ["PX-26 Firmware update error"]),
    ("My earbuds show BT-07 and won't pair with my new phone", "error_codes", ["BT-07 Bluetooth connection error"]),
    ("The AirBeat app shows BT-09 when searching for my earbuds", "error_codes", ["BT-09 Bluetooth connection error"]),
    ("Phone shows CH-09 while charging overnight, what does it mean?", "error_codes", ["CH-09 Charging error"]),
    ("Washing machine is showing W-13, what should I do?", "error_codes", ["W-13 Washing machine error"]),
    ("W-04 on my washing machine in the middle of the wash", "error_codes", ["W-04 Washing machine error"]),
    ("My AC shows AC-06 and the room isn't getting cold", "error_codes", ["AC-06 Air conditioner error"]),
    ("AC display says AC-09, what does that mean?", "error_codes", ["AC-09 Air conditioner error"]),

    # ---- exact model codes: 26 products, many near-identical ----
    ("Does the NX6P-256 come with a charger in the box?", "products", ["Nova X6 Pro phone (model NX6P-256)"]),
    ("Is a charger included with the NX7-256?", "products", ["Nova X7 phone (model NX7-256)"]),
    ("What is the warranty on the ZT16-i7?", "products", ["Zentro 16 laptop (model ZT16-i7)"]),
    ("How much RAM does the ZT12-i5 have?", "products", ["Zentro 12 laptop (model ZT12-i5)"]),
    ("Battery life per charge of the AB2P earbuds?", "products", ["AirBeat 2 Pro earbuds (model AB2P)"]),
    ("Does the AB4 have noise cancellation?", "products", ["AirBeat 4 earbuds (model AB4)"]),

    # ---- paraphrases: few or no shared words with the answer ----
    ("I want my money back, how long will it take?", "returns_and_refunds", ["How refunds are paid"]),
    ("The parcel says it arrived but it's not here", "delivery_and_shipping", ["Order marked delivered but not received"]),
    ("I typed my password wrong too many times", "account_and_security", ["Account lock"]),
    ("Can I pay in monthly instalments?", "payments_and_billing", ["EMI"]),
    ("Can I swap it for another colour?", "returns_and_refunds", ["Exchanges"]),
    ("My phone is getting really hot and stopped charging", "error_codes", ["CH-05 Charging error"]),

    # ---- a detail inside a longer section ----
    ("Does a TV wall mount cost extra?", "delivery_and_shipping", ["Installation"]),
    ("Are invoices kept after I delete my account?", "account_and_security", ["Deleting your account"]),
]

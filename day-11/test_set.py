"""Class 11 - The test set: 24 hand-labelled tickets, never used for training.

The first 12 are the Class 3-4 tickets. The last 12 are new, written differently from
the training data on purpose: a fine-tuned model must handle tickets it has never seen.
"""

# (ticket, category, priority)
TEST_SET = [
    ("I was charged twice for my subscription this month.", "billing", "high"),
    ("The app crashes every time I open the camera feature.", "technical", "medium"),
    ("How do I change the email address on my profile?", "account", "low"),
    ("Do you have any job openings for designers?", "other", "low"),
    ("My payment failed but the money was still deducted from my bank.", "billing", "high"),
    ("I can't log in. It says my password is wrong even after I reset it.", "account", "high"),
    ("Can I get a refund for the annual plan I bought yesterday?", "billing", "medium"),
    ("The website has been very slow since yesterday's update.", "technical", "medium"),
    ("Please delete my account and all my data.", "account", "high"),
    ("Your delivery person was rude to me at the door.", "other", "medium"),
    ("I upgraded to Pro but I still can't use the Pro features.", "billing", "high"),
    ("Great app, keep up the good work!", "other", "low"),
    # new, in different words
    ("bro the UPI went through, 2k gone from my account, order still says payment pending??", "billing", "high"),
    ("Someone ordered stuff from my account that I didn't buy. Please help urgently.", "account", "high"),
    ("Is there any way to get an invoice with my company's GST number on it?", "billing", "low"),
    ("The washing machine keeps showing W-14 and won't fill with water.", "technical", "medium"),
    ("Just wanted to say the installation guy was super helpful, thanks!", "other", "low"),
    ("I keep getting logged out of the app every few minutes.", "account", "medium"),
    ("Earbuds won't pair, shows BT-03 every time.", "technical", "medium"),
    ("You charged me for express delivery but it came in 9 days.", "billing", "medium"),
    ("How do I turn on two-step verification?", "account", "low"),
    ("Laptop screen went black after the update and it won't turn on at all.", "technical", "high"),
    ("Do you deliver to Port Blair?", "other", "low"),
    ("I want to cancel my Plus membership and get the rest of my money back.", "billing", "medium"),
]

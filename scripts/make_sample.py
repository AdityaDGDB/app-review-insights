"""Builds data/sample_reviews.csv: simulated app-store reviews for Ladle, a fictional food delivery app."""
import csv
import random
from datetime import date, timedelta
from pathlib import Path

random.seed(7)

TEMPLATES = {
    # theme: (rating range, review lines)
    "late": ((1, 3), [
        "Delivery was 40 minutes late and the food arrived cold.",
        "The ETA keeps jumping from 15 to 45 minutes, I never know when dinner will arrive.",
        "Order sat at the restaurant waiting for a rider for half an hour.",
        "Always late on Friday nights, the courier map just stops moving.",
    ]),
    "crash": ((1, 2), [
        "App crashes every time I open my past orders on Android.",
        "Checkout freezes after I enter my card, had to restart three times.",
        "Since the last update it crashes on launch.",
        "Tracking screen is stuck on 'preparing' even after the food arrived.",
    ]),
    "missing": ((1, 3), [
        "Half my order was missing and the drinks were wrong.",
        "They forgot the sides again, third time this month.",
        "Got someone else's order entirely, wrong address on the bag.",
        "Soup spilled all over the bag, packaging needs work.",
    ]),
    "refund": ((1, 3), [
        "Getting a refund for a missed delivery took a week of emails.",
        "Support chat is a bot that loops, I just want to talk to an agent.",
        "Refund came back as credit, not to my card.",
        "Asked for a refund and was told to wait 5 to 7 days for my money.",
    ]),
    "price": ((2, 4), [
        "Delivery fee plus service fee doubles the price of a sandwich.",
        "Surge pricing at dinner time is getting ridiculous.",
        "The membership is good value if you order twice a week.",
        "Promo codes never seem to apply at checkout.",
    ]),
    "ui": ((2, 4), [
        "The new home screen is cluttered, I can't find my favourite restaurants.",
        "Clean design, easy to use.",
        "Why is the dietary filter hidden three menus deep?",
        "Search shows restaurants that are closed, very confusing.",
    ]),
    "love": ((5, 5), [
        "Best food app I've used, so many local restaurants.",
        "Five stars, use it every week.",
        "Riders are friendly and the food always tastes great.",
        "Had a problem once and customer service sorted it in five minutes, impressed.",
    ]),
}
WEIGHTS = {"late": 22, "crash": 12, "missing": 15, "refund": 13, "price": 14, "ui": 14, "love": 10}

rows = []
start = date(2026, 9, 1)
themes = random.choices(list(WEIGHTS), weights=list(WEIGHTS.values()), k=150)
for i, theme in enumerate(themes, 1):
    (low, high), lines = TEMPLATES[theme]
    rows.append({
        "review_id": f"R{i:03d}",
        "date": (start + timedelta(days=random.randint(0, 100))).isoformat(),
        "platform": random.choice(["iOS", "Android", "Android"]),
        "rating": random.randint(low, high),
        "text": random.choice(lines),
    })
rows.sort(key=lambda r: r["date"])

out = Path(__file__).resolve().parents[1] / "data" / "sample_reviews.csv"
out.parent.mkdir(exist_ok=True)
with out.open("w", newline="", encoding="utf-8") as f:
    writer = csv.DictWriter(f, fieldnames=rows[0].keys())
    writer.writeheader()
    writer.writerows(rows)
print(f"wrote {len(rows)} reviews to {out}")

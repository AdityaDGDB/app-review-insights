"""Builds data/sample_reviews.csv: simulated app-store reviews for the Cadence music app."""
import csv
import random
from datetime import date, timedelta
from pathlib import Path

random.seed(7)

TEMPLATES = {
    # theme: (rating range, review lines)
    "ads": ((1, 3), [
        "Way too many ads on the free plan, one after every two songs.",
        "The ads are louder than the music. Please fix the volume.",
        "Same ad five times in an hour. I'm about to uninstall.",
        "Ads interrupt in the middle of a song now, that's new and annoying.",
    ]),
    "crash": ((1, 2), [
        "App crashes every time I open my library on Android.",
        "Keeps freezing when I switch to the car bluetooth.",
        "Since the last update it crashes on launch.",
        "Player stops after a few seconds and I have to restart the app.",
    ]),
    "recs": ((3, 5), [
        "Discover Weekly style recommendations are spot on, found so many new artists.",
        "The daily mix keeps playing the same ten songs, recommendations feel stale.",
        "Love the radio feature, it really gets my taste.",
        "Recommendations are great for pop but useless for classical.",
    ]),
    "offline": ((2, 4), [
        "Downloads disappear after a week offline, annoying on flights.",
        "Offline mode works great on my commute.",
        "Downloading a playlist takes forever and fails halfway.",
        "Please let me download to the SD card.",
    ]),
    "price": ((1, 3), [
        "Premium price went up again and I got nothing new.",
        "Student discount is hard to find, almost signed up for another app.",
        "Family plan is good value but the setup is confusing.",
        "Too expensive for my country compared with other apps.",
    ]),
    "ui": ((2, 4), [
        "The new home screen is cluttered, I can't find my playlists.",
        "Clean design, easy to use.",
        "Why is the lyrics button hidden three menus deep?",
        "Dark mode looks great but the font is too small.",
    ]),
    "love": ((5, 5), [
        "Best music app I've used, sound quality is excellent.",
        "Five stars, use it every day.",
        "Huge catalogue and the playlists are fun.",
    ]),
}
WEIGHTS = {"ads": 22, "crash": 14, "recs": 18, "offline": 12, "price": 13, "ui": 13, "love": 8}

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

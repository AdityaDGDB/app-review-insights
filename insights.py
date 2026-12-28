"""App Review Insights: app reviews in, themed and RICE-scored backlog out.

The model only groups reviews (by ID). Every count, rating and score is computed here,
so no number on screen is written by the model.
"""
import pandas as pd

# Offline theming: first keyword match wins.
KEYWORDS = {
    "Late deliveries": ["late", "cold", " eta ", "waiting for a rider", "courier map"],
    "Crashes & bugs": ["crash", "freez", "bug", "stuck", "restart"],
    "Missing or wrong items": ["missing", "wrong", "forgot", "spilled"],
    "Refunds & support": ["refund", "support"],
    "Fees & pricing": ["fee", "pricing", "price", "membership", "promo"],
    "Navigation & UI": ["home screen", "design", "filter", "menus", "search"],
}
OFFLINE_OPPORTUNITY = {
    "Late deliveries": "Add rider capacity at peak hours and show honest, stable ETAs",
    "Crashes & bugs": "Stability sprint: fix the top crash signatures from the last release",
    "Missing or wrong items": "Add a restaurant checklist and sealed bags before handover",
    "Refunds & support": "Offer one-tap refunds to the original card for missing items",
    "Fees & pricing": "Show the full price including fees before checkout",
    "Navigation & UI": "Simplify the home screen and pin favourite restaurants",
    "Other": "Positive feedback; no action required",
}

SYSTEM = """You are a product analyst. Group app reviews into 4-8 themes a product team can act on.
Return JSON: {"themes": [{"name": "short theme name", "opportunity": "one concrete product bet, imperative, <= 15 words",
"review_ids": ["R001", ...]}]}
Every review ID belongs to exactly one theme. Put pure praise with no ask into a theme called "Other"."""


def load(file) -> pd.DataFrame:
    df = pd.read_csv(file)
    df.columns = [c.strip().lower() for c in df.columns]
    if "text" not in df.columns:
        raise ValueError("The CSV needs a 'text' column (and ideally 'rating' and 'review_id').")
    if "review_id" not in df.columns:
        df["review_id"] = [f"R{i:03d}" for i in range(1, len(df) + 1)]
    if "rating" not in df.columns:
        df["rating"] = pd.NA
    df["review_id"] = df["review_id"].astype(str)
    return df.dropna(subset=["text"]).reset_index(drop=True)


def offline_themes(df: pd.DataFrame) -> tuple[pd.Series, dict[str, str]]:
    def tag(text: str) -> str:
        text = f" {text.lower()} "
        return next((theme for theme, words in KEYWORDS.items() if any(w in text for w in words)), "Other")

    return df["text"].map(tag), OFFLINE_OPPORTUNITY


def ai_themes(df: pd.DataFrame, key: str, limit: int = 400) -> tuple[pd.Series, dict[str, str]]:
    from llm import ask_json

    sample = df.head(limit)
    lines = "\n".join(f"{r.review_id} | {r.rating} stars | {r.text}" for r in sample.itertuples())
    result = ask_json(SYSTEM, f"Reviews:\n{lines}", key, temperature=0.2)
    by_id, opportunity = {}, {}
    for theme in result["themes"]:
        opportunity[theme["name"]] = theme.get("opportunity", "")
        for rid in theme.get("review_ids", []):
            by_id.setdefault(str(rid), theme["name"])  # ignore IDs the model repeats or invents
    opportunity.setdefault("Other", OFFLINE_OPPORTUNITY["Other"])
    return df["review_id"].map(by_id).fillna("Other"), opportunity


def summarize(df: pd.DataFrame, themes: pd.Series) -> pd.DataFrame:
    d = df.assign(theme=themes.values, rating=pd.to_numeric(df["rating"], errors="coerce"))
    rows = []
    for theme, g in d.groupby("theme"):
        worst = g.sort_values("rating").iloc[0]
        rows.append({
            "theme": theme,
            "reviews": len(g),
            "share": len(g) / len(d),
            "avg_rating": g["rating"].mean(),
            "negative": (g["rating"] <= 2).mean(),
            "example": worst["text"],
        })
    return pd.DataFrame(rows).sort_values("reviews", ascending=False).reset_index(drop=True)


def impact(avg_rating: float) -> float:
    """Lower ratings mean more pain, so more impact if fixed (RICE scale 0.25-3)."""
    if pd.isna(avg_rating):
        return 1.0
    return 3.0 if avg_rating <= 2 else 2.0 if avg_rating <= 3 else 1.0 if avg_rating <= 4 else 0.25


def confidence(reviews: int) -> float:
    return 1.0 if reviews >= 20 else 0.8 if reviews >= 10 else 0.5


def backlog(summary: pd.DataFrame, opportunity: dict[str, str], monthly_users: int, effort: dict[str, float] | None = None) -> pd.DataFrame:
    """RICE = Reach x Impact x Confidence / Effort. Reach assumes review share mirrors the user base."""
    effort = effort or {}
    b = summary.loc[summary["theme"] != "Other", ["theme", "reviews", "share", "avg_rating"]].copy()
    b["opportunity"] = b["theme"].map(opportunity).fillna("")
    b["reach"] = (b["share"] * monthly_users).round()
    b["impact"] = b["avg_rating"].map(impact)
    b["confidence"] = b["reviews"].map(confidence)
    b["effort"] = b["theme"].map(effort).fillna(2.0)
    return rank(b)


def rank(b: pd.DataFrame) -> pd.DataFrame:
    """(Re)compute RICE, e.g. after a PM edits effort, and sort best first."""
    b = b.assign(rice=(b["reach"] * b["impact"] * b["confidence"] / b["effort"].clip(lower=0.25)).round())
    return b.sort_values("rice", ascending=False).reset_index(drop=True)

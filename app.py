"""App Review Insights: Streamlit UI."""
from pathlib import Path

import altair as alt
import streamlit as st

import ui
from llm import MODEL, find_key
from insights import ai_themes, backlog, load, offline_themes, rank, summarize

ui.setup("App Review Insights", ":material/insights:", accent="orange")
SAMPLE = Path(__file__).parent / "data" / "sample_reviews.csv"
key = find_key()

with st.sidebar:
    ui.brand("App Review Insights", "Customer feedback to a prioritised backlog", icon="insights")
    ui.label("Status")
    ui.ai_status(bool(key), MODEL, "Themes come from keyword rules, no API key configured.")
    ui.label("How the numbers work")
    st.html("<div class='ui-muted'>The model only assigns reviews to themes. Counts, ratings, reach and RICE "
            "scores are calculated in code from those assignments, so every figure is traceable to source reviews.</div>")

ui.header("Product toolkit", "App Review Insights",
          "Group app-store reviews into actionable themes, quantify each one, and rank the resulting opportunities "
          "with RICE. Effort estimates stay with the product team.",
          icon="insights", tags=[("Theme detection", "accent"), ("RICE ranking", "accent"), ("CSV export", "accent")])

ui.step(1, "Choose the reviews", "The sample loads automatically; upload a CSV to use your own")
with st.container(border=True):
    up_col, users_col = st.columns([3, 2], gap="medium")
    upload = up_col.file_uploader("Reviews CSV", type="csv", help="Columns: text (required), rating, review_id, date")
    monthly_users = users_col.number_input("Monthly active users", 1_000, 100_000_000, 500_000, step=50_000,
                                           help="Used for RICE reach: a theme's share of reviews multiplied by this number.")

df = load(upload or SAMPLE)
st.caption(f"Source: {upload.name if upload else 'sample dataset, 150 simulated reviews of a music streaming app'}")

source = (upload.name if upload else "sample", bool(key))
if st.session_state.get("source") != source:
    try:
        with st.spinner("Classifying reviews..."):
            st.session_state.themes, st.session_state.opportunity = ai_themes(df, key) if key else offline_themes(df)
    except Exception as exc:
        st.warning(f"The model request failed ({type(exc).__name__}). Using keyword rules instead.")
        st.session_state.themes, st.session_state.opportunity = offline_themes(df)
    st.session_state.source = source

summary = summarize(df, st.session_state.themes)
top_theme = summary.iloc[0]

ui.step(2, "Review the themes")
avg = summary["avg_rating"].mul(summary["reviews"]).sum() / summary["reviews"].sum()
ui.metrics([
    ("Reviews analysed", f"{len(df):,}", "Sample dataset" if not upload else upload.name, "reviews"),
    ("Themes", str(len(summary)), "Assigned by " + ("Gemini" if key else "keyword rules"), "category"),
    ("Average rating", f"{avg:.1f} / 5", f"{summary['negative'].mul(summary['reviews']).sum() / summary['reviews'].sum():.0%} of reviews are 1-2 stars", "star"),
    ("Largest theme", str(top_theme["theme"]), f"{top_theme['share']:.0%} of reviews", "trending_up"),
])

ui.section("Themes", "Red bars: average rating below 2.5", icon="bar_chart")
chart = alt.Chart(summary).mark_bar(cornerRadiusEnd=3, height=18).encode(
    x=alt.X("reviews:Q", title="Reviews", axis=alt.Axis(grid=True, gridColor="#F4F4F5", tickMinStep=5)),
    y=alt.Y("theme:N", sort="-x", title=None, axis=alt.Axis(labelLimit=200)),
    color=alt.condition("datum.avg_rating < 2.5", alt.value(ui.RED), alt.value(ui.PALETTES["indigo"][2])),
    tooltip=["theme", "reviews", alt.Tooltip("avg_rating:Q", format=".1f"), alt.Tooltip("negative:Q", format=".0%", title="1-2 star share")],
).properties(height=40 * len(summary)).configure_view(stroke=None).configure_axis(labelFont="Geist", titleFont="Geist", labelColor="#52525B", titleColor="#71717A", domainColor=ui.BORDER, tickColor=ui.BORDER)
with st.container(border=True):
    st.altair_chart(chart, width="stretch")

st.dataframe(
    summary, hide_index=True, width="stretch",
    column_config={
        "theme": st.column_config.TextColumn("Theme"),
        "reviews": st.column_config.NumberColumn("Reviews"),
        "share": st.column_config.ProgressColumn("Share", format="percent", min_value=0, max_value=1),
        "avg_rating": st.column_config.NumberColumn("Avg rating", format="%.1f"),
        "negative": st.column_config.NumberColumn("1-2 star share", format="percent"),
        "example": st.column_config.TextColumn("Representative quote (lowest rating)", width="large"),
    },
)

ui.step(3, "Prioritise the backlog", "Enter effort in person-months; the ranking updates")
st.caption("Reach, impact and confidence are derived from the reviews.")
plan = backlog(summary, st.session_state.opportunity, monthly_users)
with st.container():
    edited = st.data_editor(
        plan[["theme", "reach", "impact", "confidence", "effort"]],
        hide_index=True, width="stretch",
        disabled=["theme", "reach", "impact", "confidence"],
        column_config={
            "theme": st.column_config.TextColumn("Theme"),
            "reach": st.column_config.NumberColumn("Reach (users / month)", format="localized"),
            "impact": st.column_config.NumberColumn("Impact"),
            "confidence": st.column_config.NumberColumn("Confidence", format="percent"),
            "effort": st.column_config.NumberColumn("Effort", min_value=0.25, step=0.25, help="Person-months"),
        },
    )
plan = rank(plan.assign(effort=edited["effort"].values))
st.markdown("**Ranked opportunities**")
with st.container():
    st.dataframe(
        plan[["theme", "opportunity", "rice"]], hide_index=True, width="stretch",
        column_config={
            "theme": st.column_config.TextColumn("Theme"),
            "opportunity": st.column_config.TextColumn("Opportunity", width="large"),
            "rice": st.column_config.ProgressColumn("RICE score", format="localized", min_value=0, max_value=float(plan["rice"].max() or 1)),
        },
    )

top = plan.iloc[0]
ui.alert(f"Recommendation: prioritise {top['theme']}",
         f"{top['opportunity'].rstrip('.')}. Estimated reach of {int(top['reach']):,} users per month · "
         f"average rating {top['avg_rating']:.1f} / 5 · RICE {int(top['rice']):,}.", key="recommendation")
st.download_button("Export backlog (CSV)", plan.to_csv(index=False), "backlog.csv", icon=":material/download:")

with st.expander("All reviews with assigned theme"):
    st.dataframe(df.assign(theme=st.session_state.themes.values), hide_index=True, width="stretch")

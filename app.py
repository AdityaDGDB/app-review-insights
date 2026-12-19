"""App Review Insights: Streamlit UI."""
from pathlib import Path

import altair as alt
import streamlit as st

import ui
from llm import MODEL, find_key
from insights import ai_themes, backlog, load, offline_themes, rank, summarize

ui.setup("App Review Insights", ":material/insights:")
SAMPLE = Path(__file__).parent / "data" / "sample_reviews.csv"

with st.sidebar:
    ui.brand("App Review Insights", "Customer feedback to a prioritised backlog.")
    st.write("")
    key = st.text_input("Gemini API key", type="password", help="Optional. Without a key, themes come from keyword rules.") or find_key()
    st.markdown(ui.tag(f"Gemini · {MODEL}") if key else ui.tag("Offline keyword rules", "neutral"), unsafe_allow_html=True)
    st.write("")
    upload = st.file_uploader("Reviews CSV", type="csv", help="Columns: text (required), rating, review_id, date")
    monthly_users = st.number_input("Monthly active users", 1_000, 100_000_000, 500_000, step=50_000,
                                    help="Used for RICE reach: a theme's share of reviews multiplied by this number.")
    ui.section("Methodology")
    st.markdown("<span class='ui-muted'>The model only assigns reviews to themes. Counts, ratings, reach and RICE "
                "scores are calculated in code from those assignments, so every figure is traceable to source reviews.</span>",
                unsafe_allow_html=True)

ui.header("Product toolkit", "App Review Insights",
          "Group app-store reviews into actionable themes, quantify each one, and rank the resulting opportunities "
          "with RICE. Effort estimates stay with the product team.")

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

a, b, c, d = st.columns(4)
for col, label, value in [
    (a, "Reviews analysed", f"{len(df):,}"),
    (b, "Themes", len(summary)),
    (c, "Average rating", f"{summary['avg_rating'].mul(summary['reviews']).sum() / summary['reviews'].sum():.1f} / 5"),
    (d, "Largest theme", f"{top_theme['theme']} ({top_theme['share']:.0%})"),
]:
    with col, st.container(border=True):
        st.metric(label, value)

ui.section("Themes")
chart = alt.Chart(summary).mark_bar(cornerRadiusEnd=3, height=18).encode(
    x=alt.X("reviews:Q", title="Reviews", axis=alt.Axis(grid=True, gridColor="#EEF2F6", tickMinStep=5)),
    y=alt.Y("theme:N", sort="-x", title=None, axis=alt.Axis(labelLimit=200)),
    color=alt.condition("datum.avg_rating < 2.5", alt.value("#B4232C"), alt.value("#2F54EB")),
    tooltip=["theme", "reviews", alt.Tooltip("avg_rating:Q", format=".1f"), alt.Tooltip("negative:Q", format=".0%", title="1-2 star share")],
).properties(height=40 * len(summary)).configure_view(stroke=None).configure_axis(labelFont="Inter", titleFont="Inter", labelColor="#475569")
st.altair_chart(chart, width="stretch")
st.caption("Red bars: themes with an average rating below 2.5.")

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

ui.section("Prioritised backlog")
st.caption("Reach, impact and confidence are derived from the reviews. Enter effort in person-months; the ranking updates.")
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
with st.container(border=True):
    st.markdown(f"**Recommendation:** prioritise **{top['theme']}**. {top['opportunity'].rstrip('.')}.")
    st.markdown(f"<span class='ui-muted'>Estimated reach of {int(top['reach']):,} users per month · average rating "
                f"{top['avg_rating']:.1f} / 5 · RICE {int(top['rice']):,}</span>", unsafe_allow_html=True)
st.download_button("Export backlog (CSV)", plan.to_csv(index=False), "backlog.csv", icon=":material/download:")

with st.expander("All reviews with assigned theme"):
    st.dataframe(df.assign(theme=st.session_state.themes.values), hide_index=True, width="stretch")

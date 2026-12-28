# App Review Insights

Turn app-store reviews into quantified themes and a RICE-prioritised backlog.

[![Open the live app](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://adityadgdb-review-insights.streamlit.app)

**Live demo:** [adityadgdb-review-insights.streamlit.app](https://adityadgdb-review-insights.streamlit.app). No sign-in or API key needed.

![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?style=flat-square&logo=python&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-app-FF4B4B?style=flat-square&logo=streamlit&logoColor=white)
![shadcn/ui](https://img.shields.io/badge/shadcn%2Fui-components-18181B?style=flat-square&logo=shadcnui&logoColor=white)
![Gemini](https://img.shields.io/badge/Gemini-API-8E75B2?style=flat-square&logo=googlegemini&logoColor=white)
![pandas](https://img.shields.io/badge/pandas-150458?style=flat-square&logo=pandas&logoColor=white)
![Tests](https://img.shields.io/badge/tests-6%20passing-2EA44F?style=flat-square)

![App Review Insights](docs/screenshot.png)

## Overview

Upload a CSV of app reviews. A language model groups them into themes a product team can act on and
proposes one opportunity per theme. The application then measures each theme (volume, share, average
rating, share of 1-2 star reviews, a representative quote) and ranks the opportunities with RICE.
Effort is entered by the product team and the ranking updates immediately.

## Methodology

**The model classifies; the code calculates.** The model returns only which review IDs belong to
which theme. Every figure shown is computed with pandas from those assignments, and IDs not present
in the source data are discarded. Each number can therefore be traced back to individual reviews.

| RICE factor | Source |
|---|---|
| Reach | Theme's share of reviews × monthly active users (user input) |
| Impact | Average rating: ≤ 2.0 → 3, ≤ 3.0 → 2, ≤ 4.0 → 1, otherwise 0.25 |
| Confidence | Sample size: ≥ 20 reviews → 100%, ≥ 10 → 80%, otherwise 50% |
| Effort | Entered by the product team, in person-months |

Effort cannot be inferred from customer feedback, so the tool does not estimate it.

## How it works

```mermaid
flowchart LR
    CSV[Reviews CSV] --> K{API key}
    K -->|available| G[Gemini<br/>themes, review IDs,<br/>one opportunity per theme]
    K -->|not available| R[Keyword rules]
    G --> S[pandas<br/>volume, rating,<br/>representative quote]
    R --> S
    S --> P[RICE scoring]
    E[Effort estimates] --> P
    P --> B[Ranked backlog<br/>CSV export]
```

## Design decisions

| Decision | Rationale |
|---|---|
| Classification by the model, measurement in code | Figures that can be defended in planning, and lower cost because the model returns IDs rather than prose. |
| Representative quote from the lowest-rated review | Concrete customer language is more persuasive than an aggregate. |
| Positive feedback grouped separately and excluded from the backlog | It is useful context but not work to schedule. |
| Keyword-rule fallback | Works without an API key and provides a baseline to compare model output against. |

## Data

`data/sample_reviews.csv` contains 150 simulated reviews for *Ladle*, a fictional food delivery
app. Regenerate it with `python scripts/make_sample.py`.

Any CSV with a `text` column can be used; `rating` and `review_id` are optional.

## Getting started

```bash
pip install -r requirements.txt
streamlit run app.py
```

Without a key, themes come from keyword rules. To enable model-based theming, set
`GEMINI_API_KEY` (see below).

```bash
python -m unittest discover tests
```

## Deploy on Streamlit Community Cloud

1. Sign in at [share.streamlit.io](https://share.streamlit.io) with GitHub and choose **Create app**.
2. Pick this repository, branch `main` and main file `app.py`.
3. Open **Advanced settings > Secrets** and paste your key (the format is in
   `.streamlit/secrets.toml.example`):

   ```toml
   GEMINI_API_KEY = "your-key"
   ```

4. Deploy. Visitors never see or enter the key; the sidebar shows **AI mode** when it is set
   and **Demo mode** when it is not. To change the key later, edit it under the app's
   **Settings > Secrets**.

Locally, put the same line in `.streamlit/secrets.toml` or a `.env` file; both are excluded from Git.

## Roadmap

- Trend view: theme volume by release
- Direct import from Google Play and the App Store
- Export of top opportunities to Jira

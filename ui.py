"""Shared design system for the portfolio apps.

Built on shadcn/ui: the components come from streamlit-shadcn-ui (metric cards, badges,
alerts) and the native Streamlit widgets are styled with the same shadcn "zinc" tokens
(Geist type, 1px zinc borders, 10px radius, soft shadows), so both look like one product.
"""
import html

import streamlit as st
import streamlit_shadcn_ui as sui

ACCENT = "#4F46E5"      # indigo-600: charts, links, focus
INK = "#09090B"         # zinc-950: text and primary buttons
MUTED = "#71717A"       # zinc-500
BORDER = "#E4E4E7"      # zinc-200
RED = "#DC2626"
GREEN = "#16A34A"

_CSS = """
<style>
.block-container { padding-top: 2rem; padding-bottom: 4rem; max-width: 1160px; }
h1, h2, h3, h4 { letter-spacing: -0.02em; }

/* Cards: st.container(border=True) gets the shadcn Card look. */
div[data-testid="stVerticalBlockBorderWrapper"][data-test-border="true"],
div[data-testid="stVerticalBlock"][data-test-border="true"] {
  background: #FFFFFF; border-color: #E4E4E7 !important; border-radius: 12px;
  box-shadow: 0 1px 2px 0 rgba(0,0,0,.05);
}
div[data-testid="stExpander"] details {
  background: #FFFFFF; border: 1px solid #E4E4E7; border-radius: 12px;
  box-shadow: 0 1px 2px 0 rgba(0,0,0,.05);
}
div[data-testid="stExpander"] summary p { font-weight: 500; }

/* Inputs are white with a zinc border, as in shadcn's Input and Textarea. */
[data-testid="stTextAreaRootElement"], [data-testid="stTextInputRootElement"],
[data-testid="stNumberInputContainer"], [data-testid="stSelectbox"] div:has(input),
[data-testid="stChatInput"] > div { background: #FFFFFF !important; }
section[data-testid="stFileUploaderDropzone"], div[data-testid="stFileUploaderDropzone"] {
  background: #FFFFFF !important; border: 1px dashed #D4D4D8 !important;
}

/* Header */
.ui-eyebrow {
  display: inline-flex; align-items: center; gap: 6px; font-size: .75rem; font-weight: 500;
  color: #3F3F46; background: #F4F4F5; border: 1px solid #E4E4E7; border-radius: 999px;
  padding: 2px 10px; margin-bottom: .9rem;
}
.ui-eyebrow::before { content: ""; width: 6px; height: 6px; border-radius: 50%; background: #4F46E5; }
.ui-title { font-size: 2.1rem; font-weight: 700; color: #09090B; line-height: 1.15; letter-spacing: -0.03em; margin: 0; }
.ui-sub { color: #71717A; font-size: 1rem; line-height: 1.6; margin: .6rem 0 1.6rem; max-width: 760px; }

/* Section heading with an optional note on the right */
.ui-section {
  display: flex; justify-content: space-between; align-items: baseline; gap: 12px;
  border-bottom: 1px solid #E4E4E7; padding-bottom: .55rem; margin: 2.2rem 0 1rem;
}
.ui-section-title { font-size: 1.05rem; font-weight: 600; color: #09090B; letter-spacing: -0.01em; }
.ui-section-note { font-size: .8rem; color: #71717A; }

/* Sidebar */
section[data-testid="stSidebar"] { border-right: 1px solid #E4E4E7; }
.ui-brand { display: flex; align-items: center; gap: 10px; }
.ui-logo {
  width: 32px; height: 32px; border-radius: 8px; background: #09090B; color: #FFF;
  display: flex; align-items: center; justify-content: center; font-weight: 700; font-size: .85rem;
}
.ui-brand-name { font-weight: 600; font-size: .98rem; color: #09090B; line-height: 1.2; }
.ui-brand-tag { color: #71717A; font-size: .8rem; line-height: 1.4; }
.ui-label { font-size: .75rem; font-weight: 500; color: #71717A; margin: 1.2rem 0 .4rem; }
.ui-muted { color: #71717A; font-size: .875rem; line-height: 1.55; }
.ui-steps { margin: 0; padding-left: 1.1rem; color: #52525B; font-size: .85rem; line-height: 1.6; }

/* Badges, same variants as shadcn's Badge */
.ui-tag {
  display: inline-flex; align-items: center; padding: 2px 10px; border-radius: 999px;
  font-size: .75rem; font-weight: 500; border: 1px solid transparent; margin: 0 6px 6px 0;
  background: #09090B; color: #FAFAFA;
}
.ui-tag.secondary { background: #F4F4F5; color: #18181B; }
.ui-tag.outline { background: #FFF; color: #18181B; border-color: #E4E4E7; }
.ui-tag.ok { background: #F0FDF4; color: #15803D; border-color: #BBF7D0; }
.ui-tag.bad { background: #FEF2F2; color: #B91C1C; border-color: #FECACA; }
.ui-tag.accent { background: #EEF2FF; color: #4338CA; border-color: #C7D2FE; }
</style>
"""


def setup(title: str, icon: str, layout: str = "wide") -> None:
    st.set_page_config(page_title=title, page_icon=icon, layout=layout)
    st.html(_CSS)


def header(eyebrow: str, title: str, subtitle: str) -> None:
    st.html(f'<div class="ui-eyebrow">{html.escape(eyebrow)}</div>'
            f'<div class="ui-title">{html.escape(title)}</div>'
            f'<div class="ui-sub">{html.escape(subtitle)}</div>')


def section(label: str, note: str = "") -> None:
    st.html(f'<div class="ui-section"><span class="ui-section-title">{html.escape(label)}</span>'
            f'<span class="ui-section-note">{html.escape(note)}</span></div>')


def brand(name: str, tagline: str) -> None:
    initials = "".join(w[0] for w in name.split()[:2]).upper()
    st.html(f'<div class="ui-brand"><div class="ui-logo">{initials}</div><div>'
            f'<div class="ui-brand-name">{html.escape(name)}</div>'
            f'<div class="ui-brand-tag">{html.escape(tagline)}</div></div></div>')


def label(text: str) -> None:
    st.html(f'<div class="ui-label">{html.escape(text)}</div>')


def tag(text: str, kind: str = "") -> str:
    """HTML for one badge. kind: "" (default), secondary, outline, ok, bad, accent."""
    return f'<span class="ui-tag {kind}">{html.escape(text)}</span>'


def tags(items: list[tuple[str, str]]) -> None:
    st.html("".join(tag(text, kind) for text, kind in items))


def metrics(items: list[tuple[str, str, str]], key: str) -> None:
    """A row of shadcn metric cards: (label, value, description)."""
    for i, (col, (name, value, note)) in enumerate(zip(st.columns(len(items)), items)):
        with col:
            sui.metric_card(name, value, description=note or None, key=f"{key}-{i}")


def badges(items: list[tuple[str, str]], key: str) -> None:
    """A group of shadcn badges: (text, variant), variant in default/secondary/outline/destructive."""
    sui.badges(items, key=key)


def alert(title: str, description: str, key: str) -> None:
    sui.alert(title, description, key=key)

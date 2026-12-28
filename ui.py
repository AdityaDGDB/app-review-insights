"""Shared design system for the portfolio apps.

Built on shadcn/ui: components come from streamlit-shadcn-ui (alerts, badges) and the
native Streamlit widgets are styled with shadcn tokens (Geist type, zinc neutrals, 12px
cards). Each app picks one accent colour; stat cards cycle through a wider palette so
dashboards stay colourful without looking noisy.
"""
import html

import streamlit as st
import streamlit_shadcn_ui as sui

# Tailwind shades: 50 (tint), 100 (soft), 600 (main), 700 (text on tint)
PALETTES = {
    "indigo": ("#EEF2FF", "#E0E7FF", "#4F46E5", "#4338CA"),
    "teal": ("#F0FDFA", "#CCFBF1", "#0D9488", "#0F766E"),
    "orange": ("#FFF7ED", "#FFEDD5", "#EA580C", "#C2410C"),
    "violet": ("#F5F3FF", "#EDE9FE", "#7C3AED", "#6D28D9"),
    "sky": ("#F0F9FF", "#E0F2FE", "#0284C7", "#0369A1"),
    "rose": ("#FFF1F2", "#FFE4E6", "#E11D48", "#BE123C"),
    "amber": ("#FFFBEB", "#FEF3C7", "#D97706", "#B45309"),
    "emerald": ("#ECFDF5", "#D1FAE5", "#059669", "#047857"),
}
CARD_COLORS = ["indigo", "teal", "amber", "rose", "sky", "violet"]

ACCENT = PALETTES["indigo"][2]   # replaced by setup()
INK = "#09090B"
MUTED = "#71717A"
BORDER = "#E4E4E7"
RED = "#E11D48"
GREEN = "#059669"

_CSS = """
<style>
:root { --a50: A50; --a100: A100; --a600: A600; --a700: A700; }
.block-container { padding-top: 1.6rem; padding-bottom: 4rem; max-width: 1160px; }
h1, h2, h3, h4 { letter-spacing: -0.02em; }
.ms { font-family: 'Material Symbols Rounded'; font-weight: normal; font-style: normal; line-height: 1;
      letter-spacing: normal; text-transform: none; white-space: nowrap; direction: ltr;
      -webkit-font-feature-settings: 'liga'; font-feature-settings: 'liga'; -webkit-font-smoothing: antialiased; }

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

/* Primary buttons use the app accent. */
button[kind="primary"], button[data-testid="stBaseButton-primary"] {
  background: var(--a600) !important; border-color: var(--a600) !important; color: #FFF !important;
  box-shadow: 0 1px 2px rgba(0,0,0,.08), 0 4px 12px -4px var(--a600);
}
button[kind="primary"]:hover, button[data-testid="stBaseButton-primary"]:hover {
  background: var(--a700) !important; border-color: var(--a700) !important;
}
button[kind="primary"]:disabled, button[data-testid="stBaseButton-primary"]:disabled {
  background: #E4E4E7 !important; border-color: #E4E4E7 !important; color: #A1A1AA !important;
  box-shadow: none; cursor: not-allowed;
}
div[data-testid="stProgress"] div[role="progressbar"] > div > div { background: var(--a600) !important; }

/* Header band */
.ui-hero {
  position: relative; overflow: hidden; border: 1px solid var(--a100); border-radius: 16px;
  padding: 26px 28px 24px; margin-bottom: 1.4rem;
  background: radial-gradient(120% 140% at 100% 0%, var(--a100) 0%, rgba(255,255,255,0) 55%),
              linear-gradient(180deg, var(--a50) 0%, #FFFFFF 100%);
}
.ui-hero-top { display: flex; align-items: center; gap: 14px; }
.ui-hero-icon {
  width: 44px; height: 44px; border-radius: 12px; background: var(--a600); color: #FFF;
  display: flex; align-items: center; justify-content: center; font-size: 24px;
  box-shadow: 0 6px 16px -6px var(--a600);
}
.ui-eyebrow { font-size: .75rem; font-weight: 600; color: var(--a700); letter-spacing: .02em; }
.ui-title { font-size: 2rem; font-weight: 700; color: #09090B; line-height: 1.15; letter-spacing: -0.03em; margin: 0; }
.ui-sub { color: #52525B; font-size: .98rem; line-height: 1.6; margin: .9rem 0 0; max-width: 780px; }
.ui-hero-tags { margin-top: 14px; }

/* Numbered step heading */
.ui-step { display: flex; align-items: center; gap: 10px; margin: 1.6rem 0 .7rem; }
.ui-step-n {
  width: 26px; height: 26px; border-radius: 50%; background: var(--a600); color: #FFF;
  font-size: .8rem; font-weight: 700; display: flex; align-items: center; justify-content: center;
}
.ui-step-title { font-size: 1.02rem; font-weight: 600; color: #09090B; }
.ui-step-note { font-size: .82rem; color: #71717A; margin-left: auto; }

/* Section heading with an icon and an optional note on the right */
.ui-section {
  display: flex; align-items: center; gap: 10px; border-bottom: 1px solid #E4E4E7;
  padding-bottom: .6rem; margin: 2.2rem 0 1rem;
}
.ui-section-icon {
  width: 28px; height: 28px; border-radius: 8px; background: var(--a50); color: var(--a600);
  display: flex; align-items: center; justify-content: center; font-size: 18px;
}
.ui-section-title { font-size: 1.05rem; font-weight: 600; color: #09090B; letter-spacing: -0.01em; }
.ui-section-note { font-size: .8rem; color: #71717A; margin-left: auto; }

/* Stat cards */
.ui-stat {
  background: #FFF; border: 1px solid #E4E4E7; border-radius: 12px; padding: 16px 16px 14px;
  box-shadow: 0 1px 2px rgba(0,0,0,.05); height: 100%; position: relative; overflow: hidden;
}
.ui-stat::before { content: ""; position: absolute; inset: 0 0 auto 0; height: 3px; background: var(--c600); }
.ui-stat-head { display: flex; align-items: center; justify-content: space-between; gap: 8px; }
.ui-stat-label { font-size: .82rem; font-weight: 500; color: #52525B; }
.ui-stat-icon {
  width: 30px; height: 30px; border-radius: 8px; background: var(--c50); color: var(--c600);
  display: flex; align-items: center; justify-content: center; font-size: 18px;
}
.ui-stat-value { font-size: 1.6rem; font-weight: 700; color: #09090B; letter-spacing: -0.02em; margin-top: 6px;
                 white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.ui-stat-note { font-size: .78rem; color: #71717A; margin-top: 2px; }

/* Sidebar */
section[data-testid="stSidebar"] { border-right: 1px solid #E4E4E7; }
.ui-brand { display: flex; align-items: center; gap: 10px; }
.ui-logo {
  width: 34px; height: 34px; border-radius: 9px; background: var(--a600); color: #FFF;
  display: flex; align-items: center; justify-content: center; font-size: 20px;
}
.ui-brand-name { font-weight: 600; font-size: .98rem; color: #09090B; line-height: 1.2; }
.ui-brand-tag { color: #71717A; font-size: .8rem; line-height: 1.4; }
.ui-label { font-size: .72rem; font-weight: 600; color: #71717A; text-transform: uppercase;
            letter-spacing: .06em; margin: 1.3rem 0 .45rem; }
.ui-muted { color: #71717A; font-size: .875rem; line-height: 1.55; }
.ui-steps { margin: 0; padding-left: 1.1rem; color: #52525B; font-size: .85rem; line-height: 1.6; }
.ui-status { display: flex; gap: 10px; align-items: flex-start; padding: 10px 12px; border-radius: 10px;
             border: 1px solid; font-size: .82rem; line-height: 1.45; }
.ui-status .ms { font-size: 18px; }
.ui-status.on { background: #ECFDF5; border-color: #A7F3D0; color: #065F46; }
.ui-status.off { background: #FFFBEB; border-color: #FDE68A; color: #92400E; }

/* Badges, same variants as shadcn's Badge */
.ui-tag {
  display: inline-flex; align-items: center; padding: 2px 10px; border-radius: 999px;
  font-size: .75rem; font-weight: 500; border: 1px solid transparent; margin: 0 6px 6px 0;
  background: #09090B; color: #FAFAFA;
}
.ui-tag.secondary { background: #F4F4F5; color: #18181B; }
.ui-tag.outline { background: #FFF; color: #18181B; border-color: #E4E4E7; }
.ui-tag.ok { background: #ECFDF5; color: #047857; border-color: #A7F3D0; }
.ui-tag.bad { background: #FFF1F2; color: #BE123C; border-color: #FECDD3; }
.ui-tag.warn { background: #FFFBEB; color: #B45309; border-color: #FDE68A; }
.ui-tag.accent { background: var(--a50); color: var(--a700); border-color: var(--a100); }
</style>
"""


def _icon(name: str) -> str:
    return f'<span class="ms">{html.escape(name)}</span>'


def setup(title: str, icon: str, accent: str = "indigo", layout: str = "wide") -> None:
    """Page config plus the design system in the given accent colour."""
    global ACCENT
    a50, a100, a600, a700 = PALETTES[accent]
    ACCENT = a600
    st.set_page_config(page_title=title, page_icon=icon, layout=layout)
    css = _CSS.replace("A50;", a50 + ";").replace("A100;", a100 + ";").replace("A600;", a600 + ";").replace("A700;", a700 + ";")
    st.html(css)


def header(eyebrow: str, title: str, subtitle: str, icon: str = "auto_awesome",
           tags: list[tuple[str, str]] | None = None) -> None:
    chips = "".join(tag(t, k) for t, k in tags or [])
    st.html(f'<div class="ui-hero"><div class="ui-hero-top"><div class="ui-hero-icon">{_icon(icon)}</div>'
            f'<div><div class="ui-eyebrow">{html.escape(eyebrow)}</div>'
            f'<div class="ui-title">{html.escape(title)}</div></div></div>'
            f'<div class="ui-sub">{html.escape(subtitle)}</div>'
            + (f'<div class="ui-hero-tags">{chips}</div>' if chips else "") + "</div>")


def step(n: int, title: str, note: str = "") -> None:
    st.html(f'<div class="ui-step"><div class="ui-step-n">{n}</div>'
            f'<div class="ui-step-title">{html.escape(title)}</div>'
            f'<div class="ui-step-note">{html.escape(note)}</div></div>')


def section(label: str, note: str = "", icon: str = "") -> None:
    badge = f'<div class="ui-section-icon">{_icon(icon)}</div>' if icon else ""
    st.html(f'<div class="ui-section">{badge}<span class="ui-section-title">{html.escape(label)}</span>'
            f'<span class="ui-section-note">{html.escape(note)}</span></div>')


def brand(name: str, tagline: str, icon: str = "auto_awesome") -> None:
    st.html(f'<div class="ui-brand"><div class="ui-logo">{_icon(icon)}</div><div>'
            f'<div class="ui-brand-name">{html.escape(name)}</div>'
            f'<div class="ui-brand-tag">{html.escape(tagline)}</div></div></div>')


def label(text: str) -> None:
    st.html(f'<div class="ui-label">{html.escape(text)}</div>')


def ai_status(has_key: bool, model: str, offline: str) -> None:
    """Sidebar notice: AI on (key in Streamlit secrets) or the offline fallback."""
    if has_key:
        body = f"<b>AI mode</b><br>Gemini · {html.escape(model)}"
        st.html(f'<div class="ui-status on">{_icon("check_circle")}<div>{body}</div></div>')
    else:
        body = f"<b>Demo mode</b><br>{html.escape(offline)}"
        st.html(f'<div class="ui-status off">{_icon("info")}<div>{body}</div></div>')


def tag(text: str, kind: str = "") -> str:
    """HTML for one badge. kind: "" (default), secondary, outline, ok, bad, warn, accent."""
    return f'<span class="ui-tag {kind}">{html.escape(text)}</span>'


def tags(items: list[tuple[str, str]]) -> None:
    st.html("".join(tag(text, kind) for text, kind in items))


def metrics(items: list[tuple], key: str = "") -> None:
    """A row of colourful stat cards: (label, value, note[, icon])."""
    for i, (col, item) in enumerate(zip(st.columns(len(items)), items)):
        name, value, note = item[:3]
        icon = item[3] if len(item) > 3 else "insights"
        c50, _, c600, _ = PALETTES[CARD_COLORS[i % len(CARD_COLORS)]]
        col.html(f'<div class="ui-stat" style="--c50:{c50};--c600:{c600}"><div class="ui-stat-head">'
                 f'<span class="ui-stat-label">{html.escape(name)}</span>'
                 f'<span class="ui-stat-icon">{_icon(icon)}</span></div>'
                 f'<div class="ui-stat-value" title="{html.escape(str(value))}">{html.escape(str(value))}</div>'
                 f'<div class="ui-stat-note">{html.escape(note)}</div></div>')


def badges(items: list[tuple[str, str]], key: str) -> None:
    """A group of shadcn badges: (text, variant), variant in default/secondary/outline/destructive."""
    sui.badges(items, key=key)


def alert(title: str, description: str, key: str) -> None:
    sui.alert(title, description, key=key)


def chart_colors() -> list[str]:
    return [PALETTES[c][2] for c in CARD_COLORS]

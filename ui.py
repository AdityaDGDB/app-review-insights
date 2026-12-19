"""Shared visual system: typography, header, section labels."""
import streamlit as st

ACCENT = "#2F54EB"

_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');
html, body, .stApp, .stMarkdown, button, input, textarea, select { font-family: 'Inter', sans-serif; }
.block-container { padding-top: 2.25rem; padding-bottom: 3rem; max-width: 1180px; }
h1, h2, h3, h4 { font-weight: 600; letter-spacing: -0.01em; color: #0F172A; }
[data-testid="stSidebar"] { background: #F8FAFC; border-right: 1px solid #E2E8F0; }
[data-testid="stMetricLabel"] p { font-size: 0.78rem; font-weight: 500; color: #64748B; text-transform: uppercase; letter-spacing: 0.04em; }
[data-testid="stMetricValue"] { font-weight: 600; color: #0F172A; }
.ui-eyebrow { font-size: 0.72rem; font-weight: 600; letter-spacing: 0.1em; text-transform: uppercase; color: #2F54EB; margin-bottom: 0.35rem; }
.ui-title { font-size: 1.9rem; font-weight: 700; color: #0F172A; line-height: 1.2; margin: 0; }
.ui-sub { color: #475569; font-size: 0.98rem; line-height: 1.55; margin: 0.5rem 0 1.75rem; max-width: 780px; }
.ui-section { font-size: 0.75rem; font-weight: 600; letter-spacing: 0.08em; text-transform: uppercase; color: #64748B;
              border-bottom: 1px solid #E2E8F0; padding-bottom: 0.5rem; margin: 2.25rem 0 1rem; }
.ui-brand { font-weight: 700; font-size: 1.05rem; color: #0F172A; }
.ui-muted { color: #64748B; font-size: 0.85rem; line-height: 1.5; }
.ui-tag { display: inline-block; padding: 2px 10px; border-radius: 999px; font-size: 0.72rem; font-weight: 600;
          background: #EEF2FF; color: #2F54EB; letter-spacing: 0.02em; }
.ui-tag.ok { background: #ECFDF5; color: #047857; }
.ui-tag.bad { background: #FEF2F2; color: #B91C1C; }
.ui-tag.neutral { background: #F1F5F9; color: #475569; }
</style>
"""


def setup(title: str, icon: str) -> None:
    st.set_page_config(page_title=title, page_icon=icon, layout="wide")
    st.markdown(_CSS, unsafe_allow_html=True)


def header(eyebrow: str, title: str, subtitle: str) -> None:
    st.markdown(f'<div class="ui-eyebrow">{eyebrow}</div><div class="ui-title">{title}</div>'
                f'<div class="ui-sub">{subtitle}</div>', unsafe_allow_html=True)


def section(label: str) -> None:
    st.markdown(f'<div class="ui-section">{label}</div>', unsafe_allow_html=True)


def brand(name: str, tagline: str) -> None:
    st.markdown(f'<div class="ui-brand">{name}</div><div class="ui-muted">{tagline}</div>', unsafe_allow_html=True)


def tag(text: str, kind: str = "") -> str:
    return f'<span class="ui-tag {kind}">{text}</span>'

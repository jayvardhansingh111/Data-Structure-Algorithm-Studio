"""DSA Studio design system: one stylesheet shared by every page."""

from __future__ import annotations

import streamlit as st

CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;700\
&family=Space+Grotesk:wght@500;700&display=swap');
:root {
  --bg: #0B1020; --card: #131D32; --card-2: #17223A;
  --blue: #829CFF; --mint: #57E6C1; --text: #EDF3FF; --muted: #9BAAC4;
  --border: rgba(130, 156, 255, 0.18); --radius: 16px;
  --font-head: 'Space Grotesk', 'Segoe UI', system-ui, sans-serif;
  --font-body: 'DM Sans', 'Segoe UI', system-ui, sans-serif;
}
html, body, .stApp, [data-testid="stAppViewContainer"] {
  background: var(--bg); color: var(--text); font-family: var(--font-body);
}
[data-testid="stHeader"] { background: transparent; }
h1, h2, h3, h4, .dsa-heading { font-family: var(--font-head); letter-spacing: -0.01em; }
.block-container { animation: dsa-fade-up .5s ease both; padding-top: 2.5rem; }
[data-testid="stSidebar"] { background: var(--card); border-right: 1px solid var(--border); }

/* ---------- animations ---------- */
@keyframes dsa-fade-up { from { opacity: 0; transform: translateY(12px); }
                         to { opacity: 1; transform: none; } }
@keyframes dsa-glow { 0%, 100% { background-position: 0% 50%; }
                      50% { background-position: 100% 50%; } }
@keyframes dsa-float { 0%, 100% { transform: translateY(0); } 50% { transform: translateY(-8px); } }

/* ---------- buttons ---------- */
.stButton > button, [data-testid="stFormSubmitButton"] > button {
  border-radius: 12px; border: 1px solid var(--border); background: var(--card-2);
  color: var(--text); font-weight: 500; transition: all .18s ease;
}
.stButton > button:hover, [data-testid="stFormSubmitButton"] > button:hover {
  border-color: var(--blue);
  box-shadow: 0 0 0 3px rgba(130, 156, 255, .15), 0 6px 18px rgba(0,0,0,.35);
  transform: translateY(-1px); color: #fff;
}
.stButton > button:active, [data-testid="stFormSubmitButton"] > button:active {
  transform: translateY(0); box-shadow: none; }
.stButton > button:disabled { opacity: .45; cursor: not-allowed; transform: none; }
.stButton > button[kind="primary"], [data-testid="stFormSubmitButton"] > button[kind="primary"],
[data-testid="stFormSubmitButton"] > button {
  background: linear-gradient(120deg, #829CFF, #57E6C1); color: #0B1020; border: 0;
  font-weight: 700;
}

/* ---------- inputs ---------- */
.stTextInput input, .stTextArea textarea, .stNumberInput input,
[data-baseweb="select"] > div {
  border-radius: 12px !important; background: var(--card-2) !important;
  border: 1px solid var(--border) !important; color: var(--text) !important;
  transition: border-color .15s ease, box-shadow .15s ease;
}
.stTextInput input:focus, .stTextArea textarea:focus, .stNumberInput input:focus {
  border-color: var(--blue) !important; box-shadow: 0 0 0 3px rgba(130, 156, 255, .25) !important;
}
label, [data-testid="stWidgetLabel"] { color: var(--muted) !important; font-weight: 500; }

/* ---------- alerts, metrics, forms ---------- */
[data-testid="stAlert"] { border-radius: 12px; animation: dsa-fade-up .3s ease both; }
[data-testid="stMetric"], [data-testid="stForm"] {
  background: var(--card); border: 1px solid var(--border); border-radius: var(--radius);
  padding: 14px 16px;
}
[data-testid="stMetricValue"] { font-family: var(--font-head); color: var(--mint); }
[data-testid="stTabs"] button[aria-selected="true"] { color: var(--blue); }
.dsa-error { color: #FF8A8A; font-size: .85rem; margin-top: -8px;
  animation: dsa-fade-up .25s ease both; }
.dsa-badge { display: inline-block; padding: 2px 10px; border-radius: 999px; font-size: .75rem;
  border: 1px solid var(--border); color: var(--mint); background: rgba(87, 230, 193, .08); }

/* ---------- auth hero ---------- */
.dsa-hero { position: relative; overflow: hidden; border-radius: 20px; padding: 40px 34px;
  min-height: 420px; border: 1px solid var(--border);
  background: linear-gradient(135deg, #131D32, #1B2A55, #0F3B3A, #131D32);
  background-size: 300% 300%; animation: dsa-glow 14s ease infinite; }
.dsa-hero::before { content: ""; position: absolute; inset: 0; opacity: .25;
  background-image: linear-gradient(var(--border) 1px, transparent 1px),
                    linear-gradient(90deg, var(--border) 1px, transparent 1px);
  background-size: 34px 34px; }
.dsa-hero > * { position: relative; }
.dsa-hero h1 { font-size: 2.1rem; margin: 10px 0; }
.dsa-hero p { color: var(--muted); }
.dsa-brand { font-family: var(--font-head); font-weight: 700; color: var(--blue);
  font-size: 1.1rem; }
.dsa-chip { display: inline-block; margin: 4px 6px 0 0; padding: 4px 12px; border-radius: 999px;
  background: rgba(255,255,255,.06); border: 1px solid var(--border); font-size: .85rem; }
.dsa-float { position: absolute !important; right: 26px; bottom: 22px; font-size: 2.6rem;
  opacity: .5; animation: dsa-float 5s ease-in-out infinite; }

/* ---------- dashboard ---------- */
.dsa-welcome { border-radius: 20px; padding: 28px 30px; margin-bottom: 18px;
  border: 1px solid var(--border);
  background: linear-gradient(120deg, rgba(130,156,255,.18), rgba(87,230,193,.10), #131D32);
  background-size: 200% 200%; animation: dsa-glow 16s ease infinite; }
.dsa-welcome h1 { margin: 0 0 6px; font-size: 2rem; }
.dsa-welcome p { color: var(--muted); margin: 0; }

[class*="st-key-navcard_"] { position: relative; min-height: 190px; border-radius: var(--radius);
  background: var(--card); border: 1px solid var(--border); padding: 20px; margin-bottom: 14px;
  transition: transform .2s ease, border-color .2s ease, box-shadow .2s ease;
  animation: dsa-fade-up .5s ease both; }
[class*="st-key-navcard_"]:hover, [class*="st-key-navcard_"]:focus-within {
  transform: translateY(-4px); border-color: var(--mint);
  box-shadow: 0 10px 30px rgba(87, 230, 193, .14), 0 0 0 1px rgba(130,156,255,.25); }
[class*="st-key-navcard_"] .stButton { position: absolute; inset: 0; z-index: 3; }
[class*="st-key-navcard_"] .stButton > button { width: 100%; height: 100%; opacity: 0;
  cursor: pointer; border-radius: var(--radius); }
.dsa-card-top { display: flex; justify-content: space-between; align-items: flex-start; }
.dsa-icon { width: 46px; height: 46px; border-radius: 12px; display: grid; place-items: center;
  font-size: 1.4rem; background: var(--card-2); border: 1px solid var(--border);
  transition: background .2s ease, border-color .2s ease; }
[class*="st-key-navcard_"]:hover .dsa-icon { background: rgba(87,230,193,.16);
  border-color: var(--mint); }
.dsa-arrow { color: var(--muted); font-size: 1.3rem;
  transition: transform .2s ease, color .2s ease; }
[class*="st-key-navcard_"]:hover .dsa-arrow { transform: translate(4px, -4px); color: var(--mint); }
.dsa-card-title { font-family: var(--font-head); font-size: 1.15rem; font-weight: 700;
  margin: 14px 0 4px; }
.dsa-card-text { color: var(--muted); font-size: .92rem; margin: 0 0 10px; }

@media (max-width: 768px) {
  .dsa-hero { min-height: 0; padding: 26px 20px; } .dsa-hero h1 { font-size: 1.6rem; }
}
@media (prefers-reduced-motion: reduce) {
  *, *::before, *::after { animation: none !important; transition: none !important; }
}
</style>
"""


def apply_theme() -> None:
    """Inject the stylesheet (call once per run, before drawing any page)."""
    st.markdown(CSS, unsafe_allow_html=True)


def auth_hero(title: str, subtitle: str) -> str:
    """HTML for the animated branding panel shown beside the login and register forms."""
    chips = "".join(f'<span class="dsa-chip">{label}</span>' for label in (
        "📊 Sorting", "🔎 Searching", "🧩 Data structures", "📈 Complexity", "📚 Learning"))
    return (f'<div class="dsa-hero"><div class="dsa-brand">◆ DSA Studio</div>'
            f'<h1 class="dsa-heading">{title}</h1><p>{subtitle}</p><div>{chips}</div>'
            f'<div class="dsa-float">{{ }}</div></div>')

"""The page shell shared by every workspace page.

Frame, top bar, hero banner and section headings, taken from the Upload page.
The colours are the ``--dvx-*`` tokens set by ``apply_polish``.
"""

import html

import streamlit as st

from frontend.components.ui import apply_polish, is_dark, logo_img


_SHELL_TOKENS = {
    False: {
        "edge": "#BE97E6",
        "bg": "#F4F3F9",
        "glow": "rgba(106,56,208,.13)",
        "dot": "rgba(106,56,208,.09)",
        "frame": "rgba(255,255,255,.97)",
        "hero": "linear-gradient(125deg, #1E123B 0%, #441E7E 58%, #6A38D0 100%)",
        "hero-sub": "#E2D9F8",
        "pill-bg": "rgba(255,255,255,.12)",
        "pill-ink": "#F7B2CE",
        "card-shadow": "0 6px 18px rgba(24,12,58,.06)",
    },
    True: {
        "edge": "#7650AC",
        "bg": "#090612",
        "glow": "rgba(157,123,255,.16)",
        "dot": "rgba(56,232,209,.08)",
        "frame": "rgba(19,13,36,.97)",
        "hero": "linear-gradient(125deg, #140B29 0%, #2D145C 52%, #5A238F 100%)",
        "hero-sub": "#D7CEEF",
        "pill-bg": "rgba(56,232,209,.14)",
        "pill-ink": "#5EF2DF",
        "card-shadow": "0 8px 20px rgba(4,2,10,.36)",
    },
}

# Purple, pink and teal stops, shared by every gradient accent.
_ACCENT_STOPS = "#7C4DE8, #E0448A 55%, #18B8A6"

_CSS = """
:root {
    --dvx-top: linear-gradient(90deg, STOPS) top / 100% 4px no-repeat;
    --dvx-left: linear-gradient(180deg, STOPS) left / 4px 100% no-repeat;
    --dvx-ease: .22s ease;
}
@keyframes dvx-in {
    from { opacity: 0; transform: translateY(10px); }
    to { opacity: 1; transform: translateY(0); }
}

/* Frame */
html body .stApp {
    background-color: var(--dvx-bg) !important;
    background-image:
        radial-gradient(ellipse 80% 45% at 50% -10%, var(--dvx-glow), transparent 72%),
        radial-gradient(var(--dvx-dot) 1.2px, transparent 1.2px) !important;
    background-size: 100% 100%, 24px 24px !important;
    color: var(--dvx-ink) !important;
}
html body .stApp :is([data-testid="stAppViewContainer"], [data-testid="stMain"]) {
    background: transparent !important;
    color: var(--dvx-ink);
}
.stApp :is([data-testid="stDecoration"], .stAppDeployButton, #MainMenu, footer),
.stApp [data-testid="stElementContainer"]:has(
    > :is([data-testid="stHtml"], [data-testid="stMarkdown"]) style) {
    display: none !important;
}
.stApp [data-testid="stMainBlockContainer"] {
    max-width: 100% !important;
    width: 100% !important;
    flex: 1 0 auto !important;
    min-height: 100vh;
    margin: 0 !important;
    padding: 20px 32px 32px !important;
    border: 1.5px solid var(--dvx-edge) !important;
    border-radius: 18px !important;
    background: var(--dvx-top), var(--dvx-frame);
}
.stApp [data-testid="stMainBlockContainer"] [data-testid="stVerticalBlock"] { gap: 1.1rem; }
.stApp [data-testid="stMarkdownContainer"] { margin-bottom: 0; }

/* Top bar */
.dvx-brand-row { display: flex; justify-content: flex-end; }
.dvx-brand {
    display: inline-flex;
    align-items: center;
    gap: 10px;
    padding: 6px 14px 6px 8px;
    border: 1.5px solid var(--dvx-edge);
    border-radius: 12px;
    background: var(--dvx-surface);
    box-shadow: var(--dvx-card-shadow);
    color: var(--dvx-ink);
    font: 800 16px/1.6 'Manrope', sans-serif;
    white-space: nowrap;
}
.dvx-brand img { display: block; flex: none; }

/* Hero */
.dvx-hero {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 28px;
    padding: 32px 36px;
    border: 1.5px solid color-mix(in srgb, var(--dvx-accent) 40%, transparent);
    border-radius: 20px;
    background: var(--dvx-top), var(--dvx-hero);
    box-shadow: 0 14px 30px rgba(15, 7, 36, .24);
}
.dvx-hero-top { display: flex; flex-wrap: wrap; gap: 8px; margin-bottom: 10px; }
.dvx-eyebrow {
    padding: 4px 10px;
    border-radius: 999px;
    background: var(--dvx-pill-bg);
    color: var(--dvx-pill-ink);
    font: 800 11px/1.6 'Manrope', sans-serif;
    letter-spacing: .07em;
    text-transform: uppercase;
}
.stApp .dvx-hero h1 {
    margin: 0 0 8px;
    padding: 0;
    color: #FFFFFF !important;
    font-size: clamp(24px, 3vw, 32px);
    font-weight: 800;
    letter-spacing: -.02em;
    line-height: 1.15;
    overflow-wrap: anywhere;
}
.stApp .dvx-hero p {
    margin: 0;
    color: var(--dvx-hero-sub) !important;
    font-size: 14.5px;
    line-height: 1.65;
}

/* Section headings */
.dvx-head {
    margin-top: 10px;
    padding: 15px 20px;
    border: 1.5px solid var(--dvx-edge);
    border-radius: 16px;
    background: var(--dvx-left),
        linear-gradient(90deg, var(--dvx-soft), var(--dvx-surface) 65%);
    box-shadow: var(--dvx-card-shadow);
}
.stApp .dvx-head h2 {
    margin: 0;
    padding: 0;
    color: var(--dvx-ink) !important;
    font-size: 19px;
    font-weight: 800;
    line-height: 1.35;
}
.stApp .dvx-head p {
    margin: 3px 0 0;
    color: var(--dvx-muted) !important;
    font-size: 13px;
    line-height: 1.55;
}

/* Cards */
.stApp :is(CARDS, NOTES) {
    position: relative;
    border: 1.5px solid var(--dvx-edge) !important;
    border-radius: 16px !important;
    box-shadow: var(--dvx-card-shadow);
    transition: transform var(--dvx-ease), border-color var(--dvx-ease),
        box-shadow var(--dvx-ease);
}
.stApp :is(CARDS) {
    padding: 20px !important;
    background: var(--dvx-top), linear-gradient(180deg, var(--dvx-surface),
        color-mix(in srgb, var(--dvx-soft) 45%, var(--dvx-surface))) !important;
}
.stApp :is(NOTES) {
    padding: 18px 22px !important;
    background: var(--dvx-left),
        linear-gradient(95deg, var(--dvx-soft), var(--dvx-surface) 75%) !important;
}
.stApp .dc-action {
    border-radius: 18px;
    background-image: linear-gradient(90deg, STOPS), var(--dvx-hero);
    background-position: top, center;
    background-size: 100% 4px, 100% 100%;
    background-repeat: no-repeat;
}
.stApp :is(CARDS, NOTES):hover {
    border-color: var(--dvx-accent) !important;
    box-shadow: 0 12px 26px color-mix(in srgb, var(--dvx-accent) 24%, transparent);
    transform: translateY(-3px);
}

/* Card rows: one gap everywhere, and equal heights across the columns */
.stApp [data-testid="stHorizontalBlock"]:has(> [data-testid="stColumn"]
    > [data-testid="stVerticalBlock"] > [data-testid="stElementContainer"] :is(CARDS)) {
    gap: 18px;
}
.stApp [data-testid="stColumn"]:not(:has([data-testid="stPlotlyChart"], [data-testid="stDataFrame"]))
    > [data-testid="stVerticalBlock"]:has(> [data-testid="stElementContainer"] :is(CARDS)) {
    gap: 18px;
    height: 100%;
}
.stApp [data-testid="stElementContainer"]:has(:is(CARDS)) { display: grid; flex: 1 0 auto; }
.stApp :is([data-testid="stHtml"], [data-testid="stMarkdown"],
    [data-testid="stMarkdownContainer"]):has(:is(CARDS)) {
    display: grid;
    grid-template-columns: minmax(0, 1fr);
}
.stApp [data-testid="stElementContainer"] :is(CARDS, NOTES) { margin-bottom: 0; }

/* Charts, tables and grouped controls */
.stApp :is([data-testid="stPlotlyChart"], [data-testid="stDataFrame"],
    [data-testid="stFileUploader"], [class*="st-key-dvx_filters"]) {
    position: relative;
    border: 1.5px solid var(--dvx-edge) !important;
    border-radius: 16px !important;
    box-shadow: var(--dvx-card-shadow) !important;
    transition: border-color var(--dvx-ease), box-shadow var(--dvx-ease);
}
.stApp :is([data-testid="stPlotlyChart"], [data-testid="stDataFrame"]):hover {
    border-color: var(--dvx-accent) !important;
}
.stApp [class*="st-key-dvx_filters"] { padding: 20px; background: var(--dvx-top), var(--dvx-surface); }
.stApp [data-testid="stPlotlyChart"]::before {
    content: "";
    position: absolute;
    inset: 0 0 auto;
    z-index: 1;
    height: 4px;
    background: var(--dvx-top);
    pointer-events: none;
}

.stApp [data-testid="stExpander"], .stApp .dvx-footer { border: 1.5px solid var(--dvx-edge) !important; }

/* Load-in motion: once per element, and nothing stays transformed after it. */
.stApp :is(.dvx-hero, .dvx-head, .dc-action, CARDS, NOTES,
    [data-testid="stPlotlyChart"], [data-testid="stDataFrame"],
    [data-testid="stFileUploader"], [class*="st-key-dvx_filters"], .st-key-dvx_dataset_strip) {
    animation: dvx-in .3s ease backwards;
}
.stApp [data-testid="stColumn"]:nth-child(2) :is(CARDS) { animation-delay: .04s; }
.stApp [data-testid="stColumn"]:nth-child(3) :is(CARDS) { animation-delay: .08s; }
.stApp [data-testid="stColumn"]:nth-child(n + 4) :is(CARDS) { animation-delay: .12s; }

/* Buttons and messages */
.stApp [data-testid="stMain"] :is([data-testid="stButton"], [data-testid="stDownloadButton"])
    button[data-testid="stBaseButton-secondary"] {
    border: 1.5px solid var(--dvx-edge) !important;
    background: var(--dvx-surface) !important;
    box-shadow: var(--dvx-card-shadow);
    color: var(--dvx-ink) !important;
    font-weight: 800;
}
.stApp [data-testid="stMain"] :is([data-testid="stButton"], [data-testid="stDownloadButton"])
    button {
    position: relative;
    transition: transform var(--dvx-ease), border-color var(--dvx-ease),
        box-shadow var(--dvx-ease);
}
.stApp [data-testid="stMain"] :is([data-testid="stButton"], [data-testid="stDownloadButton"])
    button:not(:disabled):hover {
    border-color: var(--dvx-accent) !important;
    transform: translateY(-3px);
    box-shadow: 0 10px 20px color-mix(in srgb, var(--dvx-accent) 26%, transparent);
}
/* Keeps the pointer over a lifted item, so its lower edge does not flicker. */
.stApp :is(CARDS, NOTES):hover::after,
.stApp [data-testid="stMain"] :is([data-testid="stButton"], [data-testid="stDownloadButton"])
    button:not(:disabled):hover::after {
    content: "";
    position: absolute;
    inset: 100% 0 auto;
    height: 7px;
}
.stApp [data-testid="stMain"] :is([data-testid="stButton"], [data-testid="stDownloadButton"])
    button[data-testid="stBaseButton-secondary"]:not(:disabled):hover {
    background: var(--dvx-soft) !important;
}
.stApp [data-testid="stAlert"] {
    overflow: hidden;
    border: 1.5px solid var(--dvx-edge) !important;
    border-left: 5px solid var(--dvx-accent) !important;
    border-radius: 16px !important;
    background: linear-gradient(90deg, var(--dvx-soft), var(--dvx-surface)) !important;
    box-shadow: var(--dvx-card-shadow);
}
.stApp [data-testid="stAlertContainer"] { background: transparent !important; }
.stApp [data-testid="stAlert"] :is(p, code, svg, [data-testid="stIconMaterial"]) {
    color: var(--dvx-ink) !important;
}
.stApp [data-testid="stAlert"]:has([data-testid="stAlertContentSuccess"]) {
    border-left-color: #1F9D68 !important;
}
.stApp [data-testid="stAlert"]:has([data-testid="stAlertContentWarning"]) {
    border-left-color: #D98A0B !important;
}
.stApp [data-testid="stAlert"]:has([data-testid="stAlertContentError"]) {
    border-left-color: #D6336C !important;
}

/* Tab scroll arrows, shown when the tabs do not fit */
.stApp [data-testid="stTabsScrollRight"] {
    background: linear-gradient(90deg, transparent, var(--dvx-frame) 45%) !important;
    color: var(--dvx-ink) !important;
}
.stApp [data-testid="stTabsScrollLeft"] {
    background: linear-gradient(270deg, transparent, var(--dvx-frame) 45%) !important;
    color: var(--dvx-ink) !important;
}

/* Dataset strip */
@media (min-width: 701px) {
    .stApp .st-key-dataset_change_file { max-width: 220px; margin-left: auto; }
}
.stApp .st-key-dvx_dataset_strip {
    padding: 8px 10px 8px 16px;
    border: 1.5px solid var(--dvx-edge);
    border-radius: 16px;
    background: var(--dvx-surface);
}
.stApp .st-key-dvx_dataset_strip button { min-height: 36px; padding: 4px 16px; }
.dvx-strip {
    display: flex;
    align-items: center;
    gap: 10px;
    min-width: 0;
    color: var(--dvx-muted);
    font: 500 13px/1.4 'Manrope', sans-serif;
}
.dvx-strip i {
    flex: none;
    width: 8px;
    height: 8px;
    border-radius: 50%;
    background: #18B8A6;
}
.dvx-strip strong {
    overflow: hidden;
    color: var(--dvx-ink);
    font-weight: 700;
    text-overflow: ellipsis;
    white-space: nowrap;
}
.dvx-strip span { flex: none; }

/* The clear header lies over the top bar, so let clicks through to it. */
.stApp [data-testid="stHeader"], .stApp [data-testid="stHeader"] * { pointer-events: none; }
.stApp [data-testid="stExpandSidebarButton"],
.stApp [data-testid="stExpandSidebarButton"] * { pointer-events: auto; }

@media (max-width: 700px) {
    .stApp [data-testid="stMainBlockContainer"] {
        padding: 16px !important;
    }
    .dvx-hero { padding: 22px; }
    .stApp [data-testid="stFileUploaderDropzone"] { flex-wrap: wrap; }
    .stApp [data-testid="stFileUploaderDropzone"] > *,
    .stApp [data-testid="stFileUploaderDropzoneInstructions"] * {
        min-width: 0;
        max-width: 100%;
        white-space: normal !important;
    }
    .stApp .dvx-hero h1 { font-size: 23px; }
}
@media (prefers-reduced-motion: reduce) {
    .stApp :is(CARDS, NOTES, button):hover { transform: none !important; }
}
"""

_CARDS = (
    '.up-metric, .dc-kpi, .dc-breakdown, .dc-step, .dc-total, .sa-kpi, .sf-card, .seg-card, .bi-card, '
    '.dv-kpi, [class*="st-key-dv_card_"], [data-testid="stMetric"]'
)
_NOTES = (
    ".up-info, .dc-dataset-card, .sa-insight, .sf-note, .seg-insight, .bi-insight"
)

_CSS = (
    _CSS.replace("CARDS", _CARDS)
    .replace("NOTES", _NOTES)
    .replace("STOPS", _ACCENT_STOPS)
)

# Only the Dashboard has a sidebar, and its open button sits in this header.
_HIDE_HEADER = """
.stApp [data-testid="stHeader"] { height: 0 !important; visibility: hidden !important; }
"""


def apply_shell(sidebar=False):
    """Add the shared look. Call after a page's own styles."""

    apply_polish()

    tokens = "".join(
        f"--dvx-{name}:{value};"
        for name, value in _SHELL_TOKENS[is_dark()].items()
    )

    st.html(
        f"<style>:root{{{tokens}}}{_CSS}{'' if sidebar else _HIDE_HEADER}</style>"
    )


def render_brand():
    st.html(
        '<div class="dvx-brand-row"><div class="dvx-brand">'
        f"{logo_img(28)}<span>DataVision AI</span></div></div>"
    )


def render_top_bar(key):
    """Back button on the left, DataVision AI badge on the right."""

    back, brand = st.columns([1.8, 3.7], vertical_alignment="center")

    with back:
        if st.button("← Back to Dashboard", key=key, width=320):
            st.session_state["page"] = "Dashboard"
            st.rerun()

    with brand:
        render_brand()


def render_hero(eyebrow, title, subtitle, badge_html="", art_html=""):
    """The gradient banner. The two ``_html`` arguments must be safe HTML."""

    st.html(
        '<div class="dvx-hero"><div><div class="dvx-hero-top">'
        f'<span class="dvx-eyebrow">{html.escape(eyebrow)}</span>{badge_html}</div>'
        f"<h1>{html.escape(title)}</h1><p>{html.escape(subtitle)}</p></div>"
        f"{art_html}</div>"
    )


def render_section(title, subtitle=""):
    note = f"<p>{html.escape(str(subtitle))}</p>" if subtitle else ""
    st.html(
        f'<div class="dvx-head"><h2>{html.escape(str(title))}</h2>{note}</div>'
    )

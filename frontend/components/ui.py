"""Shared presentation helpers: HTML, footer, charts, tables and polish CSS."""

import base64

import plotly.express as px
import streamlit as st


FONT = "Manrope, sans-serif"

CHART_CONFIG = {
    "displaylogo": False,
    "responsive": True,
    "modeBarButtonsToRemove": ["lasso2d", "select2d", "autoScale2d"],
}

MONEY = "%,.2f"
WHOLE = "%,.0f"
PERCENT = "%.1f%%"


def is_dark():
    return bool(st.session_state.get("dashboard_dark_mode", False))


# ==================================================
# HTML
# ==================================================

def render_html(markup):
    """Render HTML without indentation, so tags never show up as text."""

    st.html(
        "\n".join(line.strip() for line in markup.strip().splitlines())
    )


def _svg_img(svg, size):
    encoded = base64.b64encode(svg.encode("utf-8")).decode("ascii")
    return (
        f'<img src="data:image/svg+xml;base64,{encoded}" '
        f'width="{size}" height="{size}" alt="" />'
    )


_LOGO = (
    '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 48 48" fill="none">'
    '<defs><linearGradient id="g" x1="2" y1="2" x2="46" y2="46" '
    'gradientUnits="userSpaceOnUse">'
    '<stop offset="0%" stop-color="#24113D"/>'
    '<stop offset="52%" stop-color="#713BDB"/>'
    '<stop offset="100%" stop-color="#F04491"/></linearGradient></defs>'
    '<rect x="2" y="2" width="44" height="44" rx="13" fill="url(#g)"/>'
    '<rect x="12" y="26" width="5" height="11" rx="2.5" fill="#FFFFFF"/>'
    '<rect x="21.5" y="20.5" width="5" height="16.5" rx="2.5" fill="#42D8C5"/>'
    '<rect x="31" y="15.5" width="5" height="21.5" rx="2.5" fill="#FFAD42"/>'
    '<path d="M14.5 21L24 15.5L33.5 10.5" stroke="#FFFFFF" '
    'stroke-width="2.2" stroke-linecap="round"/></svg>'
)

_CREATORS = (
    '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none">'
    '<circle cx="9" cy="8.5" r="3" fill="#8B5CF6"/>'
    '<path d="M4 18.5C4 15.8 6.2 14 9 14C11.8 14 14 15.8 14 18.5" '
    'stroke="#8B5CF6" stroke-width="1.8" stroke-linecap="round"/>'
    '<circle cx="16.5" cy="9.5" r="2.5" fill="#F04491"/>'
    '<path d="M13.5 18.5C13.8 16.5 15.1 15.2 16.8 15.2C18.6 15.2 20 16.6 20 18.5" '
    'stroke="#F04491" stroke-width="1.8" stroke-linecap="round"/></svg>'
)


def logo_img(size):
    return _svg_img(_LOGO, size)


def render_footer():
    """The single-line footer used on every workspace page."""

    st.html(
        '<div class="dvx-footer">'
        f'{_svg_img(_LOGO, 20)}'
        '<span>&copy; 2026 DataVision AI</span>'
        '<span>&bull;</span>'
        f'{_svg_img(_CREATORS, 18)}'
        '<span>Developed by <strong>Hareem &amp; Eshaal</strong></span>'
        '</div>'
    )


# ==================================================
# POLISH CSS
# ==================================================

_TOKENS = {
    False: {
        "surface": "#FFFFFF", "soft": "#F2EEFC", "ink": "#18132B",
        "muted": "#5E5775", "line": "#E1DCF0", "accent": "#6A38D0",
        "pink": "#D63A7A",
    },
    True: {
        "surface": "#140E27", "soft": "#1F153B", "ink": "#F6F3FF",
        "muted": "#A99EC9", "line": "#2E2252", "accent": "#9D7BFF",
        "pink": "#FF6BA6",
    },
}

_BASE_CSS = """
.stApp, .stApp :is(h1, h2, h3, h4, p, li, label, input, button, small, strong, b),
.stApp :is([class^="seg-"], [class^="sf-"], [class^="sa-"], [class^="bi-"],
    [class^="dc-"], [class^="up-"], [class^="dv-"]) {
    font-family: 'Manrope', sans-serif !important;
}
.stApp [data-testid="stCaptionContainer"] {
    opacity: 1;
    color: var(--dvx-muted) !important;
}
.stApp [data-testid="stCaptionContainer"] p { color: var(--dvx-muted) !important; }
.stApp [data-testid="stMain"] hr {
    margin: 10px 0;
    border: 0;
    border-top: 1px solid var(--dvx-line) !important;
}
.stApp [data-testid="stTextInputRootElement"],
.stApp [data-testid="stTextInput"] input {
    background-color: var(--dvx-surface) !important;
}
.stApp .sa-kpi-label { letter-spacing: .03em; line-height: 1.25; }
.stApp [role="tablist"] { gap: 8px; }
.stApp [data-testid="stTab"] {
    padding: 10px 14px;
    border-radius: 10px 10px 0 0;
    transition: background-color .18s ease;
}
.stApp [data-testid="stTab"] p {
    color: var(--dvx-muted) !important;
    font-weight: 700;
}
.stApp [data-testid="stTab"]:hover { background: var(--dvx-soft); }
.stApp [data-testid="stTab"]:hover p { color: var(--dvx-ink) !important; }
.stApp [data-testid="stTab"][aria-selected="true"] { background: var(--dvx-soft); }
.stApp [data-testid="stTab"][aria-selected="true"] p { color: var(--dvx-accent) !important; }
.stApp [class*="-kpi-value"], .stApp [class*="-card-value"],
.stApp .dv-kpi b, .stApp .up-metric b, .stApp .dc-breakdown-number,
.stApp .dc-dataset-value, .stApp [data-testid="stMetricValue"] {
    font-variant-numeric: tabular-nums;
    letter-spacing: -.02em;
}
.stApp :is(.seg-card, .sf-card, .bi-card, .bi-insight, [data-testid="stMetric"]) {
    transition: transform .18s ease, border-color .18s ease, box-shadow .18s ease;
}
.stApp :is(.sf-card, [data-testid="stMetric"]):hover {
    transform: translateY(-3px);
    border-color: var(--dvx-accent);
    box-shadow: 0 10px 22px color-mix(in srgb, var(--dvx-accent) 20%, transparent);
}
.stApp :is(.seg-card, .bi-card):hover { transform: translateY(-3px); }
.stApp :is(.seg-subheading, .bi-subtitle, .seg-card-note, .bi-card-note,
    .sf-card-note, .sf-card-label, .bi-card-label) {
    font-size: 12.5px !important;
}
.stApp :is([data-testid="stButton"], [data-testid="stDownloadButton"]) button {
    min-height: 44px;
    border-radius: 12px !important;
}
.stApp button[data-testid="stBaseButton-primary"] {
    background: linear-gradient(95deg, #6A38D0, #D63A7A) !important;
    border-color: transparent !important;
    color: #FFFFFF !important;
}
.stApp button[data-testid="stBaseButton-primary"] p { color: #FFFFFF !important; }
.stApp button[data-testid="stBaseButton-primary"]:hover {
    background: linear-gradient(95deg, #5A2BC0, #C22F6C) !important;
}
.stApp button:disabled { opacity: .55 !important; cursor: not-allowed; }
.stApp button:focus-visible {
    outline: 3px solid var(--dvx-accent) !important;
    outline-offset: 2px;
}
.stApp [data-testid="stMainBlockContainer"] {
    -webkit-backdrop-filter: none !important;
    backdrop-filter: none !important;
}
/* The content fills this box exactly, so padding would cut off axis titles. */
.stApp :is([data-testid="stPlotlyChart"], [data-testid="stDataFrame"]) {
    overflow: hidden;
    padding: 0 !important;
}
.stApp [data-testid="stHeader"] { background: transparent !important; }
.dvx-footer {
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 8px;
    margin-top: 20px;
    padding: 14px 16px;
    border: 1.5px solid var(--dvx-line);
    border-radius: 14px;
    background: var(--dvx-surface);
    color: var(--dvx-muted);
    font: 500 13px/1.4 'Manrope', sans-serif;
    white-space: nowrap;
}
.dvx-footer img { display: block; flex: none; }
.dvx-footer strong { color: var(--dvx-ink); font-weight: 800; }
@media (max-width: 480px) {
    .dvx-footer { gap: 5px; padding: 12px 6px; font-size: 10.5px; }
}
@media (prefers-reduced-motion: reduce) {
    .stApp * { transition: none !important; animation: none !important; }
}
"""

# The app's dark mode is a session switch, while Streamlit's own theme stays
# light. These rules cover the native widgets that would otherwise stay light.
_DARK_CSS = """
.stApp [data-testid="stMain"] [data-testid="stMarkdownContainer"] :is(li, strong) {
    color: var(--dvx-ink);
}
.stApp [data-testid="stMain"] [data-testid="stMarkdownContainer"] > p { color: inherit; }
.stApp [data-testid="stWidgetLabel"] p { color: var(--dvx-ink) !important; }
.stApp [data-testid="stTextInput"] input,
.stApp :is([data-testid="stTextInputRootElement"], [data-testid="stDateInputField"],
    [data-testid="stSelectbox"] [role="group"]) {
    background-color: var(--dvx-soft) !important;
    border-color: var(--dvx-line) !important;
    color: var(--dvx-ink) !important;
}
.stApp [data-testid="stDateInputField"] :is(div, span, svg, button),
.stApp [data-testid="stSelectbox"] :is(input, div, svg) { color: var(--dvx-ink) !important; }
.stApp [data-testid="stTooltipIcon"] svg { color: var(--dvx-muted) !important; stroke: var(--dvx-muted) !important; }
.stApp input::placeholder { color: var(--dvx-muted) !important; opacity: .85; }
.stApp :is([data-testid="stSlider"], [data-testid="stSelectSlider"])
    :is(p, div) { color: var(--dvx-ink); }
.stApp [data-testid="stAlert"] {
    background: var(--dvx-soft) !important;
    border: 1.5px solid var(--dvx-line);
    border-radius: 13px;
}
.stApp [data-testid="stAlertContainer"] { background: transparent !important; }
.stApp [data-testid="stAlert"] :is(p, span, svg) { color: var(--dvx-ink) !important; }
.stApp :is([data-testid="stButton"], [data-testid="stDownloadButton"])
    button[data-testid="stBaseButton-secondary"] {
    background: var(--dvx-soft) !important;
    border-color: var(--dvx-line) !important;
    color: var(--dvx-ink) !important;
}
.stApp button[data-testid="stBaseButton-secondary"]:hover {
    border-color: var(--dvx-accent) !important;
}
/* Tables are drawn on a canvas in the light theme: invert the lightness, keep
   the hues, and let the dark surface show through. */
.stApp [data-testid="stDataFrame"] { background: var(--dvx-surface) !important; }
.stApp [data-testid="stDataFrame"] canvas {
    filter: invert(.93) hue-rotate(180deg);
    mix-blend-mode: lighten;
}
"""


def apply_polish():
    """Add the shared finishing styles. Call after a page's own styles."""

    dark = is_dark()
    tokens = "".join(
        f"--dvx-{name}:{value};" for name, value in _TOKENS[dark].items()
    )

    st.html(
        "<style>@import url('https://fonts.googleapis.com/css2?"
        "family=Manrope:wght@400;500;600;700;800&display=swap');"
        f":root{{{tokens}}}{_BASE_CSS}{_DARK_CSS if dark else ''}</style>"
    )


# ==================================================
# CHARTS
# ==================================================

def _style_figure(fig, colors, title, height):
    text, muted, grid = colors["text"], colors["muted"], colors["grid"]

    axis = dict(
        automargin=True,
        gridcolor=grid,
        linecolor=grid,
        zerolinecolor=grid,
        tickfont=dict(color=muted, size=12),
        title_font=dict(color=text, size=13),
        title_standoff=12,
    )

    fig.update_layout(
        template="plotly_dark" if colors["dark"] else "plotly_white",
        height=height,
        title=dict(
            text=title or "",
            x=0.02,
            xanchor="left",
            font=dict(size=16, color=text, family=FONT),
        ),
        paper_bgcolor=colors["surface"],
        plot_bgcolor=colors["surface"],
        font=dict(family=FONT, size=12.5, color=text),
        margin=dict(l=16, r=28, t=60 if title else 28, b=20),
        legend=dict(
            title_text="",
            orientation="h",
            x=0.5,
            xanchor="center",
            y=-0.2,
            yanchor="top",
            font=dict(color=text, size=12),
            bgcolor="rgba(0,0,0,0)",
        ),
        hoverlabel=dict(
            bgcolor="#30234D" if colors["dark"] else "#211638",
            bordercolor=colors["accent"],
            font=dict(color="#FFFFFF", size=13, family=FONT),
        ),
        coloraxis_showscale=False,
        separators=".,",
        bargap=0.28,
        barcornerradius=5,
    )
    fig.update_xaxes(**axis)
    fig.update_yaxes(**axis)
    return fig


@st.cache_data(scope="session", max_entries=80, show_spinner=False)
def build_chart(kind, data, colors, title="", height=390,
                px_args=None, trace=None, layout=None):
    """Build a themed Plotly Express figure from already aggregated data."""

    fig = getattr(px, kind)(data, **(px_args or {}))
    _style_figure(fig, colors, title, height)

    if trace:
        fig.update_traces(**trace)
    if layout:
        fig.update_layout(**layout)

    return fig


def chart_colors(surface, text, muted, grid, accent):
    return {
        "dark": is_dark(), "surface": surface, "text": text,
        "muted": muted, "grid": grid, "accent": accent,
    }


def show_chart(fig, key=None):
    st.plotly_chart(
        fig, width="stretch", theme=None, config=CHART_CONFIG, key=key
    )


def show_markers(data):
    """Point markers help on short series and only add clutter on long ones."""

    return len(data) <= 60


# ==================================================
# TABLES
# ==================================================

_IDENTIFIER_WORDS = ("id", "no", "code", "number", "phone", "zip", "year")


def _is_identifier(column):
    name = str(column).strip().lower().replace("_", " ")
    return any(
        name == word or name.endswith(word if word == "id" else f" {word}")
        for word in _IDENTIFIER_WORDS
    ) or name in {"invoiceno", "stockcode", "productcode", "ordernumber"}


def number_columns(df):
    """Column config that formats quantities and money but leaves IDs plain."""

    config = {}

    for column in df.select_dtypes("number").columns:
        values = df[column].dropna()
        whole = bool((values % 1 == 0).all())

        if _is_identifier(column):
            pattern = "%.0f" if whole else None
        else:
            pattern = WHOLE if whole else MONEY

        if pattern:
            config[column] = st.column_config.NumberColumn(format=pattern)

    return config


import base64
import re
import streamlit as st

from backend.authentication import init_auth_state, register_user


BUSINESS_TYPES = [
    "Retail Store",
    "E-commerce",
    "Wholesale",
    "Supermarket",
    "Manufacturing",
    "Other",
]

INDUSTRIES = [
    "Fashion",
    "Electronics",
    "Grocery",
    "Beauty",
    "Home & Furniture",
    "Other",
]

BUSINESS_SIZES = [
    "Small",
    "Medium",
    "Large",
    "Enterprise",
]

PRODUCT_RANGES = [
    "1–50",
    "51–500",
    "500+",
]

BUSINESS_GOALS = [
    "Increase Sales",
    "Forecast Future Sales",
    "Understand Customer Behaviour",
    "Track Business Performance",
]


def _svg_img(svg_code: str, width: int, height: int) -> str:
    b64 = base64.b64encode(svg_code.strip().encode("utf-8")).decode("utf-8")
    return (
        f'<img src="data:image/svg+xml;base64,{b64}" '
        f'width="{width}" height="{height}" '
        f'style="display:block;flex-shrink:0;" alt="" />'
    )


def _datavision_logo(size: int = 40) -> str:
    svg = """
    <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 48 48" fill="none">
        <defs>
            <linearGradient id="dvRegBg" x1="2" y1="2" x2="46" y2="46" gradientUnits="userSpaceOnUse">
                <stop offset="0%" stop-color="#24113D"/>
                <stop offset="52%" stop-color="#713BDB"/>
                <stop offset="100%" stop-color="#F04491"/>
            </linearGradient>
            <linearGradient id="dvRegLine" x1="11" y1="28" x2="36" y2="12" gradientUnits="userSpaceOnUse">
                <stop offset="0%" stop-color="#42D8C5"/>
                <stop offset="100%" stop-color="#FFAD42"/>
            </linearGradient>
        </defs>
        <rect x="2" y="2" width="44" height="44" rx="13" fill="url(#dvRegBg)"/>
        <rect x="2.8" y="2.8" width="42.4" height="42.4" rx="12.2" stroke="rgba(255,255,255,0.3)" stroke-width="1.3"/>
        <path d="M9.5 19.5C13.6 13.4 18.7 10.8 24 10.8C29.3 10.8 34.4 13.4 38.5 19.5"
              stroke="rgba(255,255,255,0.42)" stroke-width="1.8" stroke-linecap="round"/>
        <rect x="12" y="26" width="5" height="11" rx="2.5" fill="#FFFFFF"/>
        <rect x="21.5" y="20.5" width="5" height="16.5" rx="2.5" fill="#42D8C5"/>
        <rect x="31" y="15.5" width="5" height="21.5" rx="2.5" fill="#FFAD42"/>
        <path d="M14.5 23.5L24 18L33.5 13" stroke="url(#dvRegLine)" stroke-width="2" stroke-linecap="round"/>
        <circle cx="14.5" cy="23.5" r="2.2" fill="#FFFFFF"/>
        <circle cx="24" cy="18" r="2.2" fill="#42D8C5"/>
        <circle cx="33.5" cy="13" r="2.4" fill="#FFAD42"/>
        <path d="M36.5 6.8L37.3 9L39.5 9.8L37.3 10.6L36.5 12.8L35.7 10.6L33.5 9.8L35.7 9L36.5 6.8Z" fill="#FFFFFF"/>
    </svg>
    """
    return _svg_img(svg, size, size)


def _creators_logo() -> str:
    svg = """
    <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none">
        <circle cx="9" cy="8.5" r="3" fill="#713BDB"/>
        <path d="M4 18.5C4 15.8 6.2 14 9 14C11.8 14 14 15.8 14 18.5" stroke="#713BDB" stroke-width="1.8" stroke-linecap="round"/>
        <circle cx="16.5" cy="9.5" r="2.5" fill="#F04491"/>
        <path d="M13.5 18.5C13.8 16.5 15.1 15.2 16.8 15.2C18.6 15.2 20 16.6 20 18.5" stroke="#F04491" stroke-width="1.8" stroke-linecap="round"/>
    </svg>
    """
    return _svg_img(svg, 19, 19)


def _showcase_graphic() -> str:
    svg = """
    <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 420 200" fill="none">
        <defs>
            <linearGradient id="dvPanelGrad" x1="0" y1="0" x2="1" y2="1">
                <stop offset="0%" stop-color="rgba(255,255,255,0.22)"/>
                <stop offset="100%" stop-color="rgba(255,255,255,0.06)"/>
            </linearGradient>
            <linearGradient id="dvBarGrad" x1="0" y1="0" x2="0" y2="1">
                <stop offset="0%" stop-color="#99F6E4"/>
                <stop offset="100%" stop-color="#18B8A6"/>
            </linearGradient>
        </defs>
        <rect x="14" y="10" width="392" height="178" rx="20" fill="url(#dvPanelGrad)" stroke="rgba(255,255,255,0.28)" stroke-width="1.4"/>
        <polygon points="52,142 174,88 246,120 124,174" fill="#24113D" stroke="rgba(255,255,255,0.35)" stroke-width="1.5"/>
        <polygon points="68,138 174,92 228,116 122,162" fill="#371B82"/>
        <polyline points="86,134 124,122 156,128 196,105" fill="none" stroke="#FFAD42" stroke-width="3.2" stroke-linecap="round" stroke-linejoin="round"/>
        <circle cx="86" cy="134" r="4" fill="#FFFFFF"/>
        <circle cx="124" cy="122" r="4" fill="#42D8C5"/>
        <circle cx="156" cy="128" r="4" fill="#F04491"/>
        <circle cx="196" cy="105" r="4.5" fill="#FFAD42"/>
        <rect x="272" y="104" width="22" height="54" rx="5" fill="rgba(255,255,255,0.24)" stroke="rgba(255,255,255,0.4)"/>
        <rect x="302" y="78" width="22" height="80" rx="5" fill="url(#dvBarGrad)"/>
        <rect x="332" y="52" width="22" height="106" rx="5" fill="#FFAD42"/>
        <rect x="52" y="24" width="132" height="34" rx="11" fill="rgba(255,255,255,0.16)" stroke="rgba(255,255,255,0.3)"/>
        <circle cx="71" cy="41" r="6.5" fill="#42D8C5"/>
        <rect x="85" y="34" width="76" height="5.5" rx="2.75" fill="#FFFFFF"/>
        <rect x="85" y="44" width="50" height="4.5" rx="2.25" fill="rgba(255,255,255,0.7)"/>
        <rect x="202" y="24" width="144" height="34" rx="11" fill="rgba(255,255,255,0.16)" stroke="rgba(255,255,255,0.3)"/>
        <circle cx="221" cy="41" r="6.5" fill="#F04491"/>
        <rect x="235" y="34" width="88" height="5.5" rx="2.75" fill="#FFFFFF"/>
        <rect x="235" y="44" width="62" height="4.5" rx="2.25" fill="rgba(255,255,255,0.7)"/>
    </svg>
    """
    return _svg_img(svg, 390, 185)


def _inject_register_css():
    """Keep the clean split-card design with full scrolling and working buttons."""

    st.markdown(
        """<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Plus+Jakarta+Sans:wght@600;700;800&display=swap');

html, body, .stApp, [data-testid="stAppViewContainer"], [data-testid="stMain"] {
    margin: 0 !important;
    padding: 0 !important;
    font-family: 'DM Sans', sans-serif !important;
    overflow-x: hidden !important;
    overflow-y: auto !important;
    height: auto !important;
    max-height: none !important;
    background:
        radial-gradient(circle at 10% 15%, rgba(113, 59, 219, 0.15), transparent 38%),
        radial-gradient(circle at 90% 85%, rgba(240, 68, 145, 0.13), transparent 40%),
        linear-gradient(135deg, #EEF5FF 0%, #F4EFFF 55%, #E4ECFF 100%) !important;
}

header[data-testid="stHeader"],
[data-testid="stToolbar"],
[data-testid="stDecoration"],
[data-testid="stStatusWidget"],
#MainMenu,
footer {
    display: none !important;
}

div[data-testid="InputInstructions"],
[data-testid="InputInstructions"] {
    display: none !important;
}

/* Full-screen page */
[data-testid="stMainBlockContainer"],
.block-container {
    max-width: 100% !important;
    width: 100% !important;
    min-height: 100vh !important;
    margin: 0 !important;
    padding: 0 !important;
    background: #FFFFFF !important;
    border: 0 !important;
    border-radius: 0 !important;
    overflow: visible !important;
    height: auto !important;
    max-height: none !important;
    box-shadow: none !important;
}

[data-testid="stMainBlockContainer"] > [data-testid="stVerticalBlock"] {
    gap: 0 !important;
    overflow: visible !important;
}

div[data-testid="stHorizontalBlock"] {
    gap: 0 !important;
    align-items: stretch !important;
    margin: 0 !important;
    overflow: visible !important;
}

/* Outer left white pane */
div[data-testid="stColumn"]:has(.dv-reg-left-anchor) {
    background: #FFFFFF !important;
    padding: 1.75rem 2.1rem !important;
    border-right: 1px solid #EAE2FA !important;
    overflow: visible !important;
    position: relative !important;
    z-index: 2 !important;
}

/* Outer right gradient pane */
div[data-testid="stColumn"]:has(.dv-reg-right-anchor) {
    position: relative !important;
    overflow: visible !important;
    background:
        radial-gradient(circle at 86% 16%, rgba(255, 255, 255, 0.22), transparent 42%),
        radial-gradient(circle at 16% 88%, rgba(24, 184, 166, 0.24), transparent 44%),
        linear-gradient(145deg, #F04491 0%, #713BDB 54%, #2B136B 100%) !important;
    padding: 2rem 2.1rem !important;
    display: flex !important;
    flex-direction: column !important;
    justify-content: center !important;
    z-index: 1 !important;
}

.dv-reg-left-anchor,
.dv-reg-right-anchor {
    display: none !important;
}

/* Brand */
.dv-reg-brand {
    display: flex;
    align-items: center;
    gap: 11px;
    margin-bottom: 14px;
}

.dv-reg-brand-text {
    font-family: 'Plus Jakarta Sans', sans-serif;
    font-size: 1.5rem;
    font-weight: 800;
    color: #17152F !important;
    letter-spacing: -0.03em;
}

.dv-reg-brand-text span {
    background: linear-gradient(100deg, #713BDB, #F04491);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
}

.dv-form-heading {
    font-family: 'Plus Jakarta Sans', sans-serif;
    font-size: 1.75rem;
    font-weight: 800;
    color: #17152F !important;
    letter-spacing: -0.03em;
    margin: 0 0 4px 0;
    line-height: 1.15;
}

.dv-form-heading span {
    color: #713BDB !important;
}

.dv-form-sub {
    font-size: 0.87rem;
    color: #716A86 !important;
    margin-bottom: 14px;
    line-height: 1.45;
}

/* Form box */
div[data-testid="stForm"] {
    background: #FAF8FF !important;
    border: 1.5px solid #E2D8F8 !important;
    border-top: 3.5px solid #713BDB !important;
    border-radius: 16px !important;
    padding: 1.1rem 1.25rem !important;
    box-shadow: 0 8px 24px rgba(55, 27, 130, 0.05) !important;
}

div[data-testid="stForm"] div[data-testid="stVerticalBlock"],
div[data-testid="stForm"] div[data-testid="stHorizontalBlock"],
div[data-testid="stForm"] div[data-testid="stColumn"],
div[data-testid="stForm"] div[data-testid="element-container"] {
    background: transparent !important;
    background-image: none !important;
}

div[data-testid="stForm"] div[data-testid="stVerticalBlock"] {
    gap: 0.5rem !important;
}

div[data-testid="stForm"] div[data-testid="stHorizontalBlock"] {
    column-gap: 1rem !important;
    margin: 0 !important;
}

/* Section headings */
.dv-sec-title {
    font-family: 'Plus Jakarta Sans', sans-serif;
    font-size: 0.76rem;
    font-weight: 800;
    letter-spacing: 0.08em;
    text-transform: uppercase;
    color: #5B21B6 !important;
    padding-left: 10px;
    padding-bottom: 5px;
    margin: 2px 0 8px 0;
    border-left: 3.5px solid #F04491;
    border-bottom: 1px solid #E6DDFB;
}

.dv-sec-title-teal {
    border-left-color: #18B8A6;
}

.dv-sec-title-gap {
    margin-top: 10px;
}

/* Labels */
.stTextInput label,
.stSelectbox label,
div[data-testid="stWidgetLabel"],
div[data-testid="stWidgetLabel"] p {
    color: #29213F !important;
    font-weight: 700 !important;
    font-size: 0.84rem !important;
    background: transparent !important;
}

/* Text inputs */
html body .stApp div[data-testid="stTextInput"] div[data-baseweb="input"],
html body .stApp div[data-testid="stTextInput"] div[data-baseweb="base-input"],
html body .stApp div[data-testid="stTextInput"] input {
    background: #FFFFFF !important;
    background-color: #FFFFFF !important;
    background-image: none !important;
    color: #17152F !important;
    -webkit-text-fill-color: #17152F !important;
}

html body .stApp div[data-testid="stTextInput"] div[data-baseweb="input"] {
    border: 1.5px solid #DDD4F2 !important;
    border-radius: 10px !important;
    min-height: 42px !important;
    overflow: hidden !important;
    box-shadow: none !important;
}

html body .stApp div[data-testid="stTextInput"] input {
    font-family: 'DM Sans', sans-serif !important;
    font-size: 0.9rem !important;
    caret-color: #713BDB !important;
}

html body .stApp div[data-testid="stTextInput"] input:-webkit-autofill,
html body .stApp div[data-testid="stTextInput"] input:-webkit-autofill:hover,
html body .stApp div[data-testid="stTextInput"] input:-webkit-autofill:focus,
html body .stApp div[data-testid="stTextInput"] input:-webkit-autofill:active {
    -webkit-box-shadow: 0 0 0 1000px #FFFFFF inset !important;
    box-shadow: 0 0 0 1000px #FFFFFF inset !important;
    -webkit-text-fill-color: #17152F !important;
    background-color: #FFFFFF !important;
    transition: background-color 9999s ease-in-out 0s !important;
}

html body .stApp div[data-testid="stTextInput"] input::placeholder {
    color: #9A91AE !important;
    -webkit-text-fill-color: #9A91AE !important;
    opacity: 1 !important;
}

html body .stApp div[data-testid="stTextInput"] div[data-baseweb="input"]:focus-within {
    border-color: #713BDB !important;
    box-shadow: 0 0 0 3px rgba(113, 59, 219, 0.12) !important;
}

/* Password icon fix */
.stTextInput input::-ms-reveal,
.stTextInput input::-ms-clear {
    display: none !important;
}

.stTextInput input::-webkit-credentials-auto-fill-button {
    display: none !important;
}

html body .stApp div[data-testid="stTextInput"] button {
    display: flex !important;
    align-items: center !important;
    justify-content: center !important;
    background: #FFFFFF !important;
    color: #713BDB !important;
    border: none !important;
    box-shadow: none !important;
}

html body .stApp div[data-testid="stTextInput"] button svg,
html body .stApp div[data-testid="stTextInput"] button svg path,
html body .stApp div[data-testid="stTextInput"] button svg circle,
html body .stApp div[data-testid="stTextInput"] button svg line {
    stroke: #713BDB !important;
}

/* Selectbox dropdowns */
html body .stApp div[data-testid="stSelectbox"] > div,
html body .stApp div[data-testid="stSelectbox"] div[data-baseweb="select"],
html body .stApp div[data-testid="stSelectbox"] div[data-baseweb="select"] > div,
html body .stApp div[data-testid="stSelectbox"] div[data-baseweb="select"] span,
html body .stApp div[data-testid="stSelectbox"] div[data-baseweb="select"] input {
    background: #FFFFFF !important;
    background-color: #FFFFFF !important;
    color: #17152F !important;
    -webkit-text-fill-color: #17152F !important;
}

html body .stApp div[data-testid="stSelectbox"] div[data-baseweb="select"] > div {
    border: 1.5px solid #DDD4F2 !important;
    border-radius: 10px !important;
    min-height: 42px !important;
    box-shadow: none !important;
}

html body .stApp div[data-testid="stSelectbox"] div[data-baseweb="select"] > div:hover,
html body .stApp div[data-testid="stSelectbox"] div[data-baseweb="select"] > div:focus-within {
    border-color: #713BDB !important;
    box-shadow: 0 0 0 3px rgba(113, 59, 219, 0.12) !important;
}

html body .stApp div[data-testid="stSelectbox"] svg {
    fill: none !important;
    stroke: #5B21B6 !important;
    color: #5B21B6 !important;
    stroke-width: 2px !important;
}

html body div[data-baseweb="popover"],
html body div[data-baseweb="popover"] > div,
html body div[data-baseweb="popover"] ul,
html body div[data-baseweb="popover"] li,
html body div[role="listbox"],
html body div[role="option"] {
    background: #FFFFFF !important;
    color: #17152F !important;
    -webkit-text-fill-color: #17152F !important;
}

html body div[data-baseweb="popover"] li:hover,
html body div[role="option"]:hover {
    background: #F3EFFD !important;
    color: #5B21B6 !important;
    -webkit-text-fill-color: #5B21B6 !important;
}

/* Primary Create Account button */
div.stFormSubmitButton > button,
button[data-testid="stBaseButton-primaryFormSubmit"] {
    display: flex !important;
    align-items: center !important;
    justify-content: center !important;
    min-height: 44px !important;
    width: 100% !important;
    margin-top: 6px !important;
    font-family: 'Plus Jakarta Sans', sans-serif !important;
    font-size: 0.94rem !important;
    font-weight: 800 !important;
    border-radius: 11px !important;
    background: linear-gradient(95deg, #713BDB 0%, #F04491 100%) !important;
    color: #FFFFFF !important;
    -webkit-text-fill-color: #FFFFFF !important;
    border: none !important;
    box-shadow: 0 8px 20px rgba(113, 59, 219, 0.24) !important;
    cursor: pointer !important;
    pointer-events: auto !important;
}

/* Secondary Sign In button */
div[data-testid="stButton"],
div[data-testid="stButton"] > button,
button[data-testid="stBaseButton-secondary"] {
    display: flex !important;
    align-items: center !important;
    justify-content: center !important;
    min-height: 44px !important;
    width: 100% !important;
    font-family: 'Plus Jakarta Sans', sans-serif !important;
    font-size: 0.9rem !important;
    font-weight: 800 !important;
    border-radius: 11px !important;
    background: #F5F0FF !important;
    color: #4C1D95 !important;
    -webkit-text-fill-color: #4C1D95 !important;
    border: 1.5px solid #B794F4 !important;
    cursor: pointer !important;
    pointer-events: auto !important;
    position: relative !important;
    z-index: 20 !important;
}

div[data-testid="stButton"] > button p,
button[data-testid="stBaseButton-secondary"] p {
    color: #4C1D95 !important;
    -webkit-text-fill-color: #4C1D95 !important;
    font-weight: 800 !important;
    margin: 0 !important;
}

div[data-testid="stButton"] > button:hover {
    background: #EBE2FF !important;
    border-color: #713BDB !important;
}

/* Right panel showcase */
.dv-reg-right-box {
    display: flex;
    flex-direction: column;
    align-items: center;
    text-align: center;
}

.dv-reg-hero-title {
    font-family: 'Plus Jakarta Sans', sans-serif;
    font-size: clamp(1.5rem, 2.1vw, 1.95rem);
    font-weight: 800;
    line-height: 1.18;
    letter-spacing: -0.03em;
    color: #FFFFFF !important;
    margin: 0.75rem 0 0.45rem 0;
}

.dv-reg-hero-sub {
    font-size: 0.88rem;
    line-height: 1.55;
    color: rgba(255, 255, 255, 0.9) !important;
    max-width: 420px;
    margin-bottom: 0.95rem;
}

.dv-steps-list {
    display: flex;
    flex-direction: column;
    gap: 9px;
    width: 100%;
    max-width: 430px;
    text-align: left;
    margin-top: 0.95rem;
}

.dv-step-card {
    background: rgba(255, 255, 255, 0.14);
    backdrop-filter: blur(10px);
    border: 1px solid rgba(255, 255, 255, 0.25);
    border-left: 3.5px solid #18B8A6;
    border-radius: 12px;
    padding: 10px 13px;
    display: flex;
    align-items: center;
    gap: 11px;
}

.dv-step-badge {
    font-size: 0.75rem;
    font-weight: 800;
    color: #17152F !important;
    background: #99F6E4;
    border-radius: 7px;
    padding: 4px 8px;
    flex-shrink: 0;
}

.dv-step-title {
    font-size: 0.88rem;
    font-weight: 800;
    color: #FFFFFF !important;
    margin-bottom: 2px;
}

.dv-step-desc {
    font-size: 0.8rem;
    color: rgba(255, 255, 255, 0.88) !important;
    line-height: 1.35;
}

/* Footer */
.dv-connected-footer {
    width: 100%;
    min-height: 44px;
    background: #FAF8FF;
    border-top: 1px solid #E5DDF8;
    border-bottom-left-radius: 25px;
    border-bottom-right-radius: 25px;
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 9px;
    padding: 8px 16px;
    font-size: 0.82rem;
    font-weight: 600;
    color: #716A86 !important;
}

.dv-connected-footer strong {
    color: #5B21B6 !important;
    font-weight: 800;
}

.dv-connected-footer .dv-sep {
    color: #713BDB !important;
    font-weight: 800;
}

@media (min-width: 861px) {
    div[data-testid="stHorizontalBlock"]:has(> [data-testid="stColumn"] .dv-reg-right-anchor) {
        min-height: calc(100vh - 56px);
    }

    div[data-testid="stColumn"]:has(.dv-reg-left-anchor) {
        display: flex !important;
        flex-direction: column !important;
        justify-content: center !important;
    }

    div[data-testid="stColumn"]:has(.dv-reg-left-anchor) > div {
        flex: none !important;
        width: 100% !important;
        height: auto !important;
        max-width: 820px !important;
        margin-inline: auto !important;
    }

    div[data-testid="stColumn"]:has(.dv-reg-right-anchor) > div {
        flex: none !important;
        width: 100% !important;
        height: auto !important;
        max-width: 640px !important;
        margin-inline: auto !important;
    }
}

@media (max-width: 860px) {
    div[data-testid="stHorizontalBlock"] {
        flex-direction: column !important;
    }

    div[data-testid="stColumn"]:has(.dv-reg-left-anchor),
    div[data-testid="stColumn"]:has(.dv-reg-right-anchor) {
        width: 100% !important;
        padding: 1.35rem 1.2rem !important;
        border-right: none !important;
        border-radius: 0 !important;
    }
}
</style>""",
        unsafe_allow_html=True,
    )


def _render_right_showcase():
    right_html = (
        '<div class="dv-reg-right-box">'
        f"{_datavision_logo(46)}"
        '<div class="dv-reg-hero-title">Welcome to DataVision AI</div>'
        '<div class="dv-reg-hero-sub">'
        "Launch your retail intelligence hub to track sales, understand customers, and forecast demand."
        "</div>"
        f"{_showcase_graphic()}"
        '<div class="dv-steps-list">'
        '<div class="dv-step-card">'
        '<div class="dv-step-badge">01</div>'
        "<div>"
        '<div class="dv-step-title">Set up your account</div>'
        '<div class="dv-step-desc">Create private login details for your business workspace.</div>'
        "</div></div>"
        '<div class="dv-step-card">'
        '<div class="dv-step-badge">02</div>'
        "<div>"
        '<div class="dv-step-title">Tell us about your store</div>'
        '<div class="dv-step-desc">Choose your business type, product range, and main goal.</div>'
        "</div></div>"
        '<div class="dv-step-card">'
        '<div class="dv-step-badge">03</div>'
        "<div>"
        '<div class="dv-step-title">Explore your business</div>'
        '<div class="dv-step-desc">Upload sales sheets or explore retail insights right away.</div>'
        "</div></div>"
        "</div></div>"
    )
    st.html(right_html)


def _is_valid_email(email: str) -> bool:
    return bool(
        re.match(
            r"^[^@\s]+@[^@\s]+\.[^@\s]+$",
            email.strip(),
        )
    )


def _on_sign_in_click():
    """Navigate back to the Login view cleanly."""

    st.session_state["page"] = "Login"
    st.session_state["current_page"] = "Login"
    st.session_state["auth_view"] = "Login"


def show_register_page():
    init_auth_state()
    _inject_register_css()

    col_left, col_right = st.columns([1.25, 0.95])

    with col_left:
        st.html('<div class="dv-reg-left-anchor"></div>')

        st.html(
            f'<div class="dv-reg-brand">'
            f"{_datavision_logo(40)}"
            '<span class="dv-reg-brand-text">DataVision <span>AI</span></span>'
            "</div>"
            '<div class="dv-form-heading">Create <span>Account</span></div>'
            '<div class="dv-form-sub">Set up your login details and tell us a little about your business.</div>'
        )

        with st.form("register_form"):
            st.html('<div class="dv-sec-title">Personal Information</div>')

            c1, c2 = st.columns(2)
            with c1:
                full_name = st.text_input(
                    "Full Name *",
                    placeholder="e.g., Hareem Rafiq",
                )
            with c2:
                email = st.text_input(
                    "Email Address *",
                    placeholder="name@company.com",
                )

            p1, p2 = st.columns(2)
            with p1:
                password = st.text_input(
                    "Password *",
                    type="password",
                    placeholder="At least 6 characters",
                    key="register_password",
                )
            with p2:
                confirm_password = st.text_input(
                    "Confirm Password *",
                    type="password",
                    placeholder="Re-enter password",
                    key="register_confirm_password",
                )

            st.html(
                '<div class="dv-sec-title dv-sec-title-teal dv-sec-title-gap">Business Profile</div>'
            )

            b1, b2 = st.columns(2)
            with b1:
                business_name = st.text_input(
                    "Business Name *",
                    placeholder="e.g., Urban Mart",
                )
            with b2:
                business_type = st.selectbox(
                    "Business Type *",
                    BUSINESS_TYPES,
                )

            other_business_type = ""
            if business_type == "Other":
                other_business_type = st.text_input(
                    "If Other, specify your business type",
                    placeholder="e.g., Pharmacy, Restaurant, Salon",
                )

            i1, i2 = st.columns(2)
            with i1:
                industry = st.selectbox(
                    "Industry *",
                    INDUSTRIES,
                )
            with i2:
                business_size = st.selectbox(
                    "Business Size *",
                    BUSINESS_SIZES,
                )

            g1, g2 = st.columns(2)
            with g1:
                country = st.text_input(
                    "Country *",
                    placeholder="e.g., Pakistan",
                )
            with g2:
                product_range = st.selectbox(
                    "Product Range *",
                    PRODUCT_RANGES,
                )

            business_goal = st.selectbox(
                "Main Business Goal *",
                BUSINESS_GOALS,
            )

            submitted = st.form_submit_button(
                "Create Account",
                width="stretch",
                type="primary",
            )

        if submitted:
            resolved_business_type = (
                other_business_type.strip()
                if business_type == "Other" and other_business_type.strip()
                else business_type
            )

            errors = []

            if not full_name.strip():
                errors.append("Full name is required.")

            if not email.strip() or not _is_valid_email(email):
                errors.append("Please enter a valid email address.")

            if len(password) < 6:
                errors.append("Password must be at least 6 characters long.")

            if password != confirm_password:
                errors.append("Password and Confirm Password do not match.")

            if not business_name.strip():
                errors.append("Business name is required.")

            if not country.strip():
                errors.append("Country is required.")

            if errors:
                for error in errors:
                    st.error(error)
            else:
                with st.spinner("Creating your workspace..."):
                    result = register_user(
                        full_name=full_name.strip(),
                        email=email.strip().lower(),
                        password=password,
                        business_name=business_name.strip(),
                        business_type=resolved_business_type,
                        industry=industry,
                        business_size=business_size,
                        country=country.strip(),
                        product_range=product_range,
                        business_goal=business_goal,
                    )

                if result.get("success"):
                    st.success(
                        result.get(
                            "message",
                            "Registration successful!",
                        )
                    )
                else:
                    st.error(
                        result.get(
                            "message",
                            "Registration failed.",
                        )
                    )

        st.html("<div style='height: 8px;'></div>")

        st.button(
            "Already have an account? Sign In",
            key="back_to_login_btn",
            width="stretch",
            on_click=_on_sign_in_click,
        )

    with col_right:
        st.html('<div class="dv-reg-right-anchor"></div>')
        _render_right_showcase()

    st.html(
        f'<div class="dv-connected-footer">'
        f"{_datavision_logo(20)}"
        "<span>© 2026 DataVision AI</span>"
        '<span class="dv-sep">•</span>'
        f"{_creators_logo()}"
        "<span>Developed by <strong>Hareem &amp; Eshaal</strong></span>"
        "</div>"
    )


if __name__ == "__main__":
    st.set_page_config(
        page_title="DataVision AI | Create Account",
        layout="wide",
    )

    show_register_page()
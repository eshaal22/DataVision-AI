import base64
import logging

import streamlit as st
from backend.authentication import (
    complete_password_reset,
    init_auth_state,
    login_user,
    request_password_reset,
)


def _svg_img(svg_code: str, width: int, height: int) -> str:
    b64 = base64.b64encode(svg_code.strip().encode("utf-8")).decode("utf-8")
    return (
        f'<img src="data:image/svg+xml;base64,{b64}" '
        f'width="{width}" height="{height}" '
        f'style="display:block;flex-shrink:0;" alt="" />'
    )


def _datavision_logo(size: int = 42) -> str:
    svg = """
    <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 48 48" fill="none">
        <defs>
            <linearGradient id="dvBg" x1="2" y1="2" x2="46" y2="46" gradientUnits="userSpaceOnUse">
                <stop offset="0%" stop-color="#24113D"/>
                <stop offset="52%" stop-color="#713BDB"/>
                <stop offset="100%" stop-color="#F04491"/>
            </linearGradient>
            <linearGradient id="dvLine" x1="11" y1="28" x2="36" y2="12" gradientUnits="userSpaceOnUse">
                <stop offset="0%" stop-color="#42D8C5"/>
                <stop offset="100%" stop-color="#FFAD42"/>
            </linearGradient>
        </defs>
        <rect x="2" y="2" width="44" height="44" rx="13" fill="url(#dvBg)"/>
        <rect x="2.8" y="2.8" width="42.4" height="42.4" rx="12.2" stroke="rgba(255,255,255,0.3)" stroke-width="1.3"/>
        <path d="M9.5 19.5C13.6 13.4 18.7 10.8 24 10.8C29.3 10.8 34.4 13.4 38.5 19.5"
              stroke="rgba(255,255,255,0.42)" stroke-width="1.8" stroke-linecap="round"/>
        <rect x="12" y="26" width="5" height="11" rx="2.5" fill="#FFFFFF"/>
        <rect x="21.5" y="20.5" width="5" height="16.5" rx="2.5" fill="#42D8C5"/>
        <rect x="31" y="15.5" width="5" height="21.5" rx="2.5" fill="#FFAD42"/>
        <path d="M14.5 23.5L24 18L33.5 13" stroke="url(#dvLine)" stroke-width="2" stroke-linecap="round"/>
        <circle cx="14.5" cy="23.5" r="2.2" fill="#FFFFFF"/>
        <circle cx="24" cy="18" r="2.2" fill="#42D8C5"/>
        <circle cx="33.5" cy="13" r="2.4" fill="#FFAD42"/>
        <path d="M36.5 6.8L37.3 9L39.5 9.8L37.3 10.6L36.5 12.8L35.7 10.6L33.5 9.8L35.7 9L36.5 6.8Z" fill="#FFFFFF"/>
    </svg>
    """
    return _svg_img(svg, size, size)


def _box_logo(kind: str) -> str:
    if kind == "mission":
        svg = """
        <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 28 28" fill="none">
            <rect width="28" height="28" rx="8" fill="rgba(24,184,166,0.32)" stroke="#99F6E4" stroke-width="1.2"/>
            <circle cx="14" cy="14" r="6.5" stroke="#FFFFFF" stroke-width="1.8"/>
            <circle cx="14" cy="14" r="2.4" fill="#99F6E4"/>
        </svg>
        """
    elif kind == "serves":
        svg = """
        <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 28 28" fill="none">
            <rect width="28" height="28" rx="8" fill="rgba(240,68,145,0.32)" stroke="#FBCFE8" stroke-width="1.2"/>
            <path d="M8 12.5L9.5 8.5H18.5L20 12.5C20 13.9 18.9 15 17.5 15C16.1 15 15 13.9 15 12.5C15 13.9 13.9 15 12.5 15C11.1 15 10 13.9 10 12.5C10 13.9 8.9 15 7.5 15"
                  stroke="#FFFFFF" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/>
            <path d="M9.5 15V20H18.5V15" stroke="#FBCFE8" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/>
        </svg>
        """
    elif kind == "insights":
        svg = """
        <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 28 28" fill="none">
            <rect width="28" height="28" rx="8" fill="rgba(255,173,66,0.32)" stroke="#FDE68A" stroke-width="1.2"/>
            <rect x="7.5" y="15" width="2.8" height="5.5" rx="1.4" fill="#FFFFFF"/>
            <rect x="12.6" y="11.5" width="2.8" height="9" rx="1.4" fill="#FDE68A"/>
            <rect x="17.7" y="8" width="2.8" height="12.5" rx="1.4" fill="#FFFFFF"/>
        </svg>
        """
    else:
        svg = """
        <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 28 28" fill="none">
            <rect width="28" height="28" rx="8" fill="rgba(167,139,250,0.34)" stroke="#DDD6FE" stroke-width="1.2"/>
            <path d="M14 7.5L19.5 9.8V14.2C19.5 17.5 17.2 20.1 14 21C10.8 20.1 8.5 17.5 8.5 14.2V9.8L14 7.5Z"
                  stroke="#FFFFFF" stroke-width="1.7" stroke-linejoin="round"/>
            <path d="M11.8 14.2L13.3 15.7L16.4 12.6"
                  stroke="#99F6E4" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"/>
        </svg>
        """
    return _svg_img(svg, 26, 26)


def _creators_logo() -> str:
    svg = """
    <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none">
        <circle cx="9" cy="8.5" r="3" fill="#713BDB"/>
        <path d="M4 18.5C4 15.8 6.2 14 9 14C11.8 14 14 15.8 14 18.5" stroke="#713BDB" stroke-width="1.8" stroke-linecap="round"/>
        <circle cx="16.5" cy="9.5" r="2.5" fill="#F04491"/>
        <path d="M13.5 18.5C13.8 16.5 15.1 15.2 16.8 15.2C18.6 15.2 20 16.6 20 18.5" stroke="#F04491" stroke-width="1.8" stroke-linecap="round"/>
    </svg>
    """
    return _svg_img(svg, 20, 20)


def _inject_login_css() -> None:
    st.html(
        """
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Plus+Jakarta+Sans:wght@600;700;800&display=swap');

:root {
    --navy: #17152F;
    --purple: #713BDB;
    --deep-purple: #371B82;
    --pink: #F04491;
    --teal: #18B8A6;
    --orange: #FFAD42;
}

html, body, .stApp, [data-testid="stAppViewContainer"], [data-testid="stMain"] {
    margin: 0 !important;
    padding: 0 !important;
    font-family: 'DM Sans', sans-serif !important;
    background:
        radial-gradient(circle at 12% 14%, rgba(113, 59, 219, 0.16), transparent 36%),
        radial-gradient(circle at 88% 86%, rgba(240, 68, 145, 0.14), transparent 38%),
        radial-gradient(circle at 50% 50%, rgba(24, 184, 166, 0.06), transparent 55%),
        #F2EEFD !important;
}

header[data-testid="stHeader"],
[data-testid="stToolbar"],
[data-testid="stDecoration"],
[data-testid="stStatusWidget"],
#MainMenu,
footer {
    display: none !important;
}

/* Centered floating card container */
[data-testid="stMainBlockContainer"],
.block-container {
    max-width: 1040px !important;
    flex: none !important; /* grow with the content instead of cutting it off */
    width: calc(100% - 32px) !important;
    margin: 28px auto !important;
    padding: 0 !important;
    background: #FFFFFF !important;
    border: 1.5px solid #D9CEF7 !important;
    border-radius: 28px !important;
    overflow: hidden !important;
    box-shadow:
        0 26px 65px rgba(27, 17, 62, 0.15),
        0 4px 16px rgba(113, 59, 219, 0.08) !important;
}

[data-testid="stMainBlockContainer"] > [data-testid="stVerticalBlock"] {
    gap: 0 !important;
}

div[data-testid="stHorizontalBlock"] {
    gap: 0 !important;
    align-items: stretch !important;
}

/* Left form pane */
div[data-testid="stColumn"]:has(.dv-left-anchor) {
    background:
        radial-gradient(circle at 0% 0%, rgba(113, 59, 219, 0.05), transparent 45%),
        #FFFFFF !important;
    padding: 2.35rem 2.3rem !important;
    border-right: 1px solid #ECE5FC !important;
}

div[data-testid="stColumn"]:has(.dv-left-anchor) > div,
div[data-testid="stColumn"]:has(.dv-left-anchor) [data-testid="stVerticalBlock"] {
    display: flex !important;
    flex-direction: column !important;
    gap: 0.35rem !important;
    opacity: 1 !important;
    visibility: visible !important;
}

/* Right showcase pane */
div[data-testid="stColumn"]:has(.dv-right-anchor) {
    position: relative !important;
    overflow: hidden !important;
    background:
        radial-gradient(circle at 88% 14%, rgba(255, 255, 255, 0.20), transparent 40%),
        radial-gradient(circle at 12% 90%, rgba(24, 184, 166, 0.25), transparent 42%),
        linear-gradient(145deg, #F04491 0%, #713BDB 56%, #2F1572 100%) !important;
    padding: 2.35rem 2.2rem !important;
    display: flex !important;
    flex-direction: column !important;
    justify-content: center !important;
}

div[data-testid="stColumn"]:has(.dv-right-anchor)::before {
    content: "";
    position: absolute;
    top: -45px;
    right: -45px;
    width: 170px;
    height: 170px;
    border-radius: 50%;
    background: rgba(255, 255, 255, 0.09);
    pointer-events: none;
}

div[data-testid="stColumn"]:has(.dv-right-anchor)::after {
    content: "";
    position: absolute;
    bottom: -55px;
    left: -35px;
    width: 150px;
    height: 150px;
    border-radius: 50%;
    background: rgba(24, 184, 166, 0.14);
    pointer-events: none;
}

.dv-left-anchor,
.dv-right-anchor {
    display: none !important;
}

/* Brand header */
.dv-ref-brand {
    display: flex;
    align-items: center;
    gap: 12px;
    margin-bottom: 12px;
}

.dv-ref-brand-text {
    font-family: 'Plus Jakarta Sans', sans-serif;
    font-size: 1.65rem;
    font-weight: 800;
    color: #17152F !important;
    letter-spacing: -0.03em;
}

.dv-ref-brand-text span {
    background: linear-gradient(100deg, #713BDB, #F04491);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
}

.dv-motto-pill {
    display: inline-flex;
    align-items: center;
    gap: 6px;
    width: fit-content;
    padding: 5px 12px;
    border-radius: 999px;
    background: #F5F0FF;
    border: 1px solid #DFD4FA;
    color: #5B21B6 !important;
    font-size: 0.7rem;
    font-weight: 800;
    letter-spacing: 0.06em;
    text-transform: uppercase;
    margin-bottom: 12px;
}

.dv-ref-title {
    font-family: 'Plus Jakarta Sans', sans-serif;
    font-size: 2rem;
    font-weight: 800;
    line-height: 1.15;
    letter-spacing: -0.04em;
    color: #17152F !important;
    margin-bottom: 6px;
}

.dv-ref-subtitle {
    color: #716A86 !important;
    font-size: 0.9rem;
    line-height: 1.55;
    margin-bottom: 1rem;
}

/* Form card */
div[data-testid="stForm"] {
    background: #FAF8FF !important;
    border: 1px solid #E3DAF8 !important;
    border-top: 3.5px solid #713BDB !important;
    border-radius: 18px !important;
    padding: 1.15rem 1.2rem 1rem !important;
    box-shadow: 0 10px 28px rgba(55, 27, 130, 0.06) !important;
}

.stTextInput label,
div[data-testid="stWidgetLabel"] p {
    color: #29213F !important;
    font-size: 0.85rem !important;
    font-weight: 700 !important;
}

.stTextInput [data-baseweb="input"],
.stTextInput [data-testid="stTextInputRootElement"] {
    min-height: 44px !important;
    background: #FFFFFF !important;
    border: 1.5px solid #DDD4F2 !important;
    border-radius: 11px !important;
    box-shadow: none !important;
}

.stTextInput [data-baseweb="input"]:focus-within {
    border: 1.5px solid #713BDB !important;
    box-shadow: 0 0 0 3.5px rgba(113, 59, 219, 0.12) !important;
}

.stTextInput input {
    background: #FFFFFF !important;
    color: #17152F !important;
    -webkit-text-fill-color: #17152F !important;
    caret-color: #713BDB !important;
    font-size: 0.9rem !important;
    font-weight: 500 !important;
}

.stTextInput input::placeholder {
    color: #A19AAF !important;
    -webkit-text-fill-color: #A19AAF !important;
}

.stTextInput button,
.stTextInput button:hover {
    background: #FFFFFF !important;
    color: #713BDB !important;
    border: none !important;
    box-shadow: none !important;
}

.stTextInput button svg,
.stTextInput button svg path {
    stroke: #713BDB !important;
}

.stTextInput [data-testid="InputInstructions"] {
    display: none !important;
}

.dv-helper-note {
    color: #8A829D !important;
    font-size: 0.74rem;
    margin-top: -4px;
    margin-bottom: 8px;
}

/* Primary Sign In submit button */
div.stFormSubmitButton > button,
button[data-testid="stBaseButton-primaryFormSubmit"] {
    display: flex !important;
    align-items: center !important;
    justify-content: center !important;
    visibility: visible !important;
    opacity: 1 !important;
    min-height: 44px !important;
    width: 100% !important;
    border: none !important;
    border-radius: 11px !important;
    background: linear-gradient(100deg, #713BDB 0%, #F04491 100%) !important;
    color: #FFFFFF !important;
    -webkit-text-fill-color: #FFFFFF !important;
    font-family: 'Plus Jakarta Sans', sans-serif !important;
    font-weight: 800 !important;
    font-size: 0.92rem !important;
    box-shadow: 0 8px 20px rgba(113, 59, 219, 0.25) !important;
    transition: transform 0.2s ease, box-shadow 0.2s ease !important;
}

div.stFormSubmitButton > button:hover {
    transform: translateY(-2px);
    box-shadow: 0 12px 26px rgba(240, 68, 145, 0.30) !important;
}

/* Visible Create Account button */
div[data-testid="stButton"],
div[data-testid="stButton"] > button,
button[data-testid="stBaseButton-secondary"] {
    display: flex !important;
    align-items: center !important;
    justify-content: center !important;
    visibility: visible !important;
    opacity: 1 !important;
    min-height: 44px !important;
    width: 100% !important;
    background: #F5F0FF !important;
    color: #4C1D95 !important;
    -webkit-text-fill-color: #4C1D95 !important;
    border: 1.5px solid #B794F4 !important;
    border-radius: 11px !important;
    font-family: 'Plus Jakarta Sans', sans-serif !important;
    font-weight: 800 !important;
    font-size: 0.9rem !important;
    transition: all 0.2s ease !important;
}

div[data-testid="stButton"] > button p,
button[data-testid="stBaseButton-secondary"] p {
    color: #4C1D95 !important;
    -webkit-text-fill-color: #4C1D95 !important;
    font-weight: 800 !important;
}

div[data-testid="stButton"] > button:hover,
button[data-testid="stBaseButton-secondary"]:hover {
    background: #EBE2FF !important;
    border-color: #713BDB !important;
    transform: translateY(-1px);
}

/* Forgot password */
.st-key-dv_forgot [data-testid="stExpander"],
.st-key-dv_forgot [data-testid="stExpander"] details {
    background: transparent !important;
    border: none !important;
    box-shadow: none !important;
}

.st-key-dv_forgot summary {
    width: fit-content !important;
    border: none !important;
    padding: 6px 2px !important;
    background: transparent !important;
}

.st-key-dv_forgot summary p {
    color: #713BDB !important;
    font-size: 0.85rem !important;
    font-weight: 700 !important;
}

.st-key-dv_forgot summary:hover p {
    text-decoration: underline;
}

.st-key-dv_forgot summary svg,
.st-key-dv_forgot summary [data-testid="stIconMaterial"] {
    color: #713BDB !important;
}

.st-key-dv_forgot [data-testid="stExpanderDetails"] {
    border: none !important;
    padding: 4px 0 8px !important;
}

.st-key-dv_forgot div[data-testid="stForm"] {
    border-top-width: 1px !important;
    border-top-color: #E3DAF8 !important;
    box-shadow: none !important;
}

.st-key-dv_forgot .dv-helper-note {
    color: #716A86 !important;
    font-size: 0.82rem;
    line-height: 1.5;
    margin: 0 0 4px;
}

.st-key-dv_forgot div.stFormSubmitButton > button {
    margin-top: 6px;
    background: #F5F0FF !important;
    border: 1.5px solid #B794F4 !important;
    box-shadow: none !important;
}

.st-key-dv_forgot div.stFormSubmitButton > button p {
    color: #4C1D95 !important;
    -webkit-text-fill-color: #4C1D95 !important;
    font-weight: 800 !important;
}

.st-key-dv_forgot div.stFormSubmitButton > button:hover {
    background: #EBE2FF !important;
    border-color: #713BDB !important;
}

.st-key-dv_forgot [data-testid="stAlert"] p {
    color: #17152F !important;
    font-size: 0.86rem;
}

/* Right showcase */
.dv-hero-eyebrow {
    display: inline-flex;
    width: fit-content;
    align-items: center;
    gap: 8px;
    background: rgba(255, 255, 255, 0.16);
    border: 1px solid rgba(255, 255, 255, 0.30);
    color: #FFFFFF !important;
    padding: 6px 13px;
    border-radius: 999px;
    font-size: 0.72rem;
    font-weight: 800;
    letter-spacing: 0.08em;
    margin-bottom: 0.9rem;
}

.dv-hero-big {
    font-family: 'Plus Jakarta Sans', sans-serif;
    font-size: clamp(1.65rem, 2.5vw, 2.2rem);
    font-weight: 800;
    line-height: 1.18;
    letter-spacing: -0.03em;
    color: #FFFFFF !important;
    margin-bottom: 0.55rem;
}

.dv-motto-banner {
    color: #99F6E4 !important;
    font-family: 'Plus Jakarta Sans', sans-serif;
    font-size: 0.92rem;
    font-weight: 800;
    margin-bottom: 0.6rem;
}

.dv-hero-sub {
    color: rgba(255, 255, 255, 0.89) !important;
    font-size: 0.86rem;
    line-height: 1.62;
    margin-bottom: 1.25rem;
}

/* 4 feature boxes with logos */
.dv-company-details-grid {
    display: grid;
    grid-template-columns: repeat(2, minmax(0, 1fr));
    gap: 11px;
    position: relative;
    z-index: 1;
}

.dv-detail-card {
    background: rgba(255, 255, 255, 0.13);
    backdrop-filter: blur(12px);
    border: 1px solid rgba(255, 255, 255, 0.25);
    border-top: 3px solid #18B8A6;
    border-radius: 15px;
    padding: 13px 14px;
    box-shadow: 0 10px 24px rgba(18, 9, 46, 0.16);
    transition: transform 0.22s ease, background 0.22s ease;
}

.dv-detail-card:hover {
    transform: translateY(-3px);
    background: rgba(255, 255, 255, 0.20);
}

.dv-detail-top {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 8px;
    margin-bottom: 8px;
}

.dv-detail-badge {
    display: flex;
    align-items: center;
    gap: 8px;
}

.dv-detail-kicker {
    color: #FFFFFF !important;
    font-size: 0.72rem;
    font-weight: 800;
    text-transform: uppercase;
    letter-spacing: 0.06em;
}

.dv-detail-pill {
    color: #FFFFFF !important;
    font-size: 0.62rem;
    font-weight: 800;
    background: rgba(255, 255, 255, 0.16);
    border: 1px solid rgba(255, 255, 255, 0.26);
    padding: 3px 8px;
    border-radius: 999px;
    letter-spacing: 0.05em;
}

.dv-detail-text {
    color: rgba(255, 255, 255, 0.92) !important;
    font-size: 0.8rem;
    line-height: 1.45;
    font-weight: 500;
}

/* Footer inside card */
.dv-connected-footer {
    min-height: 46px;
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 9px;
    background: #FAF8FF;
    border-top: 1px solid #E5DDF8;
    color: #716A86 !important;
    font-size: 0.8rem;
    padding: 9px 14px;
    text-align: center;
}

.dv-connected-footer strong {
    color: #5B21B6 !important;
}

.dv-connected-footer .dv-sep {
    color: #713BDB !important;
}

@media (max-width: 860px) {
    [data-testid="stMainBlockContainer"],
    .block-container {
        margin: 16px auto !important;
        border-radius: 20px !important;
    }

    div[data-testid="stHorizontalBlock"] {
        flex-direction: column !important;
    }

    div[data-testid="stColumn"]:has(.dv-left-anchor),
    div[data-testid="stColumn"]:has(.dv-right-anchor) {
        width: 100% !important;
        padding: 1.8rem 1.4rem !important;
        border-right: none !important;
    }
}

@media (max-width: 520px) {
    .dv-company-details-grid {
        grid-template-columns: 1fr;
    }
}
</style>
        """
    )


def _render_right_showcase() -> None:
    right_html = f"""
    <div class="dv-hero-eyebrow">{_datavision_logo(20)} DATAVISION AI</div>
    <div class="dv-hero-big">Turn your retail data into smarter decisions.</div>
    <div class="dv-motto-banner">Smarter Data, Sharper Decisions.</div>
    <div class="dv-hero-sub">
        A focused workspace for retail stores, supermarkets, wholesalers,
        and online sellers to track sales, spot trends, and forecast demand.
    </div>
    <div class="dv-company-details-grid">
        <div class="dv-detail-card" style="border-top-color:#18B8A6;">
            <div class="dv-detail-top">
                <div class="dv-detail-badge">
                    {_box_logo("mission")}
                    <span class="dv-detail-kicker">Our Mission</span>
                </div>
                <span class="dv-detail-pill">CLARITY</span>
            </div>
            <div class="dv-detail-text">Turn everyday sales data into clear decisions.</div>
        </div>
        <div class="dv-detail-card" style="border-top-color:#F04491;">
            <div class="dv-detail-top">
                <div class="dv-detail-badge">
                    {_box_logo("serves")}
                    <span class="dv-detail-kicker">Who It Serves</span>
                </div>
                <span class="dv-detail-pill">RETAIL</span>
            </div>
            <div class="dv-detail-text">Retail shops, supermarkets, and online sellers.</div>
        </div>
        <div class="dv-detail-card" style="border-top-color:#FFAD42;">
            <div class="dv-detail-top">
                <div class="dv-detail-badge">
                    {_box_logo("insights")}
                    <span class="dv-detail-kicker">What You Get</span>
                </div>
                <span class="dv-detail-pill">INSIGHTS</span>
            </div>
            <div class="dv-detail-text">Analytics, forecasting, and customer insights.</div>
        </div>
        <div class="dv-detail-card" style="border-top-color:#A78BFA;">
            <div class="dv-detail-top">
                <div class="dv-detail-badge">
                    {_box_logo("privacy")}
                    <span class="dv-detail-kicker">Data Privacy</span>
                </div>
                <span class="dv-detail-pill">SECURE</span>
            </div>
            <div class="dv-detail-text">Private workspace for your business records.</div>
        </div>
    </div>
    """
    st.html(right_html)


def _render_forgot_password() -> None:
    with st.container(key="dv_forgot"), st.expander("Forgot password?"):
        with st.form("forgot_password_form"):
            st.html(
                '<div class="dv-helper-note">Enter your account email and '
                "we will send you a link to reset your password.</div>"
            )

            email = st.text_input(
                "Account email",
                placeholder="you@company.com",
                key="forgot_password_email",
            )

            submitted = st.form_submit_button(
                "Send Reset Link",
                width="stretch",
            )

        if submitted:
            with st.spinner("Sending reset link..."):
                result = request_password_reset(email)

            if result["success"]:
                st.success(result["message"])
            else:
                st.error(result["message"])


def _reset_token() -> str:
    """The token from a password reset link, or an empty string."""

    if st.query_params.get("type") != "recovery":
        return ""

    return st.query_params.get("token_hash", "")


def _handle_email_link() -> None:
    """Show a message for someone returning from a Supabase email link.

    The message is kept for the next run and the address is cleaned, so that
    refreshing the page does not repeat it.
    """

    params = st.query_params

    if "error" in params or "error_code" in params:
        if params.get("error_code") == "otp_expired":
            message = (
                "This email link has expired or was already used. "
                "If you have already confirmed your email, just sign in."
            )
        else:
            message = "This email link did not work. Please try again."

        notice = ("error", message)

    elif "code" in params and "confirmed" in params:
        # Supabase confirms the address before it sends the visitor here.
        notice = ("success", "Your email is confirmed. You can now sign in.")

    elif "code" in params:
        logging.getLogger(__name__).warning(
            "An email link arrived without a reset token. Check that the "
            "Supabase Reset Password template uses token_hash."
        )
        notice = (
            "warning",
            "If you just confirmed your email, you can sign in now. If you "
            "were resetting your password, this link could not open the form.",
        )

    else:
        return

    st.session_state["login_notice"] = notice
    params.clear()
    st.rerun()


def _render_new_password(token_hash: str) -> None:
    with st.form("new_password_form"):
        password = st.text_input(
            "New password",
            type="password",
            placeholder="At least 6 characters",
            key="new_password",
        )

        confirm = st.text_input(
            "Confirm new password",
            type="password",
            placeholder="Re-enter your new password",
            key="new_password_confirm",
        )

        submitted = st.form_submit_button(
            "Save New Password",
            width="stretch",
            type="primary",
        )

    if submitted:
        if len(password) < 6:
            st.error("Password must be at least 6 characters long.")
        elif password != confirm:
            st.error("The two passwords do not match.")
        else:
            with st.spinner("Saving your new password..."):
                result = complete_password_reset(token_hash, password)

            if result["success"]:
                st.session_state["login_notice"] = (
                    "success",
                    result["message"],
                )
                st.query_params.clear()
                st.rerun()
            else:
                st.error(result["message"])

    if st.button("Back to Sign In", key="reset_back_btn", width="stretch"):
        st.session_state.pop("password_reset_client", None)
        st.query_params.clear()
        st.rerun()


def _render_sign_in() -> None:
    kind, message = st.session_state.pop("login_notice", (None, None))

    if kind == "success":
        st.success(message)
    elif kind == "warning":
        st.warning(message)
    elif kind == "error":
        st.error(message)

    with st.form("login_form"):
        email = st.text_input(
            "Email address",
            placeholder="you@company.com",
        )

        password = st.text_input(
            "Password",
            type="password",
            placeholder="Enter your password",
            key="login_password",
        )

        st.html(
            '<div class="dv-helper-note">Your account credentials stay private.</div>'
        )

        submitted = st.form_submit_button(
            "Sign In  →",
            width="stretch",
            type="primary",
        )

    if submitted:
        if not email.strip() or not password:
            st.error("Please enter your email and password.")
        else:
            with st.spinner("Signing in..."):
                result = login_user(
                    email=email.strip(),
                    password=password,
                )

            if result.get("success"):
                user_obj = result.get("user")
                user_id = getattr(user_obj, "id", "") if user_obj else ""
                user_email = (
                    getattr(user_obj, "email", email.strip())
                    if user_obj
                    else email.strip()
                )

                st.session_state["user"] = {
                    "id": str(user_id),
                    "email": user_email,
                }
                st.session_state["page"] = "Dashboard"
                st.success("Login successful!")
                st.rerun()
            else:
                st.error(result.get("message", "Login failed."))

    _render_forgot_password()

    st.html(
        """
        <div style="text-align:center;color:#716A86;font-size:0.82rem;
                    font-weight:600;margin:10px 0 6px;">
            New to DataVision AI?
        </div>
        """
    )

    if st.button(
        "✦ Create Your Account",
        key="switch_register_btn",
        width="stretch",
    ):
        st.session_state["page"] = "Register"
        st.rerun()


def show_login_page() -> None:
    init_auth_state()
    _handle_email_link()
    _inject_login_css()

    reset_token = _reset_token()

    if reset_token:
        title = "Set a new password."
        subtitle = "Choose a new password for your DataVision AI account."
    else:
        title = "Welcome back."
        subtitle = (
            "Sign in to access your sales analytics and forecasting workspace."
        )

    col_left, col_right = st.columns([1.0, 1.04])

    with col_left:
        st.html('<div class="dv-left-anchor"></div>')

        st.html(
            f"""
            <div class="dv-ref-brand">
                {_datavision_logo(44)}
                <span class="dv-ref-brand-text">DataVision <span>AI</span></span>
            </div>
            <div class="dv-motto-pill">✦ Smarter Data, Sharper Decisions</div>
            <div class="dv-ref-title">{title}</div>
            <div class="dv-ref-subtitle">
                {subtitle}
            </div>
            """
        )

        if reset_token:
            _render_new_password(reset_token)
        else:
            _render_sign_in()

    with col_right:
        st.html('<div class="dv-right-anchor"></div>')
        _render_right_showcase()

    st.html(
        f"""
        <div class="dv-connected-footer">
            {_datavision_logo(20)}
            <span>© 2026 DataVision AI</span>
            <span class="dv-sep">•</span>
            {_creators_logo()}
            <span>Developed by <strong>Hareem &amp; Eshaal</strong></span>
        </div>
        """
    )


if __name__ == "__main__":
    st.set_page_config(
        page_title="DataVision AI | Login",
        layout="wide",
        initial_sidebar_state="collapsed",
    )
    show_login_page()
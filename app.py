from pathlib import Path
from dotenv import load_dotenv

load_dotenv(dotenv_path=Path(__file__).resolve().parent / ".env")

import streamlit as st

from backend.authentication import init_auth_state
from frontend.pages.login import show_login_page
from frontend.pages.register import show_register_page


def _configure_app() -> None:
    st.set_page_config(
        page_title="DataVision AI — Retail Sales Intelligence",
        page_icon="📊",
        layout="wide",
        initial_sidebar_state="collapsed",
    )

    init_auth_state()
    st.session_state.setdefault("dashboard_dark_mode", False)


def _apply_theme_tokens() -> None:
    is_dark = bool(st.session_state.get("dashboard_dark_mode", False))
    app_bg = "#090612" if is_dark else "#F4F3F9"
    app_ink = "#F6F3FF" if is_dark else "#18132B"

    st.markdown(
        f"""
        <style>
        :root {{
            --dv-navy: #17152F;
            --dv-purple: #713BDB;
            --dv-pink: #F04491;
            --dv-teal: #18B8A6;
            --dv-orange: #FFAD42;
        }}

        html body .stApp,
        html body [data-testid="stAppViewContainer"],
        html body [data-testid="stMain"] {{
            background-color: {app_bg};
            color: {app_ink};
        }}
        </style>
        """,
        unsafe_allow_html=True,
    )


def _require_login() -> bool:
    user = st.session_state.get("user")

    if not isinstance(user, dict) or not user.get("id"):
        st.session_state["page"] = "Login"
        st.rerun()
        return False

    return True


def main() -> None:
    _configure_app()
    _apply_theme_tokens()

    current_page = st.session_state.get("page", "Login")

    if current_page == "Login":
        show_login_page()

    elif current_page == "Register":
        show_register_page()

    elif current_page == "Dashboard":
        if _require_login():
            from frontend.pages.dashboard import show_dashboard_page
            show_dashboard_page()

    elif current_page == "Data Upload":
        if _require_login():
            from frontend.pages.data_upload import show_data_upload_page
            show_data_upload_page()

    elif current_page == "Data Cleaning":
        if _require_login():
            from frontend.pages.data_cleaning import show_data_cleaning_page
            show_data_cleaning_page()

    elif current_page == "Sales Analytics":
        if _require_login():
            from frontend.pages.sales_analytics import show_sales_analytics_page
            show_sales_analytics_page()

    elif current_page == "Sales Forecasting":
        if _require_login():
            from frontend.pages.sales_forecasting import show_sales_forecasting_page
            show_sales_forecasting_page()

    elif current_page == "Customer Segmentation":
        if _require_login():
            from frontend.pages.customer_segmentation import show_customer_segmentation_page
            show_customer_segmentation_page()

    elif current_page == "Business Insights":
        if _require_login():
            from frontend.pages.business_insights import show_business_insights_page
            show_business_insights_page()

    else:
        st.session_state["page"] = "Login"
        st.rerun()


if __name__ == "__main__":
    main()
"""The one dataset every page works on.

``uploaded_dataset`` holds the file as uploaded and ``cleaned_sales_dataset``
the cleaned copy used by the reports. Pages read them through this module, so
they always agree on which file is in use.
"""

import html

import pandas as pd
import streamlit as st

from backend.authentication import restore_user_dataset


# Everything that was worked out from the uploaded file.
_CLEANING_KEYS = (
    "cleaned_sales_dataset",
    "returns_dataset",
    "cancelled_dataset",
    "invalid_records_dataset",
    "missing_date_records_dataset",
    "cleaning_report",
    "cached_cleaning_report",
    "cleaning_dataset_key",
    "cleaning_completed",
    "cleaned_dataset_saved",
    "cleaned_dataset_storage_path",
    "cleaned_dataset_storage_message",
    "cleaned_dataset_restore_message",
)


def _user_id():
    return (st.session_state.get("user") or {}).get("id")


def _restore_if_missing():
    """Fetch the saved datasets, only when the session holds none at all.

    Restoring replaces both datasets, so it must not run while the session
    already has an upload. The restore itself runs once per login.
    """

    if (
        st.session_state.get("uploaded_dataset") is not None
        or st.session_state.get("cleaned_sales_dataset") is not None
    ):
        return

    user_id = _user_id()

    if not user_id or (
        st.session_state.get("dataset_restore_checked")
        and st.session_state.get("dataset_restore_checked_for") == str(user_id)
    ):
        return

    with st.spinner("Restoring your saved business data..."):
        restore_user_dataset(str(user_id))


def get_uploaded_dataset():
    _restore_if_missing()
    return st.session_state.get("uploaded_dataset")


def get_cleaned_dataset():
    _restore_if_missing()
    return st.session_state.get("cleaned_sales_dataset")


# ==================================================
# UPLOADING
# ==================================================

def _upload_token(uploaded_file):
    # Streamlit gives every upload its own id, so the file needs no reading.
    return f"{_user_id()}:{uploaded_file.file_id}"


def is_current_upload(uploaded_file):
    """True when this exact upload was already read and saved."""

    return (
        st.session_state.get("dataset_upload_token")
        == _upload_token(uploaded_file)
        and isinstance(st.session_state.get("uploaded_dataset"), pd.DataFrame)
    )


def set_uploaded_dataset(df, uploaded_file, signature):
    """Make a newly uploaded file the dataset used by every page."""

    if st.session_state.get("dataset_upload_signature") != signature:
        # Results from the previous file no longer apply.
        for key in _CLEANING_KEYS:
            st.session_state.pop(key, None)

    st.session_state["uploaded_dataset"] = df
    st.session_state["dataset_filename"] = uploaded_file.name
    st.session_state["dataset_size"] = uploaded_file.size
    st.session_state["dataset_upload_signature"] = signature
    st.session_state["dataset_upload_token"] = _upload_token(uploaded_file)


def clear_dataset():
    """Remove the dataset from this session. Saved copies are kept."""

    for key in (
        "uploaded_dataset",
        "dataset_filename",
        "dataset_size",
        "dataset_storage_path",
        "dataset_storage_signature",
        "dataset_upload_signature",
        "dataset_upload_token",
    ):
        st.session_state[key] = None

    for key in _CLEANING_KEYS:
        st.session_state.pop(key, None)

    # Otherwise the saved copy would be restored straight away.
    user_id = _user_id()
    st.session_state["dataset_restore_checked"] = True
    st.session_state["dataset_restore_checked_for"] = (
        str(user_id) if user_id else None
    )


# ==================================================
# DATASET STRIP
# ==================================================

def render_dataset_strip(df):
    """Show which file the page is using, with a way to change it."""

    if not isinstance(df, pd.DataFrame) or df.empty:
        return

    filename = st.session_state.get("dataset_filename") or "Your sales data"

    with st.container(key="dvx_dataset_strip"):
        info, action = st.columns([5, 1.3], vertical_alignment="center")

        with info:
            st.html(
                f'<div class="dvx-strip"><i></i>'
                f'<strong title="{html.escape(filename)}">'
                f"{html.escape(filename)}</strong>"
                f"<span>{len(df):,} clean rows</span></div>"
            )

        with action:
            if st.button(
                "Change File", key="dataset_change_file", width="stretch"
            ):
                st.session_state["page"] = "Data Upload"
                st.rerun()

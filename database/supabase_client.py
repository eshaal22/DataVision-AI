import os
from pathlib import Path
from urllib.parse import urlsplit

import streamlit as st
from dotenv import load_dotenv
from supabase import create_client

from backend.performance import timed_operation
from database.connection_errors import SupabaseConfigError


ENV_FILE = Path(__file__).resolve().parent.parent / ".env"


def _read_setting(name):
    """Read a setting from Streamlit secrets, then the environment or .env."""

    try:
        value = st.secrets.get(name)
    except Exception:
        # There is no secrets file, which is normal on a local computer.
        value = None

    value = str(value or os.getenv(name) or "")

    return value.strip().strip('"').strip("'").strip()


def _clean_url(url):
    """Return https://<project>.supabase.co, or raise a clear error."""

    url = url.rstrip("/")

    try:
        host = urlsplit(url).hostname or ""
    except ValueError:
        host = ""

    if not url.startswith("https://") or not host.endswith(".supabase.co"):
        raise SupabaseConfigError(
            "The Supabase address is not valid. SUPABASE_URL should look "
            "like https://your-project.supabase.co"
        )

    # Drops anything pasted after the address, such as /rest/v1.
    return f"https://{host}"


@st.cache_resource
def _create_supabase_client(url, key):
    """Create and reuse the Supabase client."""

    with timed_operation("supabase_client_creation"):
        return create_client(url, key)


def get_supabase():
    """Return the shared Supabase client."""

    with timed_operation("supabase_client_initialization"):

        load_dotenv(ENV_FILE)

        url = _read_setting("SUPABASE_URL")
        key = _read_setting("SUPABASE_KEY")

        if not url or not key:
            raise SupabaseConfigError(
                "The Supabase settings are missing. Add SUPABASE_URL and "
                "SUPABASE_KEY to your .env file or Streamlit secrets."
            )

        return _create_supabase_client(_clean_url(url), key)

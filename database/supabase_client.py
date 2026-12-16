
import os
import streamlit as st
from dotenv import load_dotenv
from supabase import create_client

from backend.performance import timed_operation


@st.cache_resource
def _create_supabase_client(url, key):
    """Create and reuse the Supabase client."""

    with timed_operation("supabase_client_creation"):
        return create_client(url, key)


def get_supabase():
    """Return the shared Supabase client."""

    with timed_operation("supabase_client_initialization"):

        load_dotenv()

        url = os.getenv("SUPABASE_URL")
        key = os.getenv("SUPABASE_KEY")

        if not url or not key:
            raise ValueError(
                "Supabase credentials missing. Check your .env file."
            )

        return _create_supabase_client(url, key)

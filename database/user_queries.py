
"""Database operations for DataVision AI user profiles."""

from database.supabase_client import get_supabase


PROFILE_COLUMNS = (
    "id",
    "full_name",
    "business_name",
    "business_type",
    "industry",
    "business_size",
    "country",
    "product_range",
    "business_goal",
    "created_at",
)


def fetch_user_profile(user_id):
    """Fetch a user's profile from Supabase."""

    if not user_id:
        return None

    response = (
        get_supabase()
        .table("profiles")
        .select("*")
        .eq("id", str(user_id))
        .limit(1)
        .execute()
    )

    return response.data[0] if response.data else None


def create_user_profile(profile_data):
    """Insert a new user profile."""

    if not profile_data or not profile_data.get("id"):
        raise ValueError("User ID is required.")

    allowed_fields = set(PROFILE_COLUMNS)

    payload = {
        key: value
        for key, value in profile_data.items()
        if key in allowed_fields and key != "created_at"
    }

    response = (
        get_supabase()
        .table("profiles")
        .insert(payload)
        .execute()
    )

    return response.data[0] if response.data else None


def update_user_profile(user_id, profile_data):
    """Update an existing user's profile."""

    if not user_id:
        raise ValueError("User ID is required.")

    allowed_fields = set(PROFILE_COLUMNS) - {"id", "created_at"}

    payload = {
        key: value
        for key, value in profile_data.items()
        if key in allowed_fields
    }

    if not payload:
        raise ValueError("No valid profile fields provided.")

    response = (
        get_supabase()
        .table("profiles")
        .update(payload)
        .eq("id", str(user_id))
        .execute()
    )

    return response.data[0] if response.data else None


def upsert_user_profile(profile_data):
    """Insert or update a user's profile."""

    if not profile_data or not profile_data.get("id"):
        raise ValueError("User ID is required.")

    allowed_fields = set(PROFILE_COLUMNS) - {"created_at"}

    payload = {
        key: value
        for key, value in profile_data.items()
        if key in allowed_fields
    }

    response = (
        get_supabase()
        .table("profiles")
        .upsert(payload, on_conflict="id")
        .execute()
    )

    if response.data:
        return response.data[0]

    return fetch_user_profile(profile_data["id"])

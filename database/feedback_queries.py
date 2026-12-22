"""Database operations for DataVision AI user feedback."""

from database.supabase_client import get_supabase


def insert_feedback(user_email, rating, comment=""):
    """Add one feedback row. Raises an error if it could not be saved."""

    if rating not in range(1, 6):
        raise ValueError("Rating must be between 1 and 5.")

    # "minimal" does not read the row back, so users need no read access.
    (
        get_supabase()
        .table("feedback")
        .insert(
            {
                "user_email": user_email or None,
                "rating": rating,
                "comment": comment or None,
            },
            returning="minimal",
        )
        .execute()
    )

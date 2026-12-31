
import gzip
import io
import logging
import os
import re
import time
from urllib.parse import urlsplit

import streamlit as st

from backend.performance import timed_operation
from database.connection_errors import connection_message


BUCKET_NAME = "user-datasets"


# ==================================================
# AUTHENTICATION STATE
# ==================================================

def init_auth_state():
    if "page" not in st.session_state:
        st.session_state["page"] = "Login"

    if "user" not in st.session_state:
        st.session_state["user"] = None

    if "user_profile" not in st.session_state:
        st.session_state["user_profile"] = None


def is_authenticated():
    init_auth_state()
    return bool(st.session_state.get("user"))


def get_current_user():
    init_auth_state()
    return st.session_state.get("user")


def get_current_user_id():
    user = get_current_user()

    if isinstance(user, dict):
        return user.get("id")

    return getattr(user, "id", None)


def require_authentication():
    if not is_authenticated():
        st.warning("Please log in to access this page.")
        st.stop()

    return True


# ==================================================
# APP ADDRESS
# ==================================================

def get_app_url():
    """The address that links in Supabase emails should return to.

    Uses APP_URL from Streamlit secrets or the environment. Without it, uses
    the address the visitor has open, which is the live address when deployed.
    """

    try:
        app_url = st.secrets.get("APP_URL")
    except Exception:
        # There is no secrets file, which is normal on a local computer.
        app_url = None

    app_url = str(app_url or os.getenv("APP_URL") or "").strip()

    if not app_url:
        current = urlsplit(st.context.url or "")

        if current.netloc:
            app_url = f"{current.scheme}://{current.netloc}"

    if not app_url:
        return None

    if "://" not in app_url:
        app_url = f"https://{app_url}"

    return app_url.rstrip("/")


# ==================================================
# DATASET FILE READER
# ==================================================

def _read_dataset_file(filename, raw_bytes):
    """Read saved CSV and Excel datasets."""

    filename = filename.lower()

    with timed_operation(
        "dataset_reading",
        source="saved_storage",
    ):
        import pandas as pd

        if filename.endswith((".csv", ".csv.gz", ".gz")):
            payload = (
                gzip.decompress(raw_bytes)
                if filename.endswith(".gz")
                else raw_bytes
            )

            for encoding in ("utf-8-sig", "utf-8", "latin1"):
                try:
                    return pd.read_csv(
                        io.BytesIO(payload),
                        encoding=encoding,
                        low_memory=False,
                    )
                except UnicodeDecodeError:
                    continue

            raise ValueError(
                "Unable to read the downloaded CSV file."
            )

        if filename.endswith(".tsv"):
            return pd.read_csv(
                io.BytesIO(raw_bytes),
                sep="\t",
                encoding="utf-8-sig",
                low_memory=False,
            )

        if filename.endswith((".txt", ".data")):
            return pd.read_csv(
                io.BytesIO(raw_bytes),
                sep=None,
                engine="python",
                encoding="utf-8-sig",
            )

        if filename.endswith((".xlsx", ".xlsm")):
            return pd.read_excel(
                io.BytesIO(raw_bytes),
                engine="calamine",
            )

        if filename.endswith(".xls"):
            return pd.read_excel(
                io.BytesIO(raw_bytes),
                engine="xlrd",
            )

        if filename.endswith(".xlsb"):
            return pd.read_excel(
                io.BytesIO(raw_bytes),
                engine="pyxlsb",
            )

        raise ValueError(
            f"Unsupported saved file format: {filename}"
        )


# ==================================================
# SAVE CLEANED DATASET TO SUPABASE
# ==================================================

def save_cleaned_dataset(user_id, dataframe):
    """Save the cleaned sales dataset with retry support."""

    if not user_id:
        st.session_state["cleaned_dataset_storage_message"] = (
            "Please log in before saving your cleaned dataset."
        )
        return False

    if dataframe is None or dataframe.empty:
        st.session_state["cleaned_dataset_storage_message"] = (
            "No cleaned records are available to save."
        )
        return False

    try:
        csv_bytes = dataframe.to_csv(
            index=False
        ).encode("utf-8")

        compressed_bytes = gzip.compress(csv_bytes)

        storage_path = (
            f"{user_id}/cleaned/cleaned_sales.csv.gz"
        )

        from database.supabase_client import get_supabase

        supabase = get_supabase()
        storage = supabase.storage.from_(BUCKET_NAME)

        last_error = None

        for attempt in range(3):
            try:
                storage.upload(
                    storage_path,
                    compressed_bytes,
                    file_options={
                        "content-type": "application/gzip",
                        "upsert": "true",
                    },
                )

                st.session_state[
                    "cleaned_dataset_storage_path"
                ] = storage_path

                st.session_state[
                    "cleaned_dataset_storage_message"
                ] = "Cleaned dataset saved successfully."

                return True

            except Exception as error:
                last_error = error

                error_text = str(error).lower()
                error_type = type(error).__name__.lower()

                retryable = (
                    isinstance(error, (OSError, TimeoutError))
                    or any(
                        marker in error_text or marker in error_type
                        for marker in (
                            "10035",
                            "temporarily",
                            "timeout",
                            "timed out",
                            "connection",
                            "socket",
                            "network",
                            "remoteprotocol",
                            "connecterror",
                            "readerror",
                            "writeerror",
                        )
                    )
                )

                if not retryable:
                    break

                if attempt < 2:
                    time.sleep(attempt + 1)

        raise last_error

    except Exception as error:
        st.session_state[
            "cleaned_dataset_storage_message"
        ] = f"Could not save cleaned dataset: {connection_message(error) or error}"

        return False


# ==================================================
# RESTORE CLEANED DATASET FROM SUPABASE
# ==================================================

def restore_user_cleaned_dataset(user_id):
    """Restore the user's cleaned dataset from private Storage."""

    if not user_id:
        st.session_state["cleaned_dataset_restore_message"] = (
            "Please log in to restore your cleaned dataset."
        )
        return False

    storage_path = (
        f"{user_id}/cleaned/cleaned_sales.csv.gz"
    )

    try:
        from database.supabase_client import get_supabase

        supabase = get_supabase()

        raw_bytes = supabase.storage.from_(
            BUCKET_NAME
        ).download(storage_path)

        if not raw_bytes:
            raise ValueError(
                "The saved cleaned dataset file is empty."
            )

        dataframe = _read_dataset_file(
            "cleaned_sales.csv.gz",
            raw_bytes,
        )

        if dataframe is None or dataframe.empty:
            raise ValueError(
                "The saved cleaned dataset contains no records."
            )

        st.session_state["cleaned_sales_dataset"] = dataframe

        st.session_state[
            "cleaned_dataset_storage_path"
        ] = storage_path

        st.session_state[
            "cleaned_dataset_restore_message"
        ] = "Your cleaned dataset has been restored successfully."

        return True

    except Exception as error:
        st.session_state.pop(
            "cleaned_sales_dataset",
            None,
        )

        st.session_state[
            "cleaned_dataset_restore_message"
        ] = f"Could not restore cleaned dataset: {connection_message(error) or error}"

        return False


# ==================================================
# INTERNAL DATASET RESTORATION
# ==================================================

def _restore_user_dataset_once(user_id):
    """
    Restore original and cleaned datasets.

    This internal function performs the actual Storage requests.
    The public function below controls when it can run.
    """

    # Clear old original dataset information.
    st.session_state["uploaded_dataset"] = None
    st.session_state["dataset_filename"] = None
    st.session_state["dataset_size"] = None
    st.session_state["dataset_storage_path"] = None
    st.session_state["dataset_storage_signature"] = None
    st.session_state["dataset_upload_signature"] = None

    # Clear old cleaning results.
    for key in (
        "cleaned_sales_dataset",
        "returns_dataset",
        "cancelled_dataset",
        "invalid_records_dataset",
        "missing_date_records_dataset",
        "cleaning_report",
        "cached_cleaning_report",
        "cleaning_dataset_key",
        "cleaning_completed",
        "cleaned_dataset_storage_path",
        "cleaned_dataset_restore_message",
    ):
        st.session_state.pop(key, None)

    if not user_id:
        return False

    original_restored = False

    try:
        from database.supabase_client import get_supabase

        supabase = get_supabase()

        folder = f"{user_id}/original"
        storage = supabase.storage.from_(BUCKET_NAME)

        files = storage.list(folder)

        if not files:
            st.session_state["dataset_restore_message"] = (
                "No previously uploaded dataset was found."
            )

        else:
            actual_files = [
                item
                for item in files
                if item.get("name")
                and (
                    item.get("id")
                    or item.get("metadata")
                )
            ]

            if not actual_files:
                st.session_state["dataset_restore_message"] = (
                    "No saved dataset was found in your account."
                )

            else:
                # Find the latest uploaded file.
                actual_files.sort(
                    key=lambda item: (
                        item.get("updated_at")
                        or item.get("created_at")
                        or item.get("name", "")
                    ),
                    reverse=True,
                )

                latest_file = actual_files[0]
                stored_name = latest_file["name"]

                storage_path = f"{folder}/{stored_name}"

                # Extract original filename and hash.
                match = re.match(
                    r"^([0-9a-f]{64})_(.+)$",
                    stored_name,
                    flags=re.IGNORECASE,
                )

                if match:
                    file_hash = match.group(1)
                    original_filename = match.group(2)
                else:
                    file_hash = ""
                    original_filename = stored_name

                # Download original file.
                raw_bytes = storage.download(storage_path)

                if not raw_bytes:
                    raise ValueError(
                        "The saved dataset file is empty."
                    )

                dataframe = _read_dataset_file(
                    original_filename,
                    raw_bytes,
                )

                if dataframe is None or dataframe.empty:
                    raise ValueError(
                        "The saved dataset contains no records."
                    )

                # Restore original dataset.
                st.session_state["uploaded_dataset"] = dataframe

                st.session_state["dataset_filename"] = (
                    original_filename
                )

                st.session_state["dataset_size"] = len(raw_bytes)

                st.session_state["dataset_storage_path"] = (
                    storage_path
                )

                storage_signature = (
                    f"{user_id}:{file_hash}"
                    if file_hash
                    else None
                )

                st.session_state["dataset_storage_signature"] = (
                    storage_signature
                )

                st.session_state["dataset_upload_signature"] = (
                    storage_signature
                )

                st.session_state["dataset_restore_message"] = (
                    "Your previous dataset has been restored successfully."
                )

                original_restored = True

    except Exception as error:
        st.session_state["dataset_restore_message"] = (
            f"Dataset restoration failed: {connection_message(error) or error}"
        )

    # Attempt cleaned dataset restoration exactly once.
    # This is attempted whether original restoration succeeds or fails.
    restore_user_cleaned_dataset(user_id)

    return original_restored


# ==================================================
# RESTORE ORIGINAL + CLEANED DATASET
# ==================================================

def restore_user_dataset(user_id, force=False):
    """
    Restore datasets once per user login session.

    Set force=True to retry restoration manually.
    """

    if not user_id:
        st.session_state["dataset_restore_message"] = (
            "Please log in to restore your datasets."
        )
        return False

    user_id = str(user_id)

    checked = st.session_state.get(
        "dataset_restore_checked",
        False,
    )

    checked_for = st.session_state.get(
        "dataset_restore_checked_for"
    )

    # Prevent repeated Storage downloads for the same user.
    if (
        not force
        and checked
        and checked_for == user_id
    ):
        return bool(
            st.session_state.get("uploaded_dataset") is not None
            or st.session_state.get("cleaned_sales_dataset") is not None
        )

    with timed_operation("dataset_restoration"):
        try:
            # Mark the attempt before running it so a rerun
            # cannot accidentally trigger another download.
            st.session_state["dataset_restore_checked"] = True
            st.session_state["dataset_restore_checked_for"] = user_id

            return _restore_user_dataset_once(user_id)

        except Exception as error:
            st.session_state["dataset_restore_message"] = (
                f"Dataset restoration failed: {connection_message(error) or error}"
            )
            return False


# ==================================================
# USER PROFILE
# ==================================================

def fetch_user_profile(user_id):
    """Fetch the authenticated user's profile from the profiles table."""
    if not user_id:
        return None

    with timed_operation("profile_loading"):
        from database.supabase_client import get_supabase

        supabase = get_supabase()
        response = (
            supabase.table("profiles")
            .select("*")
            .eq("id", str(user_id))
            .limit(1)
            .execute()
        )

        profile = response.data[0] if response.data else None
        st.session_state["user_profile"] = profile
        return profile


def _profile_from_auth_metadata(user, email_fallback=""):
    """Build a profiles-table row using the fields in the Supabase schema."""
    metadata = getattr(user, "user_metadata", None) or {}
    return {
        "id": str(user.id),
        "full_name": metadata.get("full_name") or (email_fallback.split("@")[0] if email_fallback else "User"),
        "business_name": metadata.get("business_name"),
        "business_type": metadata.get("business_type"),
        "industry": metadata.get("industry"),
        "business_size": metadata.get("business_size"),
        "country": metadata.get("country"),
        "product_range": metadata.get("product_range"),
        "business_goal": metadata.get("business_goal"),
    }


def _ensure_user_profile(user, email_fallback=""):
    """Load an existing profile or create it after an authenticated login.

    This also handles accounts created while email confirmation was enabled:
    sign-up may not return a session, so the profile is safely created on the
    user's first successful login, when the RLS policies allow the insert.
    """
    user_id = str(user.id)
    existing_profile = fetch_user_profile(user_id)
    if existing_profile:
        return existing_profile

    profile_data = _profile_from_auth_metadata(user, email_fallback)
    from database.supabase_client import get_supabase

    supabase = get_supabase()
    response = (
        supabase.table("profiles")
        .upsert(profile_data, on_conflict="id")
        .execute()
    )

    if response.data:
        profile = response.data[0]
        st.session_state["user_profile"] = profile
        return profile

    # Some client/API versions may not return rows from upsert.
    saved_profile = fetch_user_profile(user_id)
    if saved_profile:
        return saved_profile

    st.session_state["user_profile"] = profile_data
    return profile_data


# ==================================================
# REGISTER
# ==================================================

def register_user(
    full_name,
    email,
    password,
    business_name,
    business_type,
    industry,
    business_size,
    country,
    product_range,
    business_goal,
):

    init_auth_state()

    from database.supabase_client import get_supabase

    app_url = get_app_url()

    try:
        supabase = get_supabase()

        response = supabase.auth.sign_up(
            {
                "email": email,
                "password": password,
                "options": {
                    # "confirmed" tells the Login page which link was used.
                    "email_redirect_to": (
                        f"{app_url}/?confirmed=1" if app_url else None
                    ),
                    "data": {
                        "full_name": full_name,
                        "business_name": business_name,
                        "business_type": business_type,
                        "industry": industry,
                        "business_size": business_size,
                        "country": country,
                        "product_range": product_range,
                        "business_goal": business_goal,
                    }
                },
            }
        )

        if response.user:

            if getattr(response, "session", None) is not None:

                profile_data = {
                    "id": response.user.id,
                    "full_name": full_name,
                    "business_name": business_name,
                    "business_type": business_type,
                    "industry": industry,
                    "business_size": business_size,
                    "country": country,
                    "product_range": product_range,
                    "business_goal": business_goal,
                }

                try:
                    supabase.table(
                        "profiles"
                    ).upsert(profile_data).execute()

                except Exception as profile_error:
                    st.session_state["profile_sync_warning"] = (
                        "Your account was created, but the business profile "
                        f"could not be saved yet: {connection_message(profile_error) or profile_error}"
                    )

            return {
                "success": True,
                "message": (
                    "Registration successful! "
                    "Please check your email if confirmation is required."
                ),
                "user": response.user,
            }

        return {
            "success": False,
            "message": "Registration could not be completed.",
        }

    except Exception as error:
        return {
            "success": False,
            "message": connection_message(error) or str(error),
        }


# ==================================================
# LOGIN
# ==================================================

def login_user(email, password):
    """Authenticate user and restore saved datasets."""

    with timed_operation("authentication"):

        init_auth_state()

        from database.supabase_client import get_supabase

        try:
            supabase = get_supabase()

            with timed_operation("supabase_sign_in"):

                response = supabase.auth.sign_in_with_password(
                    {
                        "email": email,
                        "password": password,
                    }
                )

            user = response.user

            if not user:
                return {
                    "success": False,
                    "message": "Login failed.",
                }

            user_id = str(user.id)

            # Store the authenticated user before profile queries so the
            # rest of the app can identify the active account.
            st.session_state["user"] = {
                "id": user_id,
                "email": user.email or email,
            }

            # Prefer the database row. If email confirmation prevented the
            # profile insert during sign-up, create it now under the user's
            # authenticated session and matching RLS policy.
            try:
                _ensure_user_profile(user, email_fallback=user.email or email)
                st.session_state.pop("profile_sync_warning", None)
            except Exception as profile_error:
                # A profile-sync issue should not invalidate valid credentials.
                st.session_state["profile_sync_warning"] = (
                    f"Your account is signed in, but your business profile "
                    f"could not be synchronized: {connection_message(profile_error) or profile_error}"
                )
                st.session_state["user_profile"] = _profile_from_auth_metadata(
                    user, email_fallback=user.email or email
                )

            # If the authenticated user changed, reset the
            # previous user's restoration check.
            if st.session_state.get(
                "dataset_restore_checked_for"
            ) != user_id:
                st.session_state.pop(
                    "dataset_restore_checked",
                    None,
                )
                st.session_state.pop(
                    "dataset_restore_checked_for",
                    None,
                )

            # Restore datasets after successful authentication.
            # Dataset errors must not cancel a successful login.
            try:
                restore_user_dataset(user_id)

            except Exception as restore_error:
                st.session_state[
                    "dataset_restore_message"
                ] = f"Dataset restoration failed: {connection_message(restore_error) or restore_error}"

                # Prevent repeated automatic attempts on reruns.
                st.session_state["dataset_restore_checked"] = True
                st.session_state["dataset_restore_checked_for"] = user_id

            return {
                "success": True,
                "message": "Login successful!",
                "user": user,
            }

        except Exception as error:
            return {
                "success": False,
                "message": connection_message(error) or str(error),
            }


# ==================================================
# PASSWORD RESET
# ==================================================

def request_password_reset(email):
    """Ask Supabase to email a password reset link."""

    email = (email or "").strip()

    if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email):
        return {
            "success": False,
            "message": "Please enter a valid email address.",
        }

    try:
        from database.supabase_client import get_supabase

        app_url = get_app_url()

        get_supabase().auth.reset_password_for_email(
            email,
            {"redirect_to": app_url} if app_url else None,
        )

    except Exception as error:
        code = getattr(error, "code", None) or ""

        if "rate_limit" in code or getattr(error, "status", None) == 429:
            message = (
                "Too many reset requests. "
                "Please wait a few minutes and try again."
            )
        elif code in ("email_address_invalid", "validation_failed"):
            message = "Please enter a valid email address."
        elif connection_message(error):
            message = connection_message(error)
        else:
            logging.getLogger(__name__).exception(
                "Could not send the password reset email"
            )
            message = (
                "The reset email could not be sent. Please try again later."
            )

        return {
            "success": False,
            "message": message,
        }

    # The same message for every address, so it does not reveal who has
    # an account.
    return {
        "success": True,
        "message": (
            "If an account exists for this email, a reset link is on its way. "
            "Check your spam folder too."
        ),
    }


def complete_password_reset(token_hash, new_password):
    """Set a new password using the token from the reset email.

    The app shares one Supabase client between all users, so this uses a
    client of its own. Otherwise the new password could be set on the account
    of someone else who signs in at the same moment.
    """

    try:
        # A token works once. Keep the verified client, so that the user can
        # try again if Supabase rejects the password they chose.
        saved_token, client = st.session_state.get(
            "password_reset_client", (None, None)
        )

        if saved_token != token_hash:
            from supabase import ClientOptions, create_client

            from database.supabase_client import get_supabase

            shared = get_supabase()
            client = create_client(
                str(shared.supabase_url),
                shared.supabase_key,
                ClientOptions(auto_refresh_token=False),
            )
            client.auth.verify_otp(
                {"token_hash": token_hash, "type": "recovery"}
            )
            st.session_state["password_reset_client"] = (token_hash, client)

        client.auth.update_user({"password": new_password})

    except Exception as error:
        code = getattr(error, "code", None) or ""

        if code in ("otp_expired", "session_not_found", "session_expired"):
            message = (
                "This reset link has expired or was already used. "
                "Please request a new one."
            )
        elif code == "same_password":
            message = (
                "Your new password must be different from your current one."
            )
        elif code == "weak_password":
            message = (
                "This password is too weak. "
                "Please choose a longer or less common one."
            )
        elif connection_message(error):
            message = connection_message(error)
        else:
            logging.getLogger(__name__).exception(
                "Could not complete the password reset"
            )
            message = (
                "Your password could not be changed. Please try again."
            )

        return {
            "success": False,
            "message": message,
        }

    st.session_state.pop("password_reset_client", None)

    try:
        client.auth.sign_out({"scope": "local"})
    except Exception:
        # The password is already changed; this only ends the reset session.
        logging.getLogger(__name__).warning(
            "Could not end the password reset session"
        )

    return {
        "success": True,
        "message": (
            "Your password has been changed. "
            "Please sign in with your new password."
        ),
    }


# ==================================================
# LOGOUT
# ==================================================

def logout_user():

    init_auth_state()

    from database.supabase_client import get_supabase

    try:
        supabase = get_supabase()

        supabase.auth.sign_out()

        # Clear authentication information.
        st.session_state["user"] = None
        st.session_state["user_profile"] = None
        st.session_state["page"] = "Login"

        # Clear current user's session data.
        # Saved datasets remain in Supabase Storage.
        for key in (
            "uploaded_dataset",
            "dataset_filename",
            "dataset_size",
            "dataset_storage_path",
            "dataset_storage_signature",
            "dataset_upload_signature",
            "dataset_restore_message",
            "dataset_restore_checked",
            "dataset_restore_checked_for",
            "cleaned_sales_dataset",
            "returns_dataset",
            "cancelled_dataset",
            "invalid_records_dataset",
            "missing_date_records_dataset",
            "cleaning_report",
            "cached_cleaning_report",
            "cleaning_dataset_key",
            "cleaning_completed",
            "cleaned_dataset_storage_path",
            "cleaned_dataset_storage_message",
            "cleaned_dataset_restore_message",
        ):
            st.session_state.pop(key, None)

        return {
            "success": True,
            "message": "Logged out successfully.",
        }

    except Exception as error:
        return {
            "success": False,
            "message": connection_message(error) or str(error),
        }

"""Plain messages for problems reaching Supabase."""

import socket


class SupabaseConfigError(ValueError):
    """SUPABASE_URL or SUPABASE_KEY is missing or malformed."""


def connection_message(error):
    """A message to show the user, or None if this is some other error."""

    import httpx

    # The Supabase libraries wrap the original error, so check the causes too.
    while error is not None:
        if isinstance(error, SupabaseConfigError):
            return str(error)

        if (
            isinstance(
                error,
                (
                    httpx.TransportError,
                    socket.gaierror,
                    ConnectionError,
                    TimeoutError,
                ),
            )
            or type(error).__name__ == "AuthRetryableError"
        ):
            return (
                "We could not reach the server. Please check your internet "
                "connection and try again in a moment."
            )

        error = error.__cause__ or error.__context__

    return None

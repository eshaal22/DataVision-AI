"""Caching helpers for pure data-processing functions.

Streamlit hashes DataFrame arguments on every call, and only samples rows for
large ones. Pages instead pass a full-content key from ``dataset_key`` plus the
DataFrame as an underscore argument, which Streamlit does not hash.

Caches are scoped to the session, so one user's business data is never held in
a cache shared with other users.
"""

import hashlib
import threading
import weakref

import pandas as pd
import streamlit as st


_keys = {}
_lock = threading.Lock()


def _hash_dataframe(df):
    try:
        content = pd.util.hash_pandas_object(df, index=True).values.tobytes()
    except Exception:
        content = df.to_csv(index=True).encode("utf-8")

    schema = repr([(str(c), str(t)) for c, t in df.dtypes.items()])

    digest = hashlib.sha256(content)
    digest.update(schema.encode("utf-8"))
    return digest.hexdigest()


def dataset_key(df):
    """Return a content key, hashing each DataFrame object only once.

    The app replaces the session's DataFrames instead of editing them in place,
    so an object that is still alive still has the same content.
    """

    object_id = id(df)

    with _lock:
        entry = _keys.get(object_id)

    if entry is not None and entry[0]() is df:
        return entry[1]

    key = _hash_dataframe(df)

    def forget(reference):
        # The id may already belong to a newer DataFrame.
        with _lock:
            current = _keys.get(object_id)
            if current is not None and current[0] is reference:
                del _keys[object_id]

    with _lock:
        _keys[object_id] = (weakref.ref(df, forget), key)

    return key


@st.cache_data(scope="session", max_entries=6, show_spinner=False)
def to_csv_bytes(key, _df):
    """Encode a DataFrame for download. ``key`` identifies its content."""

    return _df.to_csv(index=False).encode("utf-8-sig")

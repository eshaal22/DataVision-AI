"""One shared way to read dates, so every page agrees on them."""

import warnings

import pandas as pd

_YEAR_FIRST = r"^\s*\d{4}\D"
_NUMERIC_DATE = r"^\s*(\d{1,2})[/\-.](\d{1,2})[/\-.](?:\d{4}|\d{2})(?!\d)"


def _convert(values: pd.Series, **options) -> pd.Series:
    """Convert values to dates without a timezone; unreadable ones become NaT."""
    with warnings.catch_warnings():
        # The order is chosen by parse_dates, so pandas' format hints are noise.
        warnings.simplefilter("ignore")
        try:
            dates = pd.to_datetime(values, errors="coerce", **options)
        except ValueError:
            dates = None
        if dates is None or not pd.api.types.is_datetime64_any_dtype(dates):
            # Several different UTC offsets in one column.
            dates = pd.to_datetime(values, errors="coerce", utc=True, **options)
    if dates.dt.tz is not None:
        dates = dates.dt.tz_localize(None)
    return dates.astype("datetime64[ns]")


def _convert_text(text: pd.Series, dayfirst: bool, one_layout: bool) -> pd.Series:
    """Read text dates, using the fast single-format path when it is safe."""
    if not one_layout:
        return _convert(text, format="mixed", dayfirst=dayfirst)
    dates = _convert(text, dayfirst=dayfirst)
    missed = dates.isna() & text.notna()
    if missed.any():
        dates[missed] = _convert(text[missed], format="mixed", dayfirst=dayfirst)
    return dates


def parse_dates(values: pd.Series) -> pd.Series:
    """Read a date column, working out the day/month order from all its rows.

    Year-first dates (2026-07-05) are always year-month-day. For dates such as
    05/07/2026, any row with a number above 12 shows which part is the day, and
    that order is used for the whole column. If no row settles it, or rows
    disagree, the day is taken to come first.
    """
    if not (
        pd.api.types.is_object_dtype(values) or pd.api.types.is_string_dtype(values)
    ):
        return _convert(values)

    dates = pd.Series(pd.NaT, index=range(len(values)), dtype="datetime64[ns]")
    source = values.reset_index(drop=True)
    is_text = source.map(lambda value: isinstance(value, str)).astype(bool)

    other = source[~is_text & source.notna()]
    if not other.empty:
        dates[other.index] = _convert(other)

    text = source[is_text].astype(object)
    if not text.empty:
        year_first = text.str.match(_YEAR_FIRST).astype(bool)

        iso = text[year_first]
        if not iso.empty:
            dates[iso.index] = _convert_text(iso, dayfirst=False, one_layout=True)

        rest = text[~year_first]
        if not rest.empty:
            parts = rest.str.extract(_NUMERIC_DATE).astype(float)
            day_first_seen = bool((parts[0] > 12).any())
            month_first_seen = bool((parts[1] > 12).any())
            dates[rest.index] = _convert_text(
                rest,
                dayfirst=day_first_seen or not month_first_seen,
                one_layout=not (day_first_seen and month_first_seen),
            )

    dates.index = values.index
    return dates.rename(values.name)

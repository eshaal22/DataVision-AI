import pandas as pd
import pytest

from backend.dates import parse_dates


def days(values, **kwargs):
    parsed = parse_dates(pd.Series(values, **kwargs))
    return [None if pd.isna(d) else d.strftime("%Y-%m-%d") for d in parsed]


@pytest.mark.parametrize(
    "values, expected",
    [
        # Year-first dates never swap, whatever the first row is.
        (
            ["2026-07-05 10:00:00", "2026-01-17 09:41:00"],
            ["2026-07-05", "2026-01-17"],
        ),
        (["2026/7/5", "2026/1/17"], ["2026-07-05", "2026-01-17"]),
        # A later row settles the order for the whole column.
        (["12/1/2010 8:26", "12/13/2010 9:00"], ["2010-12-01", "2010-12-13"]),
        (["1/12/2010 8:26", "13/12/2010 9:00"], ["2010-12-01", "2010-12-13"]),
        (["05-07-26", "25-07-26"], ["2026-07-05", "2026-07-25"]),
        # Nothing settles it: day first.
        (["05/07/2026", "06/07/2026"], ["2026-07-05", "2026-07-06"]),
        # Rows disagree: day first, and no valid date is lost.
        (
            ["7/25/2026", "25/7/2026", "5/7/2026"],
            ["2026-07-25", "2026-07-25", "2026-07-05"],
        ),
        # Different layouts, blanks and bad values.
        (
            ["2026-07-05", "5 July 2026", "25/07/2026", "", None, "not a date"],
            ["2026-07-05", "2026-07-05", "2026-07-25", None, None, None],
        ),
        (
            [pd.Timestamp("2026-07-05"), "17/01/2026"],
            ["2026-07-05", "2026-01-17"],
        ),
        ([None, None], [None, None]),
        ([], []),
    ],
)
def test_parse_dates(values, expected):
    assert days(values, dtype=object) == expected


def test_keeps_datetimes_index_and_name():
    source = pd.Series(
        pd.to_datetime(["2026-07-05", "2026-01-17"]), index=[7, 7], name="Date"
    ).astype("datetime64[ns]")  # pandas 3 defaults to another precision
    pd.testing.assert_series_equal(parse_dates(source), source)

    text = parse_dates(source.dt.strftime("%Y-%m-%d"))
    pd.testing.assert_series_equal(text, source)


def test_timezones_keep_local_time():
    assert days(["2026-07-05T23:00:00+05:00"]) == ["2026-07-05"]
    assert parse_dates(pd.Series(["2026-07-05T23:00:00+05:00"])).dt.tz is None

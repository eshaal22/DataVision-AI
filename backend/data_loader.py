
import io
import gzip
from pathlib import Path

import pandas as pd


SUPPORTED_EXTENSIONS = {
    ".csv",
    ".tsv",
    ".txt",
    ".data",
    ".xlsx",
    ".xls",
    ".xlsm",
    ".xlsb",
    ".gz",
}


def load_dataset(file):
    """
    Load a CSV, TSV, TXT, DATA, GZ or Excel dataset.

    Accepts:
    - File paths
    - Streamlit UploadedFile objects
    - File-like objects

    Returns:
        pandas.DataFrame
    """

    if file is None:
        raise ValueError("No file was provided.")

    filename = getattr(file, "name", None)

    if filename is None:
        filename = str(file)

    extension = Path(filename).suffix.lower()

    if extension not in SUPPORTED_EXTENSIONS:
        raise ValueError(
            f"Unsupported file format: {extension}"
        )

    try:
        if hasattr(file, "getvalue"):
            content = file.getvalue()
        elif hasattr(file, "read"):
            content = file.read()
        else:
            content = Path(file).read_bytes()

        if not content:
            raise ValueError("The uploaded file is empty.")

        if extension == ".gz":
            content = gzip.decompress(content)

            inner_extension = Path(
                Path(filename).stem
            ).suffix.lower()

            if inner_extension == ".tsv":
                df = pd.read_csv(
                    io.BytesIO(content),
                    sep="\t",
                )
            else:
                df = pd.read_csv(
                    io.BytesIO(content),
                    encoding="utf-8-sig",
                )

        elif extension in {".xlsx", ".xls", ".xlsm", ".xlsb"}:
            df = pd.read_excel(
                io.BytesIO(content)
            )

        elif extension == ".tsv":
            df = pd.read_csv(
                io.BytesIO(content),
                sep="\t",
                encoding="utf-8-sig",
            )

        else:
            try:
                df = pd.read_csv(
                    io.BytesIO(content),
                    encoding="utf-8-sig",
                )
            except UnicodeDecodeError:
                df = pd.read_csv(
                    io.BytesIO(content),
                    encoding="latin1",
                )

        if df.empty:
            raise ValueError(
                "The file contains no data records."
            )

        df.columns = [
            str(column).strip()
            for column in df.columns
        ]

        if df.columns.duplicated().any():
            raise ValueError(
                "The dataset contains duplicate column names."
            )

        return df

    except (ValueError, OSError):
        raise

    except Exception as exc:
        raise ValueError(
            f"Could not load dataset: {exc}"
        ) from exc

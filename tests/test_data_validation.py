

import unittest
import pandas as pd

from backend.data_validation import validate_dataset


class TestDataValidation(unittest.TestCase):

    def setUp(self):
        self.valid_data = pd.DataFrame({
            "InvoiceDate": [
                "2026-01-01",
                "2026-01-02",
                "2026-01-03",
            ],
            "Quantity": [2, 3, 4],
            "UnitPrice": [100, 200, 150],
            "Revenue": [200, 600, 600],
        })

    def test_valid_dataset(self):
        result = validate_dataset(self.valid_data)

        self.assertTrue(result["valid"])
        self.assertEqual(result["statistics"]["total_rows"], 3)
        self.assertEqual(result["statistics"]["valid_dates"], 3)
        self.assertEqual(
            result["statistics"]["valid_sales_records"], 3
        )

    def test_empty_dataset(self):
        result = validate_dataset(pd.DataFrame())

        self.assertFalse(result["valid"])
        self.assertIn("Dataset is empty.", result["errors"])

    def test_missing_date_column(self):
        data = self.valid_data.drop(columns=["InvoiceDate"])

        result = validate_dataset(data)

        self.assertFalse(result["valid"])
        self.assertIn(
            "A valid date column is required.",
            result["errors"]
        )

    def test_missing_sales_columns(self):
        data = pd.DataFrame({
            "InvoiceDate": ["2026-01-01"],
            "Product": ["Laptop"],
        })

        result = validate_dataset(data)

        self.assertFalse(result["valid"])
        self.assertTrue(len(result["errors"]) > 0)

    def test_missing_values(self):
        data = self.valid_data.copy()
        data.loc[0, "Revenue"] = None

        result = validate_dataset(data)

        self.assertIn(
            "1 missing cell values were detected.",
            result["warnings"]
        )

    def test_duplicate_rows(self):
        data = pd.concat(
            [self.valid_data, self.valid_data.iloc[[0]]],
            ignore_index=True
        )

        result = validate_dataset(data)

        self.assertEqual(
            result["statistics"]["duplicate_rows"], 1
        )

        self.assertTrue(
            any(
                "duplicate rows" in warning
                for warning in result["warnings"]
            )
        )

    def test_invalid_dates_and_sales(self):
        data = pd.DataFrame({
            "InvoiceDate": ["invalid", "wrong"],
            "Revenue": [-100, 0],
        })

        result = validate_dataset(data)

        self.assertFalse(result["valid"])

        self.assertTrue(
            any(
                "invalid dates" in warning
                for warning in result["warnings"]
            )
        )

        self.assertTrue(
            any(
                "invalid or non-positive sales" in warning
                for warning in result["warnings"]
            )
        )


if __name__ == "__main__":
    unittest.main()

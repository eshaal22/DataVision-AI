
import unittest
import pandas as pd

from frontend.pages.data_cleaning import _prepare_cleaning


class TestDataPreprocessing(unittest.TestCase):

    def setUp(self):
        self.data = pd.DataFrame({
            "InvoiceNo": ["1001", "1002", "1003", "C1004", "1005"],
            "Quantity": [2, 3, -1, 4, 0],
            "UnitPrice": [100, 200, 150, 100, 50],
            "InvoiceDate": [
                "2026-01-01",
                "2026-01-02",
                "2026-01-03",
                "2026-01-04",
                "2026-01-05",
            ],
        })

    def test_original_dataset_is_preserved(self):
        original = self.data.copy()

        _prepare_cleaning(self.data)

        pd.testing.assert_frame_equal(self.data, original)

    def test_duplicate_rows_are_removed(self):
        data = pd.concat(
            [self.data, self.data.iloc[[0]]],
            ignore_index=True,
        )

        result = _prepare_cleaning(data)

        self.assertEqual(result["duplicate_count"], 1)

    def test_cancelled_orders_are_identified(self):
        result = _prepare_cleaning(self.data)

        self.assertEqual(len(result["cancelled"]), 1)

    def test_returns_are_identified(self):
        result = _prepare_cleaning(self.data)

        self.assertEqual(len(result["returns"]), 1)

    def test_invalid_quantity_is_identified(self):
        result = _prepare_cleaning(self.data)

        self.assertEqual(len(result["invalid"]), 1)

    def test_clean_sales_records(self):
        result = _prepare_cleaning(self.data)

        self.assertEqual(result["clean_count"], 2)
        self.assertEqual(len(result["clean_sales"]), 2)

    def test_missing_date_records(self):
        data = pd.DataFrame({
            "InvoiceNo": ["1001", "1002"],
            "Quantity": [2, 3],
            "UnitPrice": [100, 200],
            "InvoiceDate": ["invalid", "2026-01-02"],
        })

        result = _prepare_cleaning(data)

        self.assertEqual(result["missing_dates"], 1)
        self.assertEqual(result["clean_count"], 1)

    def test_missing_required_columns(self):
        data = pd.DataFrame({
            "InvoiceDate": ["2026-01-01"],
            "Product": ["Laptop"],
        })

        result = _prepare_cleaning(data)

        self.assertIn("Quantity", result["missing_required_columns"])
        self.assertIn("Price", result["missing_required_columns"])
        self.assertEqual(result["clean_count"], 0)


if __name__ == "__main__":
    unittest.main()

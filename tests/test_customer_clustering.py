
import unittest
import pandas as pd

from models.customer_clustering import (
    prepare_customer_data,
    add_rfm_scores,
    cluster_customers,
)


class TestCustomerClustering(unittest.TestCase):

    def setUp(self):
        self.data = pd.DataFrame({
            "CustomerID": [101, 101, 102, 102, 103, 104],
            "InvoiceNo": [
                "1001", "1002", "1003", "1004", "1005", "1006"
            ],
            "InvoiceDate": [
                "01/01/2026",
                "07/01/2026",
                "05/01/2026",
                "10/01/2026",
                "12/01/2026",
                "15/01/2026",
            ],
            "Quantity": [2, 3, 1, 2, 4, 1],
            "UnitPrice": [100, 100, 200, 200, 150, 300],
        })

    def test_prepare_customer_data(self):
        customers, error = prepare_customer_data(self.data)

        self.assertIsNone(error)
        self.assertIsNotNone(customers)
        self.assertEqual(len(customers), 4)

    def test_customer_purchase_totals(self):
        customers, error = prepare_customer_data(self.data)

        self.assertIsNone(error)

        customer = customers[customers["Customer"] == 101].iloc[0]

        self.assertEqual(customer["total_spent"], 500)
        self.assertEqual(customer["total_orders"], 2)
        self.assertEqual(customer["total_items"], 5)
        self.assertEqual(customer["average_order_value"], 250)

    def test_recency_calculation(self):
        customers, error = prepare_customer_data(self.data)

        self.assertIsNone(error)

        customer = customers[customers["Customer"] == 101].iloc[0]

        # Latest purchase: 15 January 2026
        # Customer 101's last purchase: 7 January 2026
        # Recency: 8 days
        self.assertEqual(customer["recency"], 8)

    def test_rfm_scores(self):
        customers, error = prepare_customer_data(self.data)

        self.assertIsNone(error)

        scored = add_rfm_scores(customers)

        required_columns = [
            "R_Score",
            "F_Score",
            "M_Score",
            "RFM_Score",
            "RFM_Total",
        ]

        for column in required_columns:
            self.assertIn(column, scored.columns)

        self.assertTrue(scored["RFM_Total"].between(3, 15).all())

    def test_customer_clustering(self):
        customers, error = prepare_customer_data(self.data)

        self.assertIsNone(error)

        result, error = cluster_customers(customers)

        self.assertIsNone(error)
        self.assertIsNotNone(result)

        self.assertIn("Cluster", result.columns)
        self.assertIn("Customer Group", result.columns)

        self.assertGreaterEqual(result["Cluster"].nunique(), 2)

    def test_empty_dataset(self):
        customers, error = prepare_customer_data(pd.DataFrame())

        self.assertIsNone(customers)
        self.assertIsNotNone(error)

    def test_missing_customer_id(self):
        data = pd.DataFrame({
            "InvoiceNo": ["1001"],
            "Quantity": [2],
            "UnitPrice": [100],
        })

        customers, error = prepare_customer_data(data)

        self.assertIsNone(customers)
        self.assertIn("Customer ID", error)

    def test_missing_sales_columns(self):
        data = pd.DataFrame({
            "CustomerID": [101],
            "InvoiceNo": ["1001"],
        })

        customers, error = prepare_customer_data(data)

        self.assertIsNone(customers)
        self.assertIn("Sales column", error)

    def test_cancelled_and_return_records_are_excluded(self):
        data = pd.DataFrame({
            "CustomerID": [101, 102, 103],
            "InvoiceNo": ["1001", "C1002", "1003"],
            "Quantity": [2, 3, -1],
            "UnitPrice": [100, 100, 100],
        })

        customers, error = prepare_customer_data(data)

        self.assertIsNone(error)
        self.assertEqual(len(customers), 1)
        self.assertEqual(customers.iloc[0]["Customer"], 101)

    def test_clustering_with_one_customer(self):
        customers = pd.DataFrame({
            "Customer": [101],
            "total_spent": [500],
            "total_orders": [2],
            "total_items": [5],
            "average_order_value": [250],
            "recency": [5],
        })

        result, error = cluster_customers(customers)

        self.assertIsNone(result)
        self.assertIn("two customers", error)

    def test_clustering_with_identical_activity(self):
        customers = pd.DataFrame({
            "Customer": [101, 102, 103],
            "total_spent": [500, 500, 500],
            "total_orders": [2, 2, 2],
            "total_items": [5, 5, 5],
            "average_order_value": [250, 250, 250],
            "recency": [5, 5, 5],
        })

        result, error = cluster_customers(customers)

        self.assertIsNone(result)
        self.assertIn("different customer activity", error)


if __name__ == "__main__":
    unittest.main()

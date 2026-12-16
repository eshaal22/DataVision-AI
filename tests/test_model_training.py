
import unittest
import numpy as np
import pandas as pd

from models.model_training import (
    _calculate_metrics,
    train_and_evaluate_models,
)


class TestModelTraining(unittest.TestCase):

    def setUp(self):
        self.X = pd.DataFrame({
            "lag_7": np.arange(100, 130, dtype=float),
            "lag_14": np.arange(90, 120, dtype=float),
            "rolling_mean_7": np.arange(95, 125, dtype=float),
        })

        self.y = pd.Series(
            np.arange(110, 140, dtype=float),
            name="Sales",
        )

    def test_successful_model_training(self):
        result = train_and_evaluate_models(self.X, self.y)

        self.assertIn("Random Forest", result["models"])
        self.assertIn("Gradient Boosting", result["models"])
        self.assertIsNotNone(result["best_model"])

    def test_chronological_split(self):
        result = train_and_evaluate_models(self.X, self.y)

        self.assertEqual(result["split_index"], 24)
        self.assertEqual(len(result["X_train"]), 24)
        self.assertEqual(len(result["X_test"]), 6)

        pd.testing.assert_frame_equal(
            result["X_train"], self.X.iloc[:24]
        )
        pd.testing.assert_frame_equal(
            result["X_test"], self.X.iloc[24:]
        )

    def test_metrics_are_calculated(self):
        metrics = _calculate_metrics(
            [100, 200, 300],
            [110, 190, 310],
        )

        self.assertEqual(metrics["MAE"], 10.0)
        self.assertAlmostEqual(metrics["RMSE"], 10.0)
        self.assertIn("R2", metrics)

    def test_model_comparison(self):
        result = train_and_evaluate_models(self.X, self.y)

        for name in [
            "Random Forest",
            "Gradient Boosting",
            "Weekly Baseline",
        ]:
            self.assertIn(name, result["comparison"].index)

        for metric in ["MAE", "RMSE", "R2"]:
            self.assertIn(metric, result["comparison"].columns)

    def test_best_model_selection(self):
        result = train_and_evaluate_models(self.X, self.y)

        self.assertIn(
            result["best_model_name"],
            ["Random Forest", "Gradient Boosting"],
        )

    def test_validation_predictions(self):
        result = train_and_evaluate_models(self.X, self.y)

        validation = result["validation"]

        self.assertEqual(len(validation), 6)
        self.assertIn("Actual Sales", validation.columns)
        self.assertIn("Predicted Sales", validation.columns)

        self.assertTrue(
            np.isfinite(validation["Predicted Sales"]).all()
        )

    def test_non_dataframe_features(self):
        with self.assertRaises(TypeError):
            train_and_evaluate_models(
                self.X.to_numpy(), self.y
            )

    def test_invalid_target_type(self):
        with self.assertRaises(TypeError):
            train_and_evaluate_models(
                self.X, self.y.to_numpy()
            )

    def test_mismatched_lengths(self):
        with self.assertRaises(ValueError):
            train_and_evaluate_models(
                self.X, self.y.iloc[:-1]
            )

    def test_insufficient_records(self):
        with self.assertRaises(ValueError):
            train_and_evaluate_models(
                self.X.iloc[:20], self.y.iloc[:20]
            )

    def test_missing_feature_values(self):
        X = self.X.copy()
        X.loc[0, "lag_7"] = np.nan

        with self.assertRaises(ValueError):
            train_and_evaluate_models(X, self.y)

    def test_infinite_feature_values(self):
        X = self.X.copy()
        X.loc[0, "lag_7"] = np.inf

        with self.assertRaises(ValueError):
            train_and_evaluate_models(X, self.y)

    def test_negative_sales_target(self):
        y = self.y.copy()
        y.iloc[0] = -100

        with self.assertRaises(ValueError):
            train_and_evaluate_models(self.X, y)

    def test_missing_target_values(self):
        y = self.y.copy()
        y.iloc[0] = np.nan

        with self.assertRaises(ValueError):
            train_and_evaluate_models(self.X, y)


if __name__ == "__main__":
    unittest.main()

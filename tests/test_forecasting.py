
import unittest
import numpy as np

from sklearn.ensemble import RandomForestRegressor
from models.random_forest import create_random_forest


class TestForecasting(unittest.TestCase):

    def setUp(self):
        self.model = create_random_forest()

    def test_model_creation(self):
        self.assertIsInstance(
            self.model,
            RandomForestRegressor
        )

    def test_model_parameters(self):
        params = self.model.get_params()

        self.assertEqual(params["n_estimators"], 200)
        self.assertEqual(params["max_depth"], 12)
        self.assertEqual(params["min_samples_split"], 5)
        self.assertEqual(params["min_samples_leaf"], 2)
        self.assertEqual(params["random_state"], 42)
        self.assertEqual(params["n_jobs"], -1)

    def test_model_training(self):
        X = np.array([
            [1, 10],
            [2, 20],
            [3, 30],
            [4, 40],
            [5, 50],
            [6, 60],
        ])

        y = np.array([100, 200, 300, 400, 500, 600])

        self.model.fit(X, y)

        self.assertTrue(hasattr(self.model, "estimators_"))

    def test_model_predictions(self):
        X = np.array([
            [1, 10],
            [2, 20],
            [3, 30],
            [4, 40],
            [5, 50],
            [6, 60],
        ])

        y = np.array([100, 200, 300, 400, 500, 600])

        self.model.fit(X, y)

        predictions = self.model.predict(X)

        self.assertEqual(len(predictions), len(y))
        self.assertTrue(np.isfinite(predictions).all())

    def test_model_reproducibility(self):
        model1 = create_random_forest()
        model2 = create_random_forest()

        X = np.array([
            [1, 10],
            [2, 20],
            [3, 30],
            [4, 40],
            [5, 50],
        ])

        y = np.array([100, 200, 300, 400, 500])

        model1.fit(X, y)
        model2.fit(X, y)

        np.testing.assert_array_equal(
            model1.predict(X),
            model2.predict(X)
        )


if __name__ == "__main__":
    unittest.main()

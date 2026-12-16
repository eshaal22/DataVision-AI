
import numpy as np
import pandas as pd

from sklearn.base import clone
from sklearn.metrics import (
    mean_absolute_error,
    mean_squared_error,
    r2_score,
)

from models.random_forest import create_random_forest
from models.gradient_boosting import create_gradient_boosting


def _calculate_metrics(actual, predicted):
    """Calculate forecasting evaluation metrics."""

    actual = np.asarray(actual, dtype=float)
    predicted = np.asarray(predicted, dtype=float)

    return {
        "MAE": float(mean_absolute_error(actual, predicted)),
        "RMSE": float(np.sqrt(mean_squared_error(actual, predicted))),
        "R2": (
            float(r2_score(actual, predicted))
            if len(actual) >= 2
            else np.nan
        ),
    }


def train_and_evaluate_models(X, y):
    """
    Train and evaluate Random Forest and Gradient Boosting.

    Uses chronological validation to avoid data leakage.

    Returns:
        Trained models, comparison metrics, best model,
        validation predictions and test data.
    """

    if not isinstance(X, pd.DataFrame):
        raise TypeError("X must be a pandas DataFrame.")

    if not isinstance(y, (pd.Series, pd.DataFrame)):
        raise TypeError("y must be a pandas Series.")

    if isinstance(y, pd.DataFrame):
        if y.shape[1] != 1:
            raise ValueError("y must contain exactly one target column.")
        y = y.iloc[:, 0]

    if len(X) != len(y):
        raise ValueError("Features and target must have equal lengths.")

    if len(X) < 30:
        raise ValueError(
            "At least 30 usable training records are required."
        )

    if X.empty or y.empty:
        raise ValueError("Training data cannot be empty.")

    if X.isna().any().any():
        raise ValueError("Features contain missing values.")

    if not np.isfinite(X.to_numpy(dtype=float)).all():
        raise ValueError("Features contain infinite or invalid values.")

    if y.isna().any():
        raise ValueError("Target contains missing values.")

    if not np.isfinite(y.to_numpy(dtype=float)).all():
        raise ValueError("Target contains infinite or invalid values.")

    if (y < 0).any():
        raise ValueError("Sales target cannot contain negative values.")

    # Chronological 80/20 split.
    split_index = int(len(X) * 0.8)

    X_train = X.iloc[:split_index]
    X_test = X.iloc[split_index:]

    y_train = y.iloc[:split_index]
    y_test = y.iloc[split_index:]

    if len(X_test) < 2:
        raise ValueError(
            "Not enough validation records. Provide more sales history."
        )

    models = {
        "Random Forest": create_random_forest(),
        "Gradient Boosting": create_gradient_boosting(),
    }

    results = {}
    trained_models = {}
    validation_predictions = {}

    # Train and evaluate both machine-learning models.
    for name, model in models.items():

        model.fit(X_train, y_train)

        predictions = np.maximum(
            model.predict(X_test),
            0,
        )

        results[name] = _calculate_metrics(
            y_test,
            predictions,
        )

        trained_models[name] = model
        validation_predictions[name] = predictions

    # Weekly-naive baseline: predict the same weekday's
    # sales using the value from seven days earlier.
    baseline_predictions = X_test["lag_7"].to_numpy(dtype=float)

    results["Weekly Baseline"] = _calculate_metrics(
        y_test,
        baseline_predictions,
    )

    # Select the best ML model, not the baseline.
    best_model_name = min(
        models.keys(),
        key=lambda name: results[name]["MAE"],
    )

    # Refit the selected model on all available historical data.
    best_model = clone(models[best_model_name])
    best_model.fit(X, y)

    trained_models[best_model_name] = best_model

    # Validation results for plotting.
    validation = pd.DataFrame({
        "Actual Sales": y_test.to_numpy(),
        "Predicted Sales": validation_predictions[best_model_name],
    })

    if isinstance(X.index, pd.DatetimeIndex):
        validation.insert(0, "Date", X_test.index)

    # Sort model comparison by MAE.
    comparison = (
        pd.DataFrame(results)
        .T
        .sort_values("MAE")
    )

    return {
        "models": trained_models,
        "metrics": results,
        "comparison": comparison,
        "best_model_name": best_model_name,
        "best_model": best_model,
        "X_train": X_train,
        "X_test": X_test,
        "y_train": y_train,
        "y_test": y_test,
        "validation": validation,
        "split_index": split_index,
    }

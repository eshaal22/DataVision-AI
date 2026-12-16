
from sklearn.ensemble import GradientBoostingRegressor


def create_gradient_boosting():
    """
    Create a Gradient Boosting regression model
    for daily retail sales forecasting.
    """
    model = GradientBoostingRegressor(
        n_estimators=200,
        learning_rate=0.05,
        max_depth=3,
        min_samples_split=5,
        min_samples_leaf=2,
        loss="squared_error",
        random_state=42
    )

    return model

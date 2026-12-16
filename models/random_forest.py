
from sklearn.ensemble import RandomForestRegressor


def create_random_forest():
    """
    Create a Random Forest regression model
    for daily retail sales forecasting.
    """
    model = RandomForestRegressor(
        n_estimators=200,
        max_depth=12,
        min_samples_split=5,
        min_samples_leaf=2,
        random_state=42,
        n_jobs=-1
    )

    return model

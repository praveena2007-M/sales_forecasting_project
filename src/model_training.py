
import pandas as pd
import joblib
import os

from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score

DATA_PATH = "outputs/cleaned_sales.csv"
MODEL_PATH = "models/sales_model.pkl"

def train_model():

    df = pd.read_csv(DATA_PATH)

    df["Date"] = pd.to_datetime(df["Date"])
    df = df.sort_values("Date").reset_index(drop=True)

    # Create date features
    df["Year"] = df["Date"].dt.year
    df["Month"] = df["Date"].dt.month
    df["Day"] = df["Date"].dt.day
    df["DayOfWeek"] = df["Date"].dt.dayofweek

    # Previous sales features
    df["Lag_1"] = df["Sales"].shift(1)
    df["Lag_7"] = df["Sales"].shift(7)
    df["Lag_30"] = df["Sales"].shift(30)

    df = df.dropna().reset_index(drop=True)

    features = [
        "Year", "Month", "Day",
        "DayOfWeek", "Lag_1", "Lag_7", "Lag_30"
    ]

    X = df[features]
    y = df["Sales"]

    # Chronological split (do not shuffle time-series data)
    split = int(len(df) * 0.8)

    X_train = X.iloc[:split]
    X_test = X.iloc[split:]

    y_train = y.iloc[:split]
    y_test = y.iloc[split:]

    model = RandomForestRegressor(
        n_estimators=200,
        random_state=42
    )

    model.fit(X_train, y_train)

    predictions = model.predict(X_test)

    mae = mean_absolute_error(y_test, predictions)
    rmse = mean_squared_error(y_test, predictions) ** 0.5
    r2 = r2_score(y_test, predictions)

    print("Model Training Completed!")
    print("MAE:", mae)
    print("RMSE:", rmse)
    print("R2 Score:", r2)

    os.makedirs("models", exist_ok=True)

    joblib.dump(model, MODEL_PATH)

    print("Model saved successfully!")

    return model


if __name__ == "__main__":
    train_model()

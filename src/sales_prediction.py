
import pandas as pd
import joblib

MODEL_PATH = "models/sales_model.pkl"
DATA_PATH = "outputs/cleaned_sales.csv"

def predict_future(days=7):

    model = joblib.load(MODEL_PATH)

    df = pd.read_csv(DATA_PATH)
    df["Date"] = pd.to_datetime(df["Date"])
    df = df.sort_values("Date")

    history = df["Sales"].astype(float).tolist()
    last_date = df["Date"].max()

    if len(history) < 30:
        raise ValueError("At least 30 sales records are required.")

    results = []

    for i in range(1, days + 1):

        future_date = last_date + pd.Timedelta(days=i)

        features = pd.DataFrame([{
            "Year": future_date.year,
            "Month": future_date.month,
            "Day": future_date.day,
            "DayOfWeek": future_date.dayofweek,
            "Lag_1": history[-1],
            "Lag_7": history[-7],
            "Lag_30": history[-30]
        }])

        prediction = float(model.predict(features)[0])

        results.append({
            "Date": future_date,
            "Predicted_Sales": prediction
        })

        history.append(prediction)

    forecast = pd.DataFrame(results)

    forecast.to_excel(
        "outputs/forecast_results.xlsx",
        index=False
    )

    print("\nFuture Sales Forecast:")
    print(forecast)

    return forecast


if __name__ == "__main__":
    predict_future(7)

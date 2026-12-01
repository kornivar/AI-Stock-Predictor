import os
import pandas as pd
from datetime import datetime


FILE_NAME = "stock_predictions.csv"

COLUMNS = [
    "Company",
    "Prediction_Date",
    "Last_Actual_Price",
    "Forecast_Date",
    "Predicted_Price",
    "Actual_Price",
    "Error"
]


def save_predictions(company_name, data, predictions):
    prediction_date = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    last_actual_price = float(data["Close"].iloc[-1])

    last_date = pd.to_datetime(data["Date"].iloc[-1])

    future_dates = pd.bdate_range(
        start=last_date + pd.Timedelta(days=1),
        periods=len(predictions)
    )

    new_records = []

    for date, predicted_price in zip(future_dates, predictions):

        new_records.append({
            "Company": company_name,
            "Prediction_Date": prediction_date,
            "Last_Actual_Price": last_actual_price,
            "Forecast_Date": date.strftime("%Y-%m-%d"),
            "Predicted_Price": round(float(predicted_price), 2),
            "Actual_Price": None,
            "Error": None
        })

    new_data = pd.DataFrame(new_records, columns=COLUMNS)

    if os.path.exists(FILE_NAME):

        old_data = pd.read_csv(FILE_NAME)

        new_data = pd.concat(
            [old_data, new_data],
            ignore_index=True
        )

    new_data.to_csv(FILE_NAME, index=False)

    print(f"\nPredictions saved to {FILE_NAME}")


def update_actual_prices(company_name, data):

    if not os.path.exists(FILE_NAME):
        print("Prediction file does not exist.")
        return

    predictions = pd.read_csv(FILE_NAME)

    predictions["Forecast_Date"] = pd.to_datetime(
        predictions["Forecast_Date"]
    )

    data = data.copy()

    data["Date"] = pd.to_datetime(data["Date"]).dt.tz_localize(None)

    actual_prices = data.set_index("Date")["Close"]

    mask = (
        (predictions["Company"] == company_name) &
        (predictions["Actual_Price"].isna()) &
        (predictions["Forecast_Date"] <= pd.Timestamp.now().normalize())
    )

    for index in predictions[mask].index:

        forecast_date = predictions.loc[index, "Forecast_Date"]

        if forecast_date in actual_prices.index:

            actual = float(actual_prices.loc[forecast_date])

            predicted = float(
                predictions.loc[index, "Predicted_Price"]
            )

            predictions.loc[index, "Actual_Price"] = round(actual, 2)

            predictions.loc[index, "Error"] = round(
                abs(actual - predicted),
                2
            )

    predictions.to_csv(FILE_NAME, index=False)

    print("Actual prices and errors updated.")

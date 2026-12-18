import pandas as pd
import matplotlib.pyplot as plt

from AIStockPredictor.model.predictor import evaluate_model

def plot_history(data, company_name):
    plt.figure(figsize=(12, 6))

    plt.plot(
        data["Date"],
        data["Close"],
        label="Historical Close Price",
        linewidth=2
    )

    plt.title(f"{company_name} - Historical Stock Price")
    plt.xlabel("Date")
    plt.ylabel("Price (USD)")

    plt.legend()
    plt.grid(True)
    plt.tight_layout()
    # plt.show()


def get_future_dates(data, prediction):
    last_date = data["Date"].iloc[-1]

    return pd.bdate_range(
        start=last_date + pd.Timedelta(days=1),
        periods=len(prediction)
    )


def plot_prediction(data, prediction, company_name):
    future_dates = get_future_dates(data, prediction)

    plt.figure(figsize=(12, 6))

    plt.plot(
        future_dates,
        prediction,
        marker="o",
        color="red",
        linestyle="--",
        label="AI Prediction",
        linewidth=2
    )

    plt.title(f"{company_name} - Stock Price Forecast")
    plt.xlabel("Date")
    plt.ylabel("Price (USD)")

    plt.legend()
    plt.grid(True)
    plt.tight_layout()
    # plt.show()


def plot_combined(data, prediction, company_name):
    historical_dates = data["Date"]
    historical_prices = data["Close"]

    last_date = historical_dates.iloc[-1]

    future_dates = get_future_dates(data, prediction)

    plt.figure(figsize=(14, 7))

    plt.plot(
        historical_dates,
        historical_prices,
        label="Historical Data",
        linewidth=2
    )

    plt.plot(
        future_dates,
        prediction,
        marker="o",
        markerfacecolor="red",
        markeredgecolor="red",
        linestyle="--",
        label="AI Prediction",
        linewidth=2
    )

    plt.axvline(
        x=last_date,
        linestyle=":",
        linewidth=2,
        label="Forecast Start"
    )

    plt.plot(
        [last_date, future_dates[0]],
        [historical_prices.iloc[-1], prediction[0]],
        linestyle="--",
        linewidth=1
    )

    plt.title(
        f"{company_name} - Historical Data and AI Forecast"
    )

    plt.xlabel("Date")
    plt.ylabel("Price (USD)")

    plt.legend()
    plt.grid(True)
    plt.tight_layout()
    # plt.show()


def show_accuracy_test(data, company_name):
    try:
        results = evaluate_model(
            data,
            prediction_length=10
        )

        print(f"\n========== {company_name} ACCURACY TEST ==========")

        print("\nPrediction comparison:")

        for i in range(len(results["actual"])):

            actual = results["actual"][i]
            predicted = results["predicted"][i]

            error = abs(actual - predicted)

            print(
                f"Day {i + 1}: "
                f"Actual: ${actual:.2f} | "
                f"Predicted: ${predicted:.2f} | "
                f"Error: ${error:.2f}"
            )

        print("\n========== ERROR METRICS ==========")

        print(f"MAE:  ${results['mae']:.4f}")
        print(f"RMSE: ${results['rmse']:.4f}")

        print("===================================")

        plt.figure(figsize=(12, 6))

        plt.plot(
            results["test_dates"],
            results["actual"],
            marker="o",
            label="Actual Prices",
            linewidth=2
        )

        plt.plot(
            results["test_dates"],
            results["predicted"],
            marker="o",
            color="red",
            linestyle="--",
            label="Predicted Prices",
            linewidth=2
        )

        plt.title(f"{company_name} - Model Accuracy Test")
        plt.xlabel("Date")
        plt.ylabel("Price (USD)")

        plt.legend()
        plt.grid(True)
        plt.tight_layout()
        # plt.show()

    except Exception as error:
        print(f"Accuracy test error: {error}")
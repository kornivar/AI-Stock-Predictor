import torch
import numpy as np
from chronos import ChronosPipeline


MODEL_NAME = "amazon/chronos-t5-small"

PREDICTION_LENGTH = 30

pipeline = None


def load_model():
    global pipeline

    if pipeline is None:
        print("\nLoading AI model...")

        pipeline = ChronosPipeline.from_pretrained(
            MODEL_NAME,
            device_map="cpu"
        )

        print("Model loaded successfully.")

    return pipeline


def predict_stock(data):
    model = load_model()

    prices = torch.tensor(
        data["Close"].values,
        dtype=torch.float32
    )

    print("\nGenerating prediction...")

    forecast = model.predict(
        prices,
        prediction_length=PREDICTION_LENGTH
    )

    median_forecast = torch.quantile(
        forecast[0],
        0.5,
        dim=0
    )

    return median_forecast.numpy()


def evaluate_model(data, prediction_length=10):
    model = load_model()

    prices = data["Close"].values

    if len(prices) <= prediction_length:
        raise ValueError("Not enough historical data.")

    train_data = prices[:-prediction_length]
    actual_values = prices[-prediction_length:]

    context = torch.tensor(
        train_data,
        dtype=torch.float32
    )

    forecast = model.predict(
        context,
        prediction_length=prediction_length
    )

    predicted_values = torch.quantile(
        forecast[0],
        0.5,
        dim=0
    ).numpy()

    mae = np.mean(
        np.abs(actual_values - predicted_values)
    )

    rmse = np.sqrt(
        np.mean((actual_values - predicted_values) ** 2)
    )

    return {
        "actual": actual_values.tolist(),
        "predicted": predicted_values.tolist(),
        "mae": float(mae),
        "rmse": float(rmse),
        "train_data": train_data.tolist(),
        "test_dates": data["Date"].iloc[-prediction_length:].dt.strftime("%Y-%m-%d").tolist()
    }
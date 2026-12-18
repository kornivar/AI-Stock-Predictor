import numpy as np
import torch
from chronos import ChronosPipeline

from AIStockPredictor.api.usage import (
    check_minute_token_limit,
    count_chronos_tokens,
    record_model_usage,
)

MODEL_NAME = "amazon/chronos-t5-small"
PREDICTION_LENGTH = 30

pipeline = None


def load_model():
    global pipeline

    if pipeline is None:
        print("\nLoading AI model...")

        pipeline = ChronosPipeline.from_pretrained(
            MODEL_NAME,
            device_map="cpu",
        )

        print("Model loaded successfully.")

    return pipeline


def record_chronos_usage(model, context, forecast, prediction_length, api_key):
    if api_key is None:
        return

    input_tokens, output_tokens = count_chronos_tokens(
        pipeline=model,
        context=context,
        prediction_length=prediction_length,
        forecast=forecast,
    )

    record_model_usage(
        api_key=api_key,
        input_tokens=input_tokens,
        output_tokens=output_tokens,
        prediction_length=prediction_length,
    )


def predict_stock(data, api_key=None):
    model = load_model()

    check_minute_token_limit(api_key)

    prices = torch.tensor(
        data["Close"].values,
        dtype=torch.float32,
    )

    print("\nGenerating prediction...")

    forecast = model.predict(
        prices,
        prediction_length=PREDICTION_LENGTH,
    )

    record_chronos_usage(
        model=model,
        context=prices,
        forecast=forecast,
        prediction_length=PREDICTION_LENGTH,
        api_key=api_key,
    )

    median_forecast = torch.quantile(
        forecast[0],
        0.5,
        dim=0,
    )

    return median_forecast.numpy()


def evaluate_model(data, prediction_length=10, api_key=None):
    model = load_model()

    check_minute_token_limit(api_key)

    prices = data["Close"].values

    if len(prices) <= prediction_length:
        raise ValueError("Not enough historical data.")

    train_data = prices[:-prediction_length]
    actual_values = prices[-prediction_length:]

    context = torch.tensor(
        train_data,
        dtype=torch.float32,
    )

    forecast = model.predict(
        context,
        prediction_length=prediction_length,
    )

    record_chronos_usage(
        model=model,
        context=context,
        forecast=forecast,
        prediction_length=prediction_length,
        api_key=api_key,
    )

    predicted_values = torch.quantile(
        forecast[0],
        0.5,
        dim=0,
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
        "test_dates": data["Date"].iloc[-prediction_length:].dt.strftime("%Y-%m-%d").tolist(),
    }
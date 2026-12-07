
import pandas as pd

from fastapi import APIRouter, HTTPException
from fastapi.responses import StreamingResponse

from data_loader import get_stock_data
from model.predictor import predict_stock, evaluate_model
from prediction_storage import (
    save_predictions,
)
from plot_functions import (
    plot_history,
    plot_prediction,
    plot_combined,
)

import io


router = APIRouter()


COMPANIES = {
    "AAPL": {"name": "Apple", "ticker": "AAPL"},
    "MSFT": {"name": "Microsoft", "ticker": "MSFT"},
    "NVDA": {"name": "NVIDIA", "ticker": "NVDA"}
}


# ============================================================
# Helper functions

def get_company_data(ticker: str):

    try:
        data = get_stock_data(ticker)

        if data.empty:
            raise HTTPException(
                status_code=404,
                detail="No historical data available"
            )

        data["Date"] = pd.to_datetime(data["Date"])
        data = data.sort_values("Date")

        return data

    except HTTPException:
        raise

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"Error loading stock data: {str(error)}"
        )



def check_ticker(ticker: str):

    if ticker not in COMPANIES:
        raise HTTPException(
            status_code=404,
            detail="Company not found"
        )



def create_chart(plot_function, *args):

    try:
        import matplotlib
        matplotlib.use("Agg")

        import matplotlib.pyplot as plt

        plot_function(*args)

        buffer = io.BytesIO()

        plt.savefig(buffer, format="png", bbox_inches="tight")
        buffer.seek(0)

        plt.close("all")

        return StreamingResponse(
            buffer,
            media_type="image/png"
        )

    except Exception as error:
        plt.close("all")

        raise HTTPException(
            status_code=500,
            detail=f"Chart generation error: {str(error)}"
        )

# ============================================================



@router.get("/companies")
def get_companies():

    return COMPANIES



@router.get("/stocks/{ticker}/history")
def get_stock_history(ticker: str):

    check_ticker(ticker)

    data = get_company_data(ticker)

    return {
        "company": COMPANIES[ticker]["name"],
        "ticker": ticker,
        "records": len(data),
        "history": data.to_dict(orient="records")
    }



@router.get("/stocks/{ticker}/prediction")
def get_stock_prediction(ticker: str):

    check_ticker(ticker)

    data = get_company_data(ticker)

    try:
        prediction = predict_stock(data)

        save_predictions(
            COMPANIES[ticker]["name"],
            data,
            prediction
        )

        return {
            "company": COMPANIES[ticker]["name"],
            "ticker": ticker,
            "prediction_days": len(prediction),
            "predictions": [
                {
                    "day": index,
                    "price": float(price)
                }
                for index, price in enumerate(prediction, start=1)
            ]
        }

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"Prediction error: {str(error)}"
        )



@router.get("/stocks/{ticker}/chart/history")
def get_history_chart(ticker: str):

    check_ticker(ticker)

    data = get_company_data(ticker)

    return create_chart(
        plot_history,
        data,
        COMPANIES[ticker]["name"]
    )



@router.get("/stocks/{ticker}/chart/prediction")
def get_prediction_chart(ticker: str):

    check_ticker(ticker)

    data = get_company_data(ticker)
    prediction = predict_stock(data)

    return create_chart(
        plot_prediction,
        data,
        prediction,
        COMPANIES[ticker]["name"]
    )



@router.get("/stocks/{ticker}/chart/combined")
def get_combined_chart(ticker: str):

    check_ticker(ticker)

    data = get_company_data(ticker)
    prediction = predict_stock(data)

    return create_chart(
        plot_combined,
        data,
        prediction,
        COMPANIES[ticker]["name"]
    )



@router.get("/stocks/{ticker}/accuracy")
def get_model_accuracy(ticker: str):

    check_ticker(ticker)

    data = get_company_data(ticker)

    try:
        result = evaluate_model(data)

        return {
            "company": COMPANIES[ticker]["name"],
            "ticker": ticker,
            "accuracy": result
        }

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"Evaluation error: {str(error)}"
        )
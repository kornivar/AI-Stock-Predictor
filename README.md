# AI-Stock-Predictor
A Python-based stock price forecasting and evaluation system that loads historical market data by ticker, generates multi-day business-day price predictions, evaluates forecast accuracy using MAE and RMSE, and visualizes historical trends, forecasts, and backtest results.

The project combines financial data processing, time-series forecasting, error analysis, and data visualization.

# Features

- 2-year daily OHLCV market data retrieval by ticker symbol via `yfinance`

- Index reset, missing-value cleanup, date parsing, and chronological sorting

- Lazy model loading and multi-step stock price forecasting with `amazon/chronos-t5-small`

- Holdout backtesting and accuracy evaluation using MAE and RMSE metrics

- Historical closing price visualization

- Standalone forecast and combined historical-to-forecast charts

- Actual vs. predicted price comparison plots
  
- API server support for serving forecasts and model outputs (WORK IN PROGRESS)

# Technologies

- Python

- yfinance

- PyTorch (`torch`)

- Chronos (`chronos-forecasting`, `amazon/chronos-t5-small`)

- NumPy

- pandas

- matplotlib

- FastAPI

- uvicorn
  
# Forecasting & Evaluation Concept

The system retrieves daily OHLCV market series from `yfinance` and feeds historical closing prices into a pretrained Chronos time-series model to sample probabilistic future trajectories over a configurable prediction horizon.

Error metrics (MAE and RMSE) quantify deviation between predicted and actual prices on test windows, while visualizations expose trend continuity, forecast drift, and model performance.

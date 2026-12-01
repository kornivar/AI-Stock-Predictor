import yfinance as yf


def get_stock_data(ticker):

    stock = yf.Ticker(ticker)

    data = stock.history(
        period="2y",
        interval="1d",
        auto_adjust=False
    )

    data = data[["Open", "High", "Low", "Close", "Volume"]]

    data = data.reset_index()

    data = data.dropna()

    return data

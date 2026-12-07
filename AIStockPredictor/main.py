# import pandas as pd
#
# from data_loader import get_stock_data
# from model.predictor import predict_stock, evaluate_model
# from prediction_storage import (
#     save_predictions,
#     update_actual_prices
# )
# from plot_functions import (
#     plot_history,
#     plot_prediction,
#     plot_combined,
#     show_accuracy_test
# )
#
#
# COMPANIES = {
#     "1": {"name": "Apple", "ticker": "AAPL"},
#     "2": {"name": "Microsoft", "ticker": "MSFT"},
#     "3": {"name": "NVIDIA", "ticker": "NVDA"}
# }
#
#
# def get_company_data(ticker):
#     try:
#         data = get_stock_data(ticker)
#
#         if data.empty:
#             print("No historical data available.")
#             return None
#
#         data["Date"] = pd.to_datetime(data["Date"])
#
#         data = data.sort_values("Date")
#
#         return data
#
#     except Exception as error:
#         print(f"Error loading data: {error}")
#         return None
#
#
# def show_company_menu():
#     print("\n========== STOCK PREDICTOR ==========")
#
#     for key, company in COMPANIES.items():
#         print(
#             f"{key}. {company['name']} "
#             f"({company['ticker']})"
#         )
#
#     print("0. Exit")
#     print("=====================================")
#
#
# def show_graph_menu():
#     print("\n========== GRAPH MENU ==========")
#     print("1. Historical stock prices")
#     print("2. Predicted stock prices")
#     print("3. Historical data + prediction")
#     print("4. Test model accuracy")
#     print("5. Update actual prices in CSV")
#     print("0. Back to company selection")
#     print("================================")
#
#
# def main():
#
#     while True:
#
#         show_company_menu()
#
#         choice = input("\nSelect company: ").strip()
#
#         if choice == "0":
#             print("Program terminated.")
#             break
#
#         if choice not in COMPANIES:
#             print("Invalid choice.")
#             continue
#
#         company = COMPANIES[choice]
#
#         company_name = company["name"]
#         ticker = company["ticker"]
#
#         print(f"\nSelected company: {company_name}")
#
#         data = get_company_data(ticker)
#
#         if data is None:
#             continue
#
#         print(f"Historical records: {len(data)}")
#
#         try:
#             prediction = predict_stock(data)
#
#             print("\nPredicted prices:")
#
#             for index, price in enumerate(prediction, start=1):
#                 print(f"Day {index}: ${price:.2f}")
#
#             save_predictions(
#                 company_name,
#                 data,
#                 prediction
#             )
#
#         except Exception as error:
#             print(f"Prediction error: {error}")
#             continue
#
#         while True:
#
#             show_graph_menu()
#
#             graph_choice = input("\nSelect graph: ").strip()
#
#             if graph_choice == "0":
#                 break
#
#             elif graph_choice == "1":
#                 plot_history(data, company_name)
#
#             elif graph_choice == "2":
#                 plot_prediction(data, prediction, company_name)
#
#             elif graph_choice == "3":
#                 plot_combined(data, prediction, company_name)
#
#             elif graph_choice == "4":
#                 show_accuracy_test(data, company_name)
#
#             elif graph_choice == "5":
#                 update_actual_prices(company_name, data)
#
#             else:
#                 print("Invalid choice.")
#
#
# if __name__ == "__main__":
#     main()

from fastapi import FastAPI
from endpoints import router

app = FastAPI(
    title="Stock Predictor API",
    description="API for stock price prediction using Chronos-T5",
    version="1.0.0"
)

app.include_router(router)


@app.get("/")
def root():
    return {
        "message": "Stock Predictor API is running"
    }
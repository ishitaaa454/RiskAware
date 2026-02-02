"""
Example usage of the educational stock analysis tool.

This demonstrates how to use the analyze_stocks function with different
configurations. Remember: This is for educational purposes only and is NOT
financial advice.
"""

from eduquant_stock_forecaster import analyze_stocks

# Example 1: Tech stocks with 30-day forecast, medium risk tolerance
print("\n" + "="*80)
print("EXAMPLE 1: Tech Stocks - 30 Day Forecast")
print("="*80 + "\n")
analyze_stocks(
    tickers=["AAPL", "MSFT", "GOOGL"],
    horizon_days=30,
    risk_tolerance="medium",
    start_date="2015-01-01",
    use_synthetic_if_needed=True
)

# Example 2: Different sector, longer forecast horizon, low risk tolerance
# Uncomment to run:
# print("\n" + "="*80)
# print("EXAMPLE 2: Financial Stocks - 90 Day Forecast")
# print("="*80 + "\n")
# analyze_stocks(
#     tickers=["JPM", "BAC", "WFC"],
#     horizon_days=90,
#     risk_tolerance="low",
#     start_date="2015-01-01",
#     use_synthetic_if_needed=True
# )

# Example 3: Short-term forecast, high risk tolerance
# Uncomment to run:
# print("\n" + "="*80)
# print("EXAMPLE 3: Short-term Forecast - 5 Days")
# print("="*80 + "\n")
# analyze_stocks(
#     tickers=["TSLA", "NVDA", "AMD"],
#     horizon_days=5,
#     risk_tolerance="high",
#     start_date="2020-01-01",
#     use_synthetic_if_needed=True
# )

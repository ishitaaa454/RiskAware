# RiskAware - Educational Stock Analysis Tool

**⚠️ IMPORTANT DISCLAIMER: This tool is for educational purposes only and is NOT financial advice or a recommendation to buy or sell any security. Past performance is not indicative of future results. For real investment decisions, consult a licensed financial advisor.**

## Overview

This is a quantitative stock analysis tool that provides educational insights into stock price forecasting and risk-adjusted ranking. It follows strict guidelines to ensure it never provides personalized financial advice.

## Features

- **Data Acquisition**: Fetches real market data from Yahoo Finance (via `yfinance`) or falls back to synthetic data for demonstration
- **Statistical Analysis**: Computes historical returns, volatility, and risk-adjusted metrics (Sharpe-like ratio)
- **Price Forecasting**: Simple probabilistic forecasts with confidence intervals using lognormal models
- **Risk-Adjusted Ranking**: Ranks stocks based on historical risk-adjusted returns
- **Educational Focus**: All outputs include clear disclaimers and limitations

## Installation

1. Install Python 3.7 or higher
2. Install required dependencies:

```bash
pip install -r requirements.txt
```

Or install manually:

```bash
pip install yfinance pandas numpy flask
```

## Usage

### Web Interface (Recommended)

The easiest way to use RiskAware is through the modern web interface:

1. Start the Flask web server:

```bash
python app.py
```

2. Open your browser and navigate to:

```
http://localhost:5000
```

3. Enter stock tickers, select forecast horizon and risk tolerance, then click "Analyze Stocks"

The web interface provides:
- **Modern, responsive UI** with gradient design
- **Interactive ticker input** - add/remove stocks easily
- **Real-time analysis** with loading indicators
- **Beautiful results table** with color-coded metrics
- **Risk-adjusted ranking** with highlighted best stock
- **Clear disclaimers** throughout the interface

### Command Line Usage

Edit the `if __name__ == "__main__":` block in `eduquant_stock_forecaster.py`:

```python
tickers = ["AAPL", "MSFT", "GOOGL"]  # Stock tickers to analyze
horizon_days = 30                     # Forecast horizon (e.g., 5, 30, 180 days)
risk_tolerance = "medium"             # "low", "medium", or "high"
start_date = "2015-01-01"             # Start date for historical data
```

Then run:

```bash
python eduquant_stock_forecaster.py
```

### Programmatic Usage

```python
from eduquant_stock_forecaster import analyze_stocks

analyze_stocks(
    tickers=["AAPL", "MSFT", "GOOGL"],
    horizon_days=30,
    risk_tolerance="medium",
    start_date="2015-01-01",
    use_synthetic_if_needed=True
)
```

## Output

The tool provides:

1. **Data Source Information**: Which data source was used and the date range
2. **Summary Table**: Key metrics for each stock including:
   - Current price
   - Forecasted price range (with 95% confidence intervals)
   - Expected return over the forecast horizon
   - Annualized return and volatility
   - Sharpe-like risk-adjusted metric
   - Model evaluation metrics (RMSE)

3. **Ranking**: Stocks ranked by risk-adjusted attractiveness (highest Sharpe-like ratio first)

4. **Interpretation**: Risk-tolerance-specific guidance on how to interpret the results

5. **Limitations**: Clear explanation of what the model ignores and why predictions are uncertain

## Key Limitations

This tool uses **highly simplified models** that:

- Only use historical price data (no fundamentals, news, or macroeconomic factors)
- Assume constant volatility and drift (unrealistic for real markets)
- Ignore transaction costs, taxes, and liquidity constraints
- Cannot reliably predict short-term price movements (which are highly noisy)
- Do not account for company-specific events, industry trends, or market sentiment

**Short-term stock price movements are effectively impossible to predict reliably.** This tool is meant to illustrate basic quantitative concepts, not to guide real investment decisions.

## Data Sources

- **Primary**: Yahoo Finance via `yfinance` library (free, but may be delayed by ~15 minutes)
- **Fallback**: Synthetic data generated using geometric Brownian motion (clearly labeled as such)

## Risk Tolerance Guide

- **Low**: Focus on lower volatility stocks with more stable historical behavior
- **Medium**: Balance between expected return and moderate volatility
- **High**: May tolerate higher volatility for potentially higher returns

## Important Notes

1. **This is NOT financial advice**: The tool explicitly avoids telling users what to buy or sell
2. **Educational purpose only**: Designed to teach quantitative analysis concepts
3. **Consult professionals**: Always speak with a licensed financial advisor before making investment decisions
4. **Diversification**: The tool analyzes individual stocks; real portfolios should be diversified
5. **Past performance ≠ future results**: Historical patterns may not continue

## License

This tool is provided for educational purposes. Use at your own risk. The authors and contributors are not responsible for any financial decisions made based on this tool's output.

## Contributing

If you wish to improve this educational tool, please ensure all contributions maintain:
- Clear educational disclaimers
- No personalized financial advice
- Transparent model limitations
- Ethical use guidelines

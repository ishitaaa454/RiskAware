import numpy as np
import pandas as pd
import yfinance as yf
from datetime import datetime

EDU_DISCLAIMER = (
    "This analysis is for educational purposes only and is not financial advice "
    "or a recommendation to buy or sell any security. Past performance is not "
    "indicative of future results."
)

RISK_FREE_RATE_ANNUAL = 0.03  # 3% assumed risk-free rate for Sharpe-like metric
TRADING_DAYS_PER_YEAR = 252


def fetch_price_data(tickers, start_date="2015-01-01", end_date=None):
    """
    Fetch adjusted daily OHLCV data for given tickers using yfinance.
    Returns a dict: {ticker: DataFrame}.
    """
    if end_date is None:
        end_date = datetime.today().strftime("%Y-%m-%d")

    print(f"Attempting to fetch data from Yahoo Finance via yfinance...")
    try:
        raw = yf.download(
            tickers,
            start=start_date,
            end=end_date,
            group_by="ticker",
            auto_adjust=True,
            progress=False,
        )
    except Exception as e:
        print(f"Data fetch failed: {e}")
        return None

    data = {}
    if isinstance(raw.columns, pd.MultiIndex):
        # Multiple tickers
        for ticker in tickers:
            if ticker not in raw.columns.levels[0]:
                print(f"Warning: No data returned for {ticker}")
                continue
            df = raw[ticker].copy()
            df.index.name = "Date"
            data[ticker] = df
    else:
        # Single ticker
        ticker = tickers[0] if isinstance(tickers, (list, tuple)) else tickers
        df = raw.copy()
        df.index.name = "Date"
        data[ticker] = df

    if not data:
        return None

    print(f"Data successfully fetched for: {list(data.keys())}")
    return data


def generate_synthetic_data(tickers, start_date="2015-01-01", end_date=None):
    """
    Generate synthetic daily price data using a simple geometric Brownian motion model.
    Very rough demonstration only.
    """
    if end_date is None:
        end_date = datetime.today().strftime("%Y-%m-%d")

    dates = pd.date_range(start=start_date, end=end_date, freq="B")  # business days
    n_days = len(dates)
    data = {}

    rng = np.random.default_rng(seed=42)

    for ticker in tickers:
        # Randomize parameters per ticker
        mu_annual = rng.normal(0.07, 0.05)    # mean ~7% annual
        sigma_annual = rng.uniform(0.15, 0.35)  # volatility 15–35%
        mu_daily = mu_annual / TRADING_DAYS_PER_YEAR
        sigma_daily = sigma_annual / np.sqrt(TRADING_DAYS_PER_YEAR)

        # Simulate log returns
        eps = rng.normal(0, 1, size=n_days)
        log_rets = (mu_daily - 0.5 * sigma_daily**2) + sigma_daily * eps
        prices = 100 * np.exp(np.cumsum(log_rets))  # start around 100

        df = pd.DataFrame(index=dates)
        df["Close"] = prices
        # Create simple OHLCV around Close
        df["Open"] = df["Close"] * (1 + rng.normal(0, 0.001, size=n_days))
        df["High"] = df[["Open", "Close"]].max(axis=1) * (1 + 0.002)
        df["Low"] = df[["Open", "Close"]].min(axis=1) * (1 - 0.002)
        df["Volume"] = rng.integers(1e5, 5e5, size=n_days)

        data[ticker] = df

    print(
        "Using synthetic example data only (no real market data). "
        "Do NOT use this for real investment decisions."
    )
    return data


def compute_return_stats(price_series):
    """
    Given a Series of adjusted closing prices, compute:
    - daily log returns
    - annualized return
    - annualized volatility
    - Sharpe-like ratio
    """
    log_rets = np.log(price_series / price_series.shift(1)).dropna()
    if len(log_rets) < 2:
        return None

    mu_daily = log_rets.mean()
    sigma_daily = log_rets.std(ddof=1)

    mu_annual = mu_daily * TRADING_DAYS_PER_YEAR
    sigma_annual = sigma_daily * np.sqrt(TRADING_DAYS_PER_YEAR)

    # Simple Sharpe-like ratio
    excess_return = mu_annual - RISK_FREE_RATE_ANNUAL
    sharpe_like = excess_return / sigma_annual if sigma_annual > 0 else np.nan

    return {
        "log_returns": log_rets,
        "mu_daily": mu_daily,
        "sigma_daily": sigma_daily,
        "mu_annual": mu_annual,
        "sigma_annual": sigma_annual,
        "sharpe_like": sharpe_like,
    }


def simple_lognormal_forecast(last_price, mu_daily, sigma_daily, horizon_days, conf=0.95):
    """
    Simple lognormal forecast assuming constant daily drift and volatility.
    Returns expected price and a symmetric lognormal confidence band.
    """
    if horizon_days <= 0:
        return {
            "expected_price": float(last_price),
            "lower_price": float(last_price),
            "upper_price": float(last_price),
        }

    mean_h = mu_daily * horizon_days
    std_h = sigma_daily * np.sqrt(horizon_days)

    z = 1.96 if conf == 0.95 else 1.96  # for now only 95%

    expected_factor = np.exp(mean_h)
    lower_factor = np.exp(mean_h - z * std_h)
    upper_factor = np.exp(mean_h + z * std_h)

    return {
        "expected_price": float(last_price * expected_factor),
        "lower_price": float(last_price * lower_factor),
        "upper_price": float(last_price * upper_factor),
    }


def evaluate_naive_one_day_ahead(price_series, window=60):
    """
    Very simple backtest: predict each day's price as previous day's close
    over the last `window` days. Returns RMSE.
    """
    if len(price_series) < window + 1:
        return {"rmse": np.nan, "n": 0}

    tail = price_series.tail(window + 1)
    actual = tail[1:]
    preds = tail.shift(1)[1:]
    rmse = np.sqrt(((actual - preds) ** 2).mean())

    return {"rmse": float(rmse), "n": len(actual)}


def analyze_stocks(tickers, horizon_days=30, risk_tolerance="medium",
                   start_date="2015-01-01", use_synthetic_if_needed=True):
    """
    Main entry point:
    - Fetches or synthesizes data
    - Computes stats, forecasts
    - Ranks on risk-adjusted (Sharpe-like) basis
    - Prints results and interpretation
    """
    print("=" * 80)
    print("Quantitative Stock Analysis (Educational Only)")
    print("=" * 80)
    print(EDU_DISCLAIMER)
    print()

    # 1. Get data
    data = fetch_price_data(tickers, start_date=start_date)
    synthetic_used = False

    if data is None and use_synthetic_if_needed:
        data = generate_synthetic_data(tickers, start_date=start_date)
        synthetic_used = True
    elif data is None:
        print("No data available and synthetic generation disabled.")
        return

    print()

    # 2. Analyze each ticker
    rows = []
    for ticker, df in data.items():
        if "Close" not in df.columns or df["Close"].dropna().empty:
            print(f"Skipping {ticker}: no usable close price data.")
            continue

        close = df["Close"].dropna()
        stats = compute_return_stats(close)
        if stats is None:
            print(f"Skipping {ticker}: insufficient data for returns.")
            continue

        last_price = float(close.iloc[-1])

        # Forecast
        forecast = simple_lognormal_forecast(
            last_price,
            stats["mu_daily"],
            stats["sigma_daily"],
            horizon_days=horizon_days,
            conf=0.95,
        )

        # Naive evaluation
        eval_res = evaluate_naive_one_day_ahead(close, window=60)

        row = {
            "Ticker": ticker,
            "Last Price": last_price,
            "Forecast Horizon (days)": horizon_days,
            "Expected Price": forecast["expected_price"],
            "Lower 95%": forecast["lower_price"],
            "Upper 95%": forecast["upper_price"],
            "Expected Return %": 100 * (
                forecast["expected_price"] / last_price - 1
            ),
            "Annual Return %": 100 * stats["mu_annual"],
            "Annual Volatility %": 100 * stats["sigma_annual"],
            "Sharpe-like": stats["sharpe_like"],
            "Naive RMSE (last 60d)": eval_res["rmse"],
            "Eval N": eval_res["n"],
        }
        rows.append(row)

    if not rows:
        print("No valid tickers to analyze.")
        return

    results = pd.DataFrame(rows)
    results_sorted = results.sort_values(by="Sharpe-like", ascending=False)

    # 3. Print tabular summary
    pd.set_option("display.float_format", lambda x: f"{x:,.4f}")
    print("Summary (sorted by Sharpe-like risk-adjusted measure):")
    print(results_sorted.to_string(index=False))
    print()

    # 4. Interpretation by risk tolerance
    print("-" * 80)
    print("Interpretation (under highly simplified assumptions)")
    print("-" * 80)

    best = results_sorted.iloc[0]
    print(
        f"On a purely historical and highly simplified, risk-adjusted basis, "
        f"{best['Ticker']} appears most attractive among the compared stocks "
        f"(highest Sharpe-like value in this sample)."
    )

    print()
    print("However, this does NOT mean you should invest in it.")
    print("Key limitations of this analysis include:")
    print("  - It uses only historical prices (no fundamentals, news, or macro data).")
    print("  - The lognormal forecast is a very rough statistical model.")
    print("  - Short-term price movements are noisy and hard to predict.")
    print("  - Transaction costs, taxes, liquidity, and your personal situation are ignored.")
    print()

    risk_tol = risk_tolerance.lower()
    if risk_tol == "low":
        print("Risk tolerance: LOW")
        print(
            "Someone with low risk tolerance might prefer stocks with lower annual "
            "volatility and more stable historical behavior, even if expected returns "
            "are somewhat lower. They might focus on the bottom half of the volatility "
            "column and be cautious about large forecast ranges."
        )
    elif risk_tol == "high":
        print("Risk tolerance: HIGH")
        print(
            "Someone with high risk tolerance might be more comfortable with higher "
            "volatility and wider forecast ranges if they believe the potential upside "
            "justifies the risk. They might pay closer attention to higher expected "
            "returns, while still considering drawdown risk."
        )
    else:
        print("Risk tolerance: MEDIUM")
        print(
            "Someone with medium risk tolerance might look for a balance between "
            "reasonable expected return and moderate volatility, perhaps focusing "
            "on stocks with mid-range volatility and decent Sharpe-like values."
        )

    print()
    print(EDU_DISCLAIMER)
    if synthetic_used:
        print(
            "NOTE: Synthetic data was used, so all numbers are purely illustrative "
            "and should not be used for any real investment decision."
        )


if __name__ == "__main__":
    # Example usage:
    # Replace tickers, horizon, and risk_tolerance as desired.
    tickers = ["AAPL", "MSFT", "GOOGL"]
    horizon_days = 30
    risk_tolerance = "medium"  # "low", "medium", or "high"
    start_date = "2015-01-01"

    analyze_stocks(
        tickers=tickers,
        horizon_days=horizon_days,
        risk_tolerance=risk_tolerance,
        start_date=start_date,
        use_synthetic_if_needed=True,
    )

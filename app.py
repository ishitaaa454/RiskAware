"""
Flask web application for educational stock analysis.
"""
from flask import Flask, render_template, request, jsonify
from eduquant_stock_forecaster import (
    fetch_price_data,
    generate_synthetic_data,
    compute_return_stats,
    simple_lognormal_forecast,
    evaluate_naive_one_day_ahead,
    EDU_DISCLAIMER,
)
import pandas as pd

app = Flask(__name__)


def analyze_stocks_web(tickers, horizon_days=30, risk_tolerance="medium",
                       start_date="2015-01-01", use_synthetic_if_needed=True):
    """
    Web-friendly version that returns data instead of printing.
    Returns dict with results and metadata.
    """
    # 1. Get data
    data = fetch_price_data(tickers, start_date=start_date)
    synthetic_used = False
    data_source = "Yahoo Finance (via yfinance)"
    date_range = None

    if data is None and use_synthetic_if_needed:
        data = generate_synthetic_data(tickers, start_date=start_date)
        synthetic_used = True
        data_source = "Synthetic (for demonstration only)"
    elif data is None:
        return {
            "error": "No data available and synthetic generation disabled.",
            "success": False
        }

    # Get date range from first ticker
    if data:
        first_ticker = list(data.keys())[0]
        first_df = data[first_ticker]
        if not first_df.empty:
            date_range = {
                "start": first_df.index[0].strftime("%Y-%m-%d"),
                "end": first_df.index[-1].strftime("%Y-%m-%d")
            }

    # 2. Analyze each ticker
    rows = []
    for ticker, df in data.items():
        if "Close" not in df.columns or df["Close"].dropna().empty:
            continue

        close = df["Close"].dropna()
        stats = compute_return_stats(close)
        if stats is None:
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
            "Last Price": round(last_price, 2),
            "Forecast Horizon (days)": horizon_days,
            "Expected Price": round(forecast["expected_price"], 2),
            "Lower 95%": round(forecast["lower_price"], 2),
            "Upper 95%": round(forecast["upper_price"], 2),
            "Expected Return %": round(100 * (forecast["expected_price"] / last_price - 1), 2),
            "Annual Return %": round(100 * stats["mu_annual"], 2),
            "Annual Volatility %": round(100 * stats["sigma_annual"], 2),
            "Sharpe-like": round(stats["sharpe_like"], 4) if not pd.isna(stats["sharpe_like"]) else None,
            "Naive RMSE (last 60d)": round(eval_res["rmse"], 2) if not pd.isna(eval_res["rmse"]) else None,
            "Eval N": eval_res["n"],
        }
        rows.append(row)

    if not rows:
        return {
            "error": "No valid tickers to analyze.",
            "success": False
        }

    results = pd.DataFrame(rows)
    results_sorted = results.sort_values(by="Sharpe-like", ascending=False)

    # Get best stock for interpretation
    best = results_sorted.iloc[0].to_dict()

    # Risk tolerance interpretation
    risk_tol = risk_tolerance.lower()
    if risk_tol == "low":
        risk_interpretation = (
            "Someone with low risk tolerance might prefer stocks with lower annual "
            "volatility and more stable historical behavior, even if expected returns "
            "are somewhat lower. They might focus on the bottom half of the volatility "
            "column and be cautious about large forecast ranges."
        )
    elif risk_tol == "high":
        risk_interpretation = (
            "Someone with high risk tolerance might be more comfortable with higher "
            "volatility and wider forecast ranges if they believe the potential upside "
            "justifies the risk. They might pay closer attention to higher expected "
            "returns, while still considering drawdown risk."
        )
    else:
        risk_interpretation = (
            "Someone with medium risk tolerance might look for a balance between "
            "reasonable expected return and moderate volatility, perhaps focusing "
            "on stocks with mid-range volatility and decent Sharpe-like values."
        )

    return {
        "success": True,
        "data_source": data_source,
        "date_range": date_range,
        "synthetic_used": synthetic_used,
        "results": results_sorted.to_dict("records"),
        "best_stock": best,
        "risk_tolerance": risk_tolerance,
        "risk_interpretation": risk_interpretation,
        "disclaimer": EDU_DISCLAIMER,
    }


@app.route("/")
def index():
    """Main page."""
    return render_template("index.html")


@app.route("/api/analyze", methods=["POST"])
def analyze():
    """API endpoint for stock analysis."""
    try:
        data = request.get_json()
        tickers = data.get("tickers", [])
        horizon_days = int(data.get("horizon_days", 30))
        risk_tolerance = data.get("risk_tolerance", "medium")
        start_date = data.get("start_date", "2015-01-01")

        if not tickers:
            return jsonify({"error": "No tickers provided", "success": False}), 400

        # Clean tickers (uppercase, remove spaces)
        tickers = [t.upper().strip() for t in tickers if t.strip()]

        if not tickers:
            return jsonify({"error": "No valid tickers provided", "success": False}), 400

        result = analyze_stocks_web(
            tickers=tickers,
            horizon_days=horizon_days,
            risk_tolerance=risk_tolerance,
            start_date=start_date,
            use_synthetic_if_needed=True,
        )

        return jsonify(result)

    except Exception as e:
        return jsonify({
            "error": f"Analysis failed: {str(e)}",
            "success": False
        }), 500


if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=5000)

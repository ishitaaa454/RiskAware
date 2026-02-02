# Quick Start Guide

## 🚀 Get Started in 3 Steps

### Step 1: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 2: Start the Web Server

```bash
python app.py
```

### Step 3: Open Your Browser

Navigate to: **http://localhost:5000**

## 📊 Using the Web Interface

1. **Add Stock Tickers**: Type a ticker symbol (e.g., AAPL) and click "Add"
2. **Select Forecast Horizon**: Choose how many days ahead to forecast (5, 30, 60, 90, or 180 days)
3. **Choose Risk Tolerance**: Select Low, Medium, or High
4. **Set Start Date**: Choose the historical data start date (default: 2015-01-01)
5. **Click "Analyze Stocks"**: Wait for the analysis to complete

## 📈 Understanding the Results

- **Rank**: Stocks are ranked by Sharpe-like ratio (risk-adjusted return)
- **Expected Price**: Forecasted price at the end of the horizon
- **Price Range**: 95% confidence interval (likely price range)
- **Expected Return %**: Projected return over the forecast period
- **Annual Return %**: Historical average annual return
- **Volatility %**: Historical price volatility (risk measure)
- **Sharpe-like**: Risk-adjusted metric (higher is better)

## ⚠️ Important Reminders

- This tool is for **educational purposes only**
- It is **NOT financial advice**
- Results are based on simplified models
- Always consult a licensed financial advisor for real investment decisions

## 🐛 Troubleshooting

**Port already in use?**
- Change the port in `app.py` (line 183): `app.run(debug=True, host="0.0.0.0", port=5001)`

**Data fetch fails?**
- The tool will automatically use synthetic data for demonstration
- Check your internet connection for real data

**Module not found errors?**
- Make sure all dependencies are installed: `pip install -r requirements.txt`

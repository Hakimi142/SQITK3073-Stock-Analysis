import yfinance as yf
import pandas as pd
import matplotlib.pyplot as plt

# ==============================================================================
# 1. CONFIGURATION & CONFIG SETTINGS
# ==============================================================================
pd.options.display.float_format = '{:,.2f}'.format

TICKERS = ['1155.KL', '1295.KL', '1023.KL', '5347.KL', '5225.KL']
STOCK_NAMES = {
    '1155.KL': 'Maybank',
    '1295.KL': 'Public Bank',
    '1023.KL': 'CIMB Group',
    '5347.KL': 'Tenaga Nasional',
    '5225.KL': 'IHH Healthcare'
}
CAPITAL_PER_STOCK = 1000.0

# ==============================================================================
# 2. DATA ACQUISITION & CLEANING
# ==============================================================================
print("Fetching live data from Bursa Malaysia via Yahoo Finance...")
raw_data = yf.download(TICKERS, period='1mo')

close_data = raw_data['Close'].ffill()

# ==============================================================================
# 3. ANALYSIS & PORTFOLIO CALCULATIONS (Question 1)
# ==============================================================================
analysis_records = []

for ticker in TICKERS:
    ticker_series = close_data[ticker].dropna()
    yesterday_price = float(ticker_series.iloc[-2])
    today_price = float(ticker_series.iloc[-1])
    
    daily_return = today_price - yesterday_price
    shares_bought = CAPITAL_PER_STOCK / yesterday_price
    estimated_total_return = shares_bought * daily_return
    return_percentage = (estimated_total_return / CAPITAL_PER_STOCK) * 100
    
    analysis_records.append({
        'Ticker': ticker,
        'Stock Name': STOCK_NAMES[ticker],
        'Yesterday Closing Price': yesterday_price,
        'Today Closing Price': today_price,
        'Daily Return': daily_return,
        'Shares Purchased': shares_bought,
        'Estimated Total Return': estimated_total_return,
        'Return Percentage': return_percentage
    })

df_portfolio = pd.DataFrame(analysis_records)

print("\n" + "="*40 + "\nQUESTION 1: COMPLETE PORTFOLIO DATAFRAME\n" + "="*40)
print(df_portfolio.to_string(index=False))

# ==============================================================================
# 4. DATA SLICING & FILTERING (Question 2a)
# ==============================================================================
portfolio_summary = df_portfolio[[
    'Ticker', 
    'Yesterday Closing Price', 
    'Today Closing Price', 
    'Estimated Total Return', 
    'Return Percentage'
]].copy()

portfolio_summary.columns = [
    'Ticker', 
    'Previous Closing Price', 
    'Latest Closing Price', 
    'Estimated Total Return', 
    'Return Percentage'
]

print("\n" + "="*40 + "\nQUESTION 2(a): SLICED PORTFOLIO SUMMARY\n" + "="*40)
print(portfolio_summary.to_string(index=False))

# ==============================================================================
# 5. AGGREGATION & GROUPBY ANALYSIS (Question 2b)
# ==============================================================================
def classify_performance(ret):
    """Categorizes stock yield segments cleanly."""
    if ret < 0:
        return 'Negative Return'
    elif 0 <= ret <= 2:
        return 'Moderate Return'
    else:
        return 'High Return'

df_portfolio['Performance Category'] = df_portfolio['Return Percentage'].apply(classify_performance)

groupby_summary = df_portfolio.groupby('Performance Category')['Estimated Total Return'].mean().reset_index()

print("\n" + "="*40 + "\nQUESTION 2(b): GROUPBY PERFORMANCE SUMMARY\n" + "="*40)
print(groupby_summary.to_string(index=False))

# ==============================================================================
# 6. DATA VISUALIZATION (Question 3)
# ==============================================================================
plt.rcParams['font.sans-serif'] = 'Arial'
plt.rcParams['font.family'] = 'sans-serif'

plt.figure(figsize=(11, 5.5))
for ticker in TICKERS:
    plt.plot(close_data.index, close_data[ticker], label=STOCK_NAMES[ticker], marker='o', markersize=3, linewidth=1.5)

plt.title('Bursa Malaysia: Closing Price Trend (Past 1 Month)', fontsize=12, fontweight='bold', pad=15)
plt.xlabel('Trading Date', fontsize=10, labelpad=10)
plt.ylabel('Closing Price (RM)', fontsize=10, labelpad=10)
plt.legend(loc='upper left', frameon=True, facecolor='white', edgecolor='none')
plt.grid(True, linestyle=':', alpha=0.5, color='gray')
plt.tight_layout()
plt.savefig('chart1_price_trend.png', dpi=300)
plt.show()

plt.figure(figsize=(9, 5.5))
bar_colors = ['#d9534f' if x < 0 else '#5cb85c' for x in df_portfolio['Return Percentage']]

bars = plt.bar(df_portfolio['Stock Name'], df_portfolio['Return Percentage'], color=bar_colors, alpha=0.85, width=0.55)

plt.title('Portfolio Yield Comparison (Return %)', fontsize=12, fontweight='bold', pad=15)
plt.xlabel('Asset Group Counter', fontsize=10, labelpad=10)
plt.ylabel('Return Percentage (%)', fontsize=10, labelpad=10)
plt.axhline(0, color='black', linewidth=0.8, linestyle='-')
plt.grid(axis='y', linestyle=':', alpha=0.5, color='gray')

for bar in bars:
    yval = bar.get_height()
    va_dir = 'bottom' if yval >= 0 else 'top'
    plt.text(bar.get_x() + bar.get_width()/2.0, yval, f"{yval:+.2f}%", ha='center', va=va_dir, fontsize=9, fontweight='bold')

plt.tight_layout()
plt.savefig('chart2_performance_comparison.png', dpi=300)
plt.show()
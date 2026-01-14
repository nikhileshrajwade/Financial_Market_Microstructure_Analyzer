# Financial Market Microstructure Analyzer

import yfinance as yf
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

# DATA DOWNLOAD
def data_download():
    global df
    df = yf.download(
    tickers=ticker,
    interval=interval,
    period=period
    )
def stock_data():
    global stock_name, interval, period, df, ticker, tp
    print("Enter the Stock Name like:")
    stock_name = input("(TITAN,ITC,ITI): ").upper()
    ticker = stock_name+".NS"
    ch = int(input("""Which time interval you want:
1. Interaday
2. Daily
3. Monthly
4. Custom Date
"""))
    if ch == 1:
        tp = "Intraday"
        interval = input("""Enter interval in minutes or hours as mentioned: 
        [1m, 2m, 5m, 15m, 30m, 60m, 90m, 1h, 4h]:  """)
        period = "1d"
        data_download()
        df = df.reset_index() 
        df["Date"] = df["Datetime"]
    elif ch == 2:
        tp = "Daily"
        interval = "1d"
        period = input('''Enter Time Period (Duration) in month or years as mentioned: 
        [1mo, 2mo, 3mo......] or [1y, 2y, 3y....]:  ''')
        data_download()
    elif ch == 3:
        tp = "Monthly"
        interval = "1mo"
        period = input('''Enter Time Period (Duration) in years as mentioned: 
        [1y, 2y, 3y....]:  ''')
        data_download()
    elif ch == 4:
        tp = "Daily"
        start_date = input("Enter the start date in YYYY-MM-DD format: ")
        end_date = input("Enter the end date in YYYY-MM-DD format: ")
        df = yf.download(ticker, start=start_date, end=end_date, interval = "1d")

stock_data()
print(f"\n--- Raw {tp} Data ---\n")
print(df.head())

# SAVE DATA TO CSV
df.to_csv("stock_data.csv")

# DATA PREPROCESSING

# Reset index
df.reset_index(inplace=True)

# Calculate intraday returns
df["Return"] = df["Close"].pct_change()

# Rolling standard deviation (volatility)
window = 20
df["Rolling_Volatility"] = df["Return"].rolling(window).std()

close_price = df["Close"].squeeze()
volume_data = df["Volume"].squeeze()

# Correlation value
price_volume_corr = close_price.corr(volume_data)
print("\nPrice-Volume Correlation:", price_volume_corr)

# Simple moving averages
df["MA_Short"] = df["Close"].rolling(10).mean()
df["MA_Long"] = df["Close"].rolling(30).mean()

# Cumulative returns
df["Cumulative_Return"] = (1 + df["Return"]).cumprod()

# Rolling peak
df["Peak"] = df["Cumulative_Return"].cummax()

# Drawdown
df["Drawdown"] = (df["Cumulative_Return"] - df["Peak"]) / df["Peak"]

plt.figure(figsize=(14, 16))

plt.suptitle(
    f"{stock_name} Stock Details",
    fontsize=16,
    fontweight="bold"
)
 
# 1. Close Price Trend
 
plt.subplot(3, 2, 1)
plt.plot(df["Date"], close_price)
plt.title("Intraday Close Price")
plt.xlabel("Time")
plt.ylabel("Price")

 
# 2. Rolling Volatility
 
plt.subplot(3, 2, 2)
plt.plot(df["Date"], df["Rolling_Volatility"])
plt.title("Volatility Clustering (Rolling Std Dev)")
plt.xlabel("Time")
plt.ylabel("Volatility")

# 3. Price vs Volume

plt.subplot(3, 2, 3)
plt.scatter(volume_data, close_price)
plt.title("Price vs Volume")
plt.xlabel("Volume")
plt.ylabel("Price")

# 4. Moving Average Crossover

plt.subplot(3, 2, 4)
plt.plot(df["Date"], close_price, label="Price")
plt.plot(df["Date"], df["MA_Short"], label="Short MA")
plt.plot(df["Date"], df["MA_Long"], label="Long MA")
plt.legend()
plt.title("Moving Average Crossover")
plt.xlabel("Time")
plt.ylabel("Price")

# 5. Intraday Return Distribution

plt.subplot(3, 2, 5)
plt.hist(df["Return"].dropna(), bins=50)
plt.title("Intraday Return Distribution")
plt.xlabel("Return")
plt.ylabel("Frequency")

# 6. Drawdown Analysis

plt.subplot(3, 2, 6)
plt.plot(df["Date"], df["Drawdown"])
plt.title("Drawdown Curve")
plt.xlabel("Time")
plt.ylabel("Drawdown")

plt.tight_layout()
plt.show()


print("\nMaximum Drawdown:", df["Drawdown"].min())

# 9. FINAL DATA PREVIEW

print("\n--- Final Processed Data ---\n")
print(df.tail())

print("\nProject Execution Completed Successfully!")

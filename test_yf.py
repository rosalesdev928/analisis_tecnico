import yfinance as yf

ticker = "AAPL"  # Apple
data = yf.download(ticker, period="6mo", interval="1d")

print(data.head())
print("\nFilas totales:", len(data))

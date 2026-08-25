import akshare as ak 
import pandas as pd

df = ak.stock_zh_a_hist(
    symbol="000001",
    period="daily",
    start_date="20200101",
    end_date="20250801",
    adjust="qfq",
)

print(df.shape)
print(df.tail())
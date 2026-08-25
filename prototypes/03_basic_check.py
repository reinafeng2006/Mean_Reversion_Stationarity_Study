import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"

df = pd.read_csv(DATA_DIR / "pingan_bank_daily.csv", parse_dates=["date"])
df = df.sort_values("date").reset_index(drop=True)

print("基本信息:")
print(f"样本量: {len(df)}")
print(f"起始日期: {df['date'].min()}")
print(f"结束日期: {df['date'].max()}")
print()

print("缺失值检查:")
print(df.isna().sum())
print()

print("日收益率简单描述:")
df["return"] = df["close"].pct_change()
print(df["return"].describe())
print()

print("价格区间:")
print(f"最低收盘价: {df['close'].min()}")
print(f"最高收盘价: {df['close'].max()}")
print(f"最新收盘价: {df['close'].iloc[-1]}")
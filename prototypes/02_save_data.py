import time
import akshare as ak
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
DATA_DIR.mkdir(exist_ok=True)

SAVE_PATH = DATA_DIR / "pingan_bank_daily.csv"

if SAVE_PATH.exists():
    df = pd.read_csv(SAVE_PATH, parse_dates=["date"])
    print("本地数据已存在，直接读取")
    print(f"样本量: {len(df)}")
    print(f"时间范围: {df['date'].min()} 至 {df['date'].max()}")
else:
    df = None
    for attempt in range(1, 6):
        try:
            print(f"尝试第 {attempt} 次下载数据（新浪源）...")
            df = ak.stock_zh_a_daily(
                symbol="sz000001",
                start_date="20200101",
                end_date="20250801",
                adjust="qfq",
            )
            print("下载成功")
            break
        except Exception as e:
            print(f"第 {attempt} 次失败: {type(e).__name__}")
            if attempt < 5:
                print("等待 5 秒后重试...")
                time.sleep(5)
            else:
                print("新浪源多次尝试仍失败")

    if df is None:
        raise SystemExit("本次未能获取数据，请稍后重试。")

    # 新浪源字段整理
    df = df.rename(columns={
        "date": "date",
        "open": "open",
        "high": "high",
        "low": "low",
        "close": "close",
        "volume": "volume",
    })

    keep_cols = ["date", "open", "high", "low", "close", "volume"]
    df = df[keep_cols].copy()

    df["date"] = pd.to_datetime(df["date"])
    df = df.sort_values("date").reset_index(drop=True)

    df.to_csv(SAVE_PATH, index=False, encoding="utf-8-sig")
    print(f"数据已保存: {SAVE_PATH}")

print(df.tail(3))
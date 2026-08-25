import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
OUTPUT_DIR = BASE_DIR / "output"
OUTPUT_DIR.mkdir(exist_ok=True)

df = pd.read_csv(DATA_DIR / "pingan_bank_daily.csv", parse_dates=["date"])

fig, ax = plt.subplots(figsize=(12, 5))
ax.plot(df["date"], df["close"], linewidth=1.2, color="#1f3b73")
ax.set_title("Ping An Bank Daily Close Price", fontsize=14)
ax.set_xlabel("Date")
ax.set_ylabel("Close Price")
ax.grid(True, alpha=0.25)
fig.tight_layout()

save_path = OUTPUT_DIR / "price_plot.png"
fig.savefig(save_path, dpi=150)
print(f"图片已保存: {save_path}")
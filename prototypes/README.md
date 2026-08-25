# Prototype AKShare workflow

This directory preserves the four scripts used to establish the initial
single-stock AKShare workflow. Their contents are intentionally unchanged.

- `01_data_check.py`: initial Eastmoney-interface request.
- `02_save_data.py`: initial Sina-interface request and local CSV cache.
- `03_basic_check.py`: basic inspection of the cached CSV.
- `04_price_plot.py`: prototype price plot.

The scripts resolve `data/` and `output/` relative to this directory, so their
original cached input and figure are preserved in those subdirectories. These
files are historical examples, not the production research pipeline. New data
code belongs in `src/data/`, and notebooks remain inspection/analysis tools.

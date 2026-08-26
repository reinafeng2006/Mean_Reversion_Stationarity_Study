"""Download and validate daily China A-share prices from Sina via AKShare.

Sina and ``qfq`` are explicit prototype conventions. The resulting histories
are not asserted to be production-quality, survivorship-free, or point-in-time
adjusted. Provider availability is separate from economic-universe membership
and from future walk-forward eligibility.
"""

from __future__ import annotations

import logging
import re
import time
from collections.abc import Iterable
from pathlib import Path
from typing import Any

import akshare as ak
import pandas as pd

LOGGER = logging.getLogger(__name__)

PROVIDER = "sina"
ADJUSTMENT = "qfq"
SINA_OPEN_END_DATE = "21000118"
DEFAULT_OUTPUT_DIR = Path("data/raw/prices/sina")

REQUIRED_PRICE_COLUMNS = [
    "date",
    "ticker",
    "open",
    "high",
    "low",
    "close",
    "volume",
    "amount",
    "provider",
    "adjustment",
]
OUTPUT_COLUMNS = [
    "date",
    "ticker",
    "open",
    "high",
    "low",
    "close",
    "volume",
    "amount",
    "outstanding_share",
    "turnover",
    "provider",
    "adjustment",
]

_TICKER_PATTERN = re.compile(r"^(?P<code>\d{6})\.(?P<exchange>SZ|SH)$")
_COLUMN_ALIASES = {
    "日期": "date",
    "date": "date",
    "开盘": "open",
    "open": "open",
    "最高": "high",
    "high": "high",
    "最低": "low",
    "low": "low",
    "收盘": "close",
    "close": "close",
    "成交量": "volume",
    "volume": "volume",
    "成交额": "amount",
    "amount": "amount",
    "outstanding_share": "outstanding_share",
    "turnover": "turnover",
}


class PriceDataValidationError(ValueError):
    """Raised when downloaded price observations fail required checks."""

    def __init__(self, issues: list[str]) -> None:
        self.issues = issues
        super().__init__("; ".join(issues))


def ticker_to_akshare_symbol(ticker: str, *, provider: str = PROVIDER) -> str:
    """Convert ``000001.SZ``/``600519.SH`` to Sina's prefixed symbol."""

    if provider != PROVIDER:
        raise ValueError(f"Unsupported provider {provider!r}; only 'sina' is allowed")
    normalized = str(ticker).strip().upper()
    match = _TICKER_PATTERN.fullmatch(normalized)
    if match is None:
        raise ValueError(
            f"Invalid A-share ticker {ticker!r}; expected '000001.SZ' or '600519.SH'."
        )
    return f"{match.group('exchange').lower()}{match.group('code')}"


def _normalize_date(value: Any, field_name: str) -> pd.Timestamp:
    try:
        result = pd.Timestamp(value).normalize()
    except (TypeError, ValueError) as exc:
        raise ValueError(f"Invalid {field_name}: {value!r}") from exc
    if pd.isna(result):
        raise ValueError(f"Invalid {field_name}: {value!r}")
    return result


def _akshare_date(value: pd.Timestamp) -> str:
    return value.strftime("%Y%m%d")


def normalize_price_frame(
    raw: pd.DataFrame,
    *,
    ticker: str,
    provider: str = PROVIDER,
    adjustment: str = ADJUSTMENT,
) -> pd.DataFrame:
    """Standardize a Sina response without filling, dropping, or merging rows."""

    if provider != PROVIDER:
        raise ValueError(f"Unsupported provider {provider!r}; only 'sina' is allowed")
    if adjustment != ADJUSTMENT:
        raise ValueError(
            f"Unsupported adjustment {adjustment!r}; prototype convention is 'qfq'"
        )
    if raw is None or raw.empty:
        raise PriceDataValidationError(["AKShare Sina returned no rows"])

    source = raw.copy()
    if "date" not in source.columns and "日期" not in source.columns:
        source = source.reset_index()
        first_column = source.columns[0]
        if str(first_column) in {"index", "日期"}:
            source.rename(columns={first_column: "date"}, inplace=True)
    renamed = source.rename(
        columns={
            column: _COLUMN_ALIASES.get(str(column), str(column))
            for column in source.columns
        }
    )
    required_source = ["date", "open", "high", "low", "close", "volume", "amount"]
    missing_columns = [
        column for column in required_source if column not in renamed.columns
    ]
    if missing_columns:
        raise PriceDataValidationError(
            [f"AKShare Sina response is missing required columns: {missing_columns}"]
        )

    renamed.insert(1, "ticker", ticker)
    renamed["provider"] = provider
    renamed["adjustment"] = adjustment
    renamed["date"] = pd.to_datetime(renamed["date"], errors="coerce")
    numeric_columns = [
        column
        for column in [
            "open",
            "high",
            "low",
            "close",
            "volume",
            "amount",
            "outstanding_share",
            "turnover",
        ]
        if column in renamed.columns
    ]
    for column in numeric_columns:
        renamed[column] = pd.to_numeric(renamed[column], errors="coerce")

    known = [column for column in OUTPUT_COLUMNS if column in renamed.columns]
    extras = [column for column in renamed.columns if column not in known]
    result = renamed[known + extras].sort_values("date").reset_index(drop=True)
    validate_price_data(result)
    return result


def validate_price_data(frame: pd.DataFrame) -> None:
    """Raise with all detected violations; never fill or drop observations."""

    issues: list[str] = []
    missing_columns = [
        column for column in REQUIRED_PRICE_COLUMNS if column not in frame.columns
    ]
    if missing_columns:
        raise PriceDataValidationError([f"missing output columns: {missing_columns}"])

    invalid_dates = int(frame["date"].isna().sum())
    if invalid_dates:
        issues.append(f"{invalid_dates} missing or invalid dates")
    duplicate_dates = int(frame["date"].duplicated(keep=False).sum())
    if duplicate_dates:
        issues.append(f"{duplicate_dates} rows have duplicate dates")

    price_columns = ["open", "high", "low", "close"]
    for column in price_columns:
        missing = int(frame[column].isna().sum())
        if missing:
            issues.append(f"{missing} rows have missing {column} prices")
    non_positive = int((frame[price_columns] <= 0).any(axis=1).sum())
    if non_positive:
        issues.append(f"{non_positive} rows have non-positive prices")
    for column in ["volume", "amount"]:
        missing = int(frame[column].isna().sum())
        if missing:
            issues.append(f"{missing} rows have missing {column}")
    if not frame["provider"].eq(PROVIDER).all():
        issues.append("provider metadata is not uniformly 'sina'")
    if not frame["adjustment"].eq(ADJUSTMENT).all():
        issues.append("adjustment metadata is not uniformly 'qfq'")
    if issues:
        raise PriceDataValidationError(issues)


def _status(
    ticker: str,
    *,
    success: bool,
    cached: bool = False,
    rows: int = 0,
    start_date: str | None = None,
    end_date: str | None = None,
    error: str | None = None,
    elapsed_seconds: float = 0.0,
) -> dict[str, Any]:
    return {
        "ticker": ticker,
        "provider": PROVIDER,
        "adjustment": ADJUSTMENT,
        "success": success,
        "cached": cached,
        "rows": rows,
        "start_date": start_date,
        "end_date": end_date,
        "error": error,
        "elapsed_seconds": round(elapsed_seconds, 3),
    }


def _existing_file_status(
    path: Path,
    *,
    ticker: str,
    requested_start: pd.Timestamp,
    requested_end: pd.Timestamp | None,
    elapsed_seconds: float,
) -> dict[str, Any] | None:
    if not path.exists():
        return None
    try:
        existing = pd.read_parquet(path)
        validate_price_data(existing)
        dates = pd.to_datetime(existing["date"], errors="coerce")
        covers_start = bool(not dates.empty and dates.min() <= requested_start)
        covers_end = bool(requested_end is None or dates.max() >= requested_end)
        if covers_start and covers_end:
            LOGGER.info("Skipping %s; valid Sina/qfq cache is reusable", ticker)
            return _status(
                ticker,
                success=True,
                cached=True,
                rows=len(existing),
                start_date=dates.min().date().isoformat(),
                end_date=dates.max().date().isoformat(),
                elapsed_seconds=elapsed_seconds,
            )
    except (OSError, ValueError, TypeError, KeyError) as exc:
        LOGGER.warning("Could not reuse existing file %s: %s", path, exc)
    return None


def download_stock_daily(
    ticker: str,
    start_date: Any = "2015-01-01",
    end_date: Any | None = None,
    *,
    provider: str = PROVIDER,
    adjustment: str = ADJUSTMENT,
    output_dir: str | Path = DEFAULT_OUTPUT_DIR,
    force: bool = False,
    max_retries: int = 3,
    backoff_seconds: float = 5.0,
) -> dict[str, Any]:
    """Download, validate, and atomically persist one Sina daily history.

    ``end_date=None`` requests Sina's open-ended maximum and retains every
    observation returned through the endpoint's latest available trading date.
    A valid existing Parquet is a cache hit for open-ended requests; use
    ``force=True`` when intentionally refreshing it later.
    """

    started = time.perf_counter()
    normalized_ticker = str(ticker).strip().upper()
    try:
        if provider != PROVIDER:
            raise ValueError(
                "provider must be explicitly 'sina'; no fallback is allowed"
            )
        if adjustment != ADJUSTMENT:
            raise ValueError("adjustment must be 'qfq' for the prototype")
        symbol = ticker_to_akshare_symbol(normalized_ticker, provider=provider)
        requested_start = _normalize_date(start_date, "start_date")
        requested_end = (
            None if end_date is None else _normalize_date(end_date, "end_date")
        )
        if requested_end is not None and requested_start > requested_end:
            raise ValueError("start_date must be on or before end_date")
        if max_retries < 1:
            raise ValueError("max_retries must be at least 1")
        if backoff_seconds < 0:
            raise ValueError("backoff_seconds cannot be negative")

        destination = Path(output_dir) / f"{normalized_ticker}.parquet"
        if not force:
            cached = _existing_file_status(
                destination,
                ticker=normalized_ticker,
                requested_start=requested_start,
                requested_end=requested_end,
                elapsed_seconds=time.perf_counter() - started,
            )
            if cached is not None:
                return cached

        raw = None
        last_error: Exception | None = None
        for attempt in range(1, max_retries + 1):
            try:
                raw = ak.stock_zh_a_daily(
                    symbol=symbol,
                    start_date=_akshare_date(requested_start),
                    end_date=(
                        SINA_OPEN_END_DATE
                        if requested_end is None
                        else _akshare_date(requested_end)
                    ),
                    adjust=adjustment,
                )
                break
            # AKShare/provider failures cross HTTP, parsing, and dataframe layers;
            # retry and record the ticker-level failure instead of aborting the batch.
            except Exception as exc:  # noqa: BLE001
                last_error = exc
                LOGGER.warning(
                    "Sina download failed for %s (attempt %s/%s): %s",
                    normalized_ticker,
                    attempt,
                    max_retries,
                    exc,
                )
                if attempt < max_retries:
                    time.sleep(backoff_seconds * (2 ** (attempt - 1)))
        if raw is None:
            raise RuntimeError(
                f"Sina failed after {max_retries} attempts: {last_error}"
            )

        result = normalize_price_frame(
            raw,
            ticker=normalized_ticker,
            provider=provider,
            adjustment=adjustment,
        )
        destination.parent.mkdir(parents=True, exist_ok=True)
        temporary = destination.with_suffix(".tmp.parquet")
        result.to_parquet(temporary, index=False)
        temporary.replace(destination)

        dates = result["date"]
        return _status(
            normalized_ticker,
            success=True,
            rows=len(result),
            start_date=dates.min().date().isoformat(),
            end_date=dates.max().date().isoformat(),
            elapsed_seconds=time.perf_counter() - started,
        )
    except Exception as exc:
        LOGGER.exception("Daily-price download failed for %s", normalized_ticker)
        return _status(
            normalized_ticker,
            success=False,
            error=str(exc),
            elapsed_seconds=time.perf_counter() - started,
        )


def download_stock_daily_batch(
    tickers: Iterable[str],
    start_date: Any = "2015-01-01",
    end_date: Any | None = None,
    *,
    delay_seconds: float = 5.0,
    **kwargs: Any,
) -> list[dict[str, Any]]:
    """Download tickers sequentially, pacing requests and continuing failures."""

    if delay_seconds < 0:
        raise ValueError("delay_seconds cannot be negative")
    ticker_list = list(tickers)
    statuses = []
    for position, ticker in enumerate(ticker_list):
        status = download_stock_daily(
            ticker,
            start_date=start_date,
            end_date=end_date,
            **kwargs,
        )
        statuses.append(status)
        if not status["success"]:
            LOGGER.error("Batch item failed: %s: %s", ticker, status["error"])
        if position < len(ticker_list) - 1:
            time.sleep(delay_seconds)
    return statuses

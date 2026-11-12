"""Tests de la caché de precios de `data.py`, sin red: la descarga se sustituye por un doble."""

import os
import time

import pandas as pd
import pytest

import data


def _frame(value: float) -> pd.DataFrame:
    index = pd.bdate_range("2024-01-01", periods=3)
    return pd.DataFrame({"AAA": [value] * 3, "BBB": [value * 2] * 3}, index=index)


@pytest.fixture
def cache_dir(tmp_path, monkeypatch):
    """Redirige la carpeta de caché a un directorio temporal: nunca se toca data/ real."""
    monkeypatch.setattr(data, "DATA_DIR", tmp_path)
    return tmp_path


def _make_stale(path) -> None:
    """Envejece el fichero dos días, más que CACHE_MAX_AGE."""
    two_days_ago = time.time() - 2 * 24 * 3600
    os.utime(path, (two_days_ago, two_days_ago))


def test_a_fresh_cache_is_used_without_downloading(cache_dir, monkeypatch):
    _frame(1.0).to_csv(cache_dir / "prices.csv")
    monkeypatch.setattr(data, "download_prices", lambda *a, **k: pytest.fail("no debe descargar"))

    prices = data.load_or_download_prices(["AAA", "BBB"])

    assert prices["AAA"].tolist() == [1.0, 1.0, 1.0]


def test_a_stale_cache_triggers_a_new_download_and_is_overwritten(cache_dir, monkeypatch):
    _frame(1.0).to_csv(cache_dir / "prices.csv")
    _make_stale(cache_dir / "prices.csv")
    monkeypatch.setattr(data, "download_prices", lambda tickers, period="3y": _frame(9.0))

    prices = data.load_or_download_prices(["AAA", "BBB"])

    assert prices["AAA"].tolist() == [9.0, 9.0, 9.0]
    assert pd.read_csv(cache_dir / "prices.csv", index_col=0)["AAA"].tolist() == [9.0, 9.0, 9.0]


def test_a_fresh_cache_missing_a_ticker_is_not_enough(cache_dir, monkeypatch):
    _frame(1.0)[["AAA"]].to_csv(cache_dir / "prices.csv")
    monkeypatch.setattr(data, "download_prices", lambda tickers, period="3y": _frame(9.0))

    prices = data.load_or_download_prices(["AAA", "BBB"])

    assert list(prices.columns) == ["AAA", "BBB"]
    assert prices["BBB"].tolist() == [18.0, 18.0, 18.0]


def test_a_failed_download_falls_back_to_the_stale_cache(cache_dir, monkeypatch):
    _frame(1.0).to_csv(cache_dir / "prices.csv")
    _make_stale(cache_dir / "prices.csv")

    def failing_download(tickers, period="3y"):
        raise ConnectionError("yfinance caído")

    monkeypatch.setattr(data, "download_prices", failing_download)

    prices = data.load_or_download_prices(["AAA", "BBB"])

    assert prices["AAA"].tolist() == [1.0, 1.0, 1.0]


def test_a_failed_download_without_any_cache_raises(cache_dir, monkeypatch):
    def failing_download(tickers, period="3y"):
        raise ConnectionError("yfinance caído")

    monkeypatch.setattr(data, "download_prices", failing_download)

    with pytest.raises(ConnectionError):
        data.load_or_download_prices(["AAA", "BBB"])

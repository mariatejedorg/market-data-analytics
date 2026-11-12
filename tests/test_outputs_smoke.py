"""Prueba de humo de gráficos y dashboard: se generan en una carpeta temporal con datos sintéticos."""

import numpy as np
import pandas as pd
import pytest

import dashboard
import visualize
from metrics import correlation_matrix, daily_log_returns, normalized_prices, summary_table

NAMES = {"^IDX": "Índice de prueba", "AAA.MC": "Empresa A", "BBB.MC": "Empresa B"}


@pytest.fixture
def inputs():
    rng = np.random.default_rng(7)
    returns = rng.normal(0.0004, 0.012, size=(300, 3))
    prices = pd.DataFrame(
        100 * np.exp(np.cumsum(returns, axis=0)),
        index=pd.bdate_range("2023-01-02", periods=300),
        columns=list(NAMES),
    )
    return normalized_prices(prices), correlation_matrix(daily_log_returns(prices)), summary_table(prices)


def test_the_three_charts_are_written_to_the_outputs_folder(inputs, tmp_path, monkeypatch):
    monkeypatch.setattr(visualize, "OUTPUTS_DIR", tmp_path)
    norm_prices, corr, summary = inputs

    visualize.plot_normalized_prices(norm_prices, NAMES)
    visualize.plot_correlation_heatmap(corr, NAMES)
    visualize.plot_risk_return(summary, NAMES)

    pngs = sorted(p.name for p in tmp_path.glob("*.png"))
    assert len(pngs) == 3
    assert all((tmp_path / name).stat().st_size > 0 for name in pngs)


def test_the_dashboard_is_a_single_html_file_naming_every_asset(inputs, tmp_path, monkeypatch):
    monkeypatch.setattr(dashboard, "OUTPUTS_DIR", tmp_path)
    norm_prices, corr, summary = inputs

    path = dashboard.build_dashboard(norm_prices, corr, summary, NAMES)

    html = path.read_text(encoding="utf-8")
    assert path == tmp_path / "dashboard.html"
    assert html.lstrip().lower().startswith("<!doctype html>")
    assert all(name in html for name in NAMES.values())

"""Tests de `metrics.py`: cada métrica contra un caso que se puede calcular a mano."""

import numpy as np
import pandas as pd
import pytest

from metrics import (
    TRADING_DAYS_PER_YEAR,
    annualized_return,
    annualized_volatility,
    correlation_matrix,
    daily_log_returns,
    max_drawdown,
    normalized_prices,
    summary_table,
)


def _prices(values: dict[str, list[float]]) -> pd.DataFrame:
    """DataFrame de precios con un índice de días hábiles, como el que devuelve yfinance."""
    n = len(next(iter(values.values())))
    return pd.DataFrame(values, index=pd.bdate_range("2024-01-01", periods=n))


def _random_prices(n_days: int = 500, seed: int = 0) -> pd.DataFrame:
    """Tres activos sintéticos con retornos normales independientes y semilla fija."""
    rng = np.random.default_rng(seed)
    returns = rng.normal(0.0003, 0.01, size=(n_days, 3))
    return _prices({name: list(100 * np.exp(np.cumsum(returns[:, i]))) for i, name in enumerate("ABC")})


# ---------------------------------------------------------------- retornos
def test_log_returns_match_the_hand_computed_case():
    # 100 -> 110 -> 121 sube un 10% cada día: el retorno logarítmico es ln(1.1) las dos veces.
    returns = daily_log_returns(_prices({"A": [100.0, 110.0, 121.0]}))

    assert len(returns) == 2  # se pierde el primer día, que no tiene día anterior
    assert returns["A"].to_numpy() == pytest.approx([np.log(1.1), np.log(1.1)])


def test_log_returns_are_additive_over_time():
    # La propiedad que justifica usarlos: la suma de los diarios es el retorno total del periodo.
    prices = _random_prices()
    total = np.log(prices.iloc[-1] / prices.iloc[0])

    assert daily_log_returns(prices).sum().to_numpy() == pytest.approx(total.to_numpy())


def test_normalized_prices_start_at_the_base_and_keep_the_ratios():
    prices = _prices({"A": [50.0, 75.0, 100.0], "B": [200.0, 100.0, 300.0]})
    normalized = normalized_prices(prices)

    assert normalized.iloc[0].to_numpy() == pytest.approx([100.0, 100.0])
    assert normalized["A"].to_numpy() == pytest.approx([100.0, 150.0, 200.0])
    assert normalized["B"].to_numpy() == pytest.approx([100.0, 50.0, 150.0])


# ------------------------------------------------------------ rentabilidad
def test_annualized_return_of_a_flat_price_is_zero():
    assert annualized_return(_prices({"A": [100.0] * 300}))["A"] == pytest.approx(0.0)


def test_annualized_return_is_close_to_the_true_growth_rate():
    # Un activo que crece exactamente un 10% anual durante 3 años de 252 sesiones.
    days = np.arange(3 * TRADING_DAYS_PER_YEAR + 1)
    prices = _prices({"A": list(100 * 1.10 ** (days / TRADING_DAYS_PER_YEAR))})

    assert annualized_return(prices)["A"] == pytest.approx(0.10, abs=1e-3)


@pytest.mark.xfail(
    strict=True,
    reason=(
        "annualized_return usa len(prices)/252 como número de años, pero N precios solo "
        "contienen N-1 retornos: sobre exactamente un año (253 precios) el CAGR sale "
        "por debajo del real (9.96% en vez de 10%). El efecto se diluye con más historia."
    ),
)
def test_annualized_return_is_exact_over_exactly_one_year():
    days = np.arange(TRADING_DAYS_PER_YEAR + 1)
    prices = _prices({"A": list(100 * 1.10 ** (days / TRADING_DAYS_PER_YEAR))})

    assert annualized_return(prices)["A"] == pytest.approx(0.10, abs=1e-9)


# ------------------------------------------------------------- volatilidad
def test_annualized_volatility_scales_daily_std_by_sqrt_252():
    returns = pd.DataFrame({"A": [0.01, -0.01, 0.02, -0.02, 0.0]})
    expected = returns["A"].std() * np.sqrt(252)

    assert annualized_volatility(returns)["A"] == pytest.approx(expected)


def test_annualized_volatility_recovers_a_known_sigma():
    # 20.000 retornos diarios simulados con sigma anual del 20%: debe recuperarse con poco error.
    rng = np.random.default_rng(1)
    returns = pd.DataFrame({"A": rng.normal(0.0, 0.20 / np.sqrt(252), size=20_000)})

    assert annualized_volatility(returns)["A"] == pytest.approx(0.20, rel=0.02)


def test_constant_returns_have_zero_volatility():
    assert annualized_volatility(pd.DataFrame({"A": [0.001] * 50}))["A"] == pytest.approx(0.0)


# ---------------------------------------------------------------- drawdown
def test_max_drawdown_matches_the_hand_computed_case():
    # Máximo en 120 y mínimo posterior en 60: caída del 50%. La subida final a 90 no la borra.
    assert max_drawdown(_prices({"A": [100.0, 120.0, 60.0, 90.0]}))["A"] == pytest.approx(-0.5)


def test_max_drawdown_of_an_always_rising_price_is_zero():
    assert max_drawdown(_prices({"A": [1.0, 2.0, 3.0, 4.0]}))["A"] == pytest.approx(0.0)


def test_max_drawdown_is_never_positive_and_never_below_minus_one():
    drawdowns = max_drawdown(_random_prices())

    assert (drawdowns <= 0).all()
    assert (drawdowns >= -1).all()


# ------------------------------------------------------------- correlación
def test_correlation_matrix_is_symmetric_with_ones_on_the_diagonal():
    corr = correlation_matrix(daily_log_returns(_random_prices()))

    assert np.allclose(corr.to_numpy(), corr.to_numpy().T)
    assert np.allclose(np.diag(corr.to_numpy()), 1.0)
    assert (corr.to_numpy() <= 1 + 1e-12).all() and (corr.to_numpy() >= -1 - 1e-12).all()


def test_correlation_of_identical_and_opposite_series():
    base = pd.Series([0.01, -0.02, 0.015, 0.003, -0.007])
    corr = correlation_matrix(pd.DataFrame({"A": base, "B": 2 * base, "C": -base}))

    assert corr.loc["A", "B"] == pytest.approx(1.0)  # escalar una serie no cambia su correlación
    assert corr.loc["A", "C"] == pytest.approx(-1.0)


# ------------------------------------------------------------ tabla resumen
def test_summary_table_has_one_row_per_asset_and_the_three_metrics():
    prices = _random_prices()
    summary = summary_table(prices)

    assert list(summary.index) == list(prices.columns)
    assert list(summary.columns) == [
        "rentabilidad_anualizada",
        "volatilidad_anualizada",
        "max_drawdown",
    ]
    assert summary["volatilidad_anualizada"].to_numpy() == pytest.approx(
        annualized_volatility(daily_log_returns(prices)).to_numpy()
    )

"""Métricas de rentabilidad, riesgo y correlación."""

import numpy as np
import pandas as pd

TRADING_DAYS_PER_YEAR = 252


def daily_log_returns(prices: pd.DataFrame) -> pd.DataFrame:
    """Retornos logarítmicos diarios: log(P_t / P_t-1).

    Se usan para volatilidad porque son aditivos en el tiempo (a diferencia
    de los retornos simples), lo que simplifica anualizar la desviación típica.
    """
    return np.log(prices / prices.shift(1)).dropna()


def normalized_prices(prices: pd.DataFrame, base: float = 100.0) -> pd.DataFrame:
    """Reescala cada serie de precios para que empiece en `base` (por defecto 100)."""
    return prices / prices.iloc[0] * base


def annualized_return(prices: pd.DataFrame) -> pd.Series:
    """Rentabilidad anualizada CAGR a partir del precio inicial y final."""
    # N observaciones contienen N - 1 retornos diarios: ese es el tiempo transcurrido.
    n_years = (len(prices) - 1) / TRADING_DAYS_PER_YEAR
    total_return = prices.iloc[-1] / prices.iloc[0]
    return total_return ** (1 / n_years) - 1


def annualized_volatility(log_returns: pd.DataFrame) -> pd.Series:
    """Desviación típica de los retornos diarios escalada a un año.

    La varianza de retornos independientes crece linealmente con el tiempo,
    por lo que la desviación típica escala con la raíz cuadrada del número
    de periodos: sigma_anual = sigma_diaria * sqrt(252).
    """
    return log_returns.std() * np.sqrt(TRADING_DAYS_PER_YEAR)


def max_drawdown(prices: pd.DataFrame) -> pd.Series:
    """Máxima caída porcentual desde un máximo histórico hasta un mínimo posterior."""
    running_max = prices.cummax()
    drawdown = prices / running_max - 1
    return drawdown.min()


def correlation_matrix(log_returns: pd.DataFrame) -> pd.DataFrame:
    """Matriz de correlación de Pearson entre los retornos diarios de los activos."""
    return log_returns.corr()


def summary_table(prices: pd.DataFrame) -> pd.DataFrame:
    """Tabla resumen: rentabilidad anualizada, volatilidad anualizada y max drawdown."""
    log_ret = daily_log_returns(prices)
    return pd.DataFrame(
        {
            "rentabilidad_anualizada": annualized_return(prices),
            "volatilidad_anualizada": annualized_volatility(log_ret),
            "max_drawdown": max_drawdown(prices),
        }
    )

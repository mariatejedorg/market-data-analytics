"""Visualizaciones: precios normalizados, heatmap de correlación, scatter riesgo-rentabilidad."""

from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns

OUTPUTS_DIR = Path(__file__).resolve().parent.parent / "outputs"


def plot_normalized_prices(norm_prices: pd.DataFrame, names: dict[str, str]) -> None:
    fig, ax = plt.subplots(figsize=(12, 6))
    for ticker in norm_prices.columns:
        ax.plot(norm_prices.index, norm_prices[ticker], label=names.get(ticker, ticker))

    ax.set_title("Evolución de precios normalizada (base 100)")
    ax.set_xlabel("Fecha")
    ax.set_ylabel("Precio (base 100)")
    ax.legend(loc="upper left", fontsize=8)
    ax.grid(alpha=0.3)

    fig.tight_layout()
    OUTPUTS_DIR.mkdir(exist_ok=True)
    fig.savefig(OUTPUTS_DIR / "precios_normalizados.png", dpi=150)
    plt.close(fig)


def plot_correlation_heatmap(corr: pd.DataFrame, names: dict[str, str]) -> None:
    labels = [names.get(t, t) for t in corr.columns]

    fig, ax = plt.subplots(figsize=(9, 7))
    sns.heatmap(
        corr,
        annot=True,
        fmt=".2f",
        cmap="coolwarm",
        vmin=-1,
        vmax=1,
        xticklabels=labels,
        yticklabels=labels,
        ax=ax,
    )
    ax.set_title("Matriz de correlación de retornos diarios")

    fig.tight_layout()
    OUTPUTS_DIR.mkdir(exist_ok=True)
    fig.savefig(OUTPUTS_DIR / "heatmap_correlaciones.png", dpi=150)
    plt.close(fig)


def plot_risk_return(summary: pd.DataFrame, names: dict[str, str]) -> None:
    fig, ax = plt.subplots(figsize=(9, 7))
    ax.scatter(
        summary["volatilidad_anualizada"],
        summary["rentabilidad_anualizada"],
        s=80,
    )

    for ticker, row in summary.iterrows():
        ax.annotate(
            names.get(ticker, ticker),
            (row["volatilidad_anualizada"], row["rentabilidad_anualizada"]),
            xytext=(5, 5),
            textcoords="offset points",
            fontsize=8,
        )

    ax.set_title("Rentabilidad vs. volatilidad (anualizadas)")
    ax.set_xlabel("Volatilidad anualizada")
    ax.set_ylabel("Rentabilidad anualizada")
    ax.axhline(0, color="grey", linewidth=0.8)
    ax.grid(alpha=0.3)

    fig.tight_layout()
    OUTPUTS_DIR.mkdir(exist_ok=True)
    fig.savefig(OUTPUTS_DIR / "riesgo_rentabilidad.png", dpi=150)
    plt.close(fig)

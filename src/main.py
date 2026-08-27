"""Punto de entrada: descarga datos, calcula métricas y genera las visualizaciones."""

from dashboard import build_dashboard
from data import TICKERS, load_or_download_prices
from metrics import correlation_matrix, daily_log_returns, normalized_prices, summary_table
from visualize import plot_correlation_heatmap, plot_normalized_prices, plot_risk_return


def main() -> None:
    tickers = list(TICKERS.keys())
    prices = load_or_download_prices(tickers)

    log_returns = daily_log_returns(prices)
    summary = summary_table(prices)
    corr = correlation_matrix(log_returns)
    norm_prices = normalized_prices(prices)

    print("\n=== Resumen por activo ===")
    print(summary.rename(index=TICKERS).round(4))

    print("\n=== Matriz de correlación ===")
    print(corr.rename(index=TICKERS, columns=TICKERS).round(2))

    plot_normalized_prices(norm_prices, TICKERS)
    plot_correlation_heatmap(corr, TICKERS)
    plot_risk_return(summary, TICKERS)
    dashboard_path = build_dashboard(norm_prices, corr, summary, TICKERS)

    print(f"\nGráficos guardados en outputs/ (dashboard interactivo: {dashboard_path})")


if __name__ == "__main__":
    main()

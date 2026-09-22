"""Dashboard HTML interactivo con Plotly: un único archivo autocontenido en outputs/."""

from datetime import datetime
from pathlib import Path

import pandas as pd
import plotly.graph_objects as go
import plotly.io as pio

OUTPUTS_DIR = Path(__file__).resolve().parent.parent / "outputs"

# --- Paleta -----------------------------------------------------------------
# Orden categórico fijo (nunca se reordena por rentabilidad/volatilidad: la
# identidad de cada activo va ligada a su color, no a su posición en el ranking).
CATEGORICAL = ["#2a78d6", "#eb6834", "#1baf7a", "#eda100", "#e87ba4", "#008300", "#4a3aa7", "#e34948"]
BLUE, RED = "#2a78d6", "#e34948"
GRAY_MID = "#f0efec"

SURFACE = "#fcfcfb"
PAGE_PLANE = "#f9f9f7"
INK_PRIMARY = "#0b0b0b"
INK_SECONDARY = "#52514e"
INK_MUTED = "#898781"
GRIDLINE = "#e1e0d9"
BASELINE = "#c3c2b7"
GOOD = "#006300"
CRITICAL = "#d03b3b"
BORDER = "rgba(11,11,11,0.10)"

FONT_FAMILY = 'system-ui, -apple-system, "Segoe UI", sans-serif'


def _is_index(ticker: str) -> bool:
    return ticker.startswith("^")


def _color_map(tickers: list[str]) -> dict[str, str]:
    """Asigna un color categórico fijo a cada acción; los índices van aparte
    (línea de referencia discontinua en tinta secundaria, no un color más)."""
    stocks = [t for t in tickers if not _is_index(t)]
    colors = {t: CATEGORICAL[i % len(CATEGORICAL)] for i, t in enumerate(stocks)}
    for t in tickers:
        if _is_index(t):
            colors[t] = INK_SECONDARY
    return colors


def _base_layout(title: str, **extra) -> dict:
    layout = dict(
        title=dict(text=title, font=dict(family=FONT_FAMILY, size=15, color=INK_PRIMARY)),
        font=dict(family=FONT_FAMILY, size=12, color=INK_SECONDARY),
        paper_bgcolor=SURFACE,
        plot_bgcolor=SURFACE,
        legend=dict(font=dict(color=INK_SECONDARY, size=11), bgcolor="rgba(0,0,0,0)"),
        margin=dict(l=50, r=30, t=50, b=40),
    )
    layout.update(extra)
    return layout


def _axis(**extra) -> dict:
    axis = dict(
        gridcolor=GRIDLINE,
        gridwidth=1,
        linecolor=BASELINE,
        tickfont=dict(color=INK_MUTED, size=11),
        title_font=dict(color=INK_SECONDARY, size=12),
        zeroline=False,
    )
    axis.update(extra)
    return axis


def _normalized_prices_figure(norm_prices: pd.DataFrame, names: dict[str, str]) -> go.Figure:
    colors = _color_map(list(norm_prices.columns))
    fig = go.Figure()

    for ticker in norm_prices.columns:
        is_idx = _is_index(ticker)
        fig.add_trace(
            go.Scatter(
                x=norm_prices.index,
                y=norm_prices[ticker],
                mode="lines",
                name=names.get(ticker, ticker),
                line=dict(
                    color=colors[ticker],
                    width=2.5 if is_idx else 2,
                    dash="dash" if is_idx else "solid",
                ),
                hovertemplate="%{y:.1f}<extra>%{fullData.name}</extra>",
            )
        )

    fig.update_layout(
        **_base_layout(
            "Evolución de precios normalizada (base 100)",
            xaxis=_axis(),
            yaxis=_axis(title="Precio (base 100)"),
            hovermode="x unified",
            hoverlabel=dict(bgcolor=SURFACE, font=dict(color=INK_PRIMARY, family=FONT_FAMILY)),
        )
    )
    return fig


def _correlation_heatmap_figure(corr: pd.DataFrame, names: dict[str, str]) -> go.Figure:
    labels = [names.get(t, t) for t in corr.columns]
    colorscale = [[0.0, BLUE], [0.5, GRAY_MID], [1.0, RED]]

    fig = go.Figure(
        data=go.Heatmap(
            z=corr.values,
            x=labels,
            y=labels,
            zmin=-1,
            zmax=1,
            colorscale=colorscale,
            text=corr.round(2).values,
            texttemplate="%{text}",
            textfont=dict(size=11),
            hovertemplate="%{y} × %{x}: %{z:.2f}<extra></extra>",
            colorbar=dict(
                title=dict(text="Correlación", font=dict(color=INK_SECONDARY, size=11)),
                tickfont=dict(color=INK_MUTED, size=10),
                outlinewidth=0,
            ),
        )
    )
    fig.update_layout(
        **_base_layout(
            "Matriz de correlación de retornos diarios",
            xaxis=_axis(side="bottom"),
            yaxis=_axis(autorange="reversed"),
        )
    )
    return fig


def _risk_return_figure(summary: pd.DataFrame, names: dict[str, str]) -> go.Figure:
    stocks = summary[~summary.index.map(_is_index)]
    indices = summary[summary.index.map(_is_index)]

    fig = go.Figure()
    fig.add_trace(
        go.Scatter(
            x=stocks["volatilidad_anualizada"],
            y=stocks["rentabilidad_anualizada"],
            mode="markers+text",
            name="Acción individual",
            text=[names.get(t, t) for t in stocks.index],
            textposition="top center",
            textfont=dict(color=INK_SECONDARY, size=11),
            marker=dict(size=11, color=BLUE, line=dict(width=2, color=SURFACE)),
            hovertemplate="%{text}<br>Rent.: %{y:.1%}<br>Vol.: %{x:.1%}<extra></extra>",
        )
    )
    fig.add_trace(
        go.Scatter(
            x=indices["volatilidad_anualizada"],
            y=indices["rentabilidad_anualizada"],
            mode="markers+text",
            name="Índice de referencia",
            text=[names.get(t, t) for t in indices.index],
            textposition="top center",
            textfont=dict(color=INK_SECONDARY, size=11),
            marker=dict(size=12, symbol="diamond", color=INK_SECONDARY, line=dict(width=2, color=SURFACE)),
            hovertemplate="%{text}<br>Rent.: %{y:.1%}<br>Vol.: %{x:.1%}<extra></extra>",
        )
    )

    fig.update_layout(
        **_base_layout(
            "Rentabilidad vs. volatilidad (anualizadas)",
            xaxis=_axis(title="Volatilidad anualizada", tickformat=".0%"),
            yaxis=_axis(title="Rentabilidad anualizada", tickformat=".0%"),
        )
    )
    fig.add_hline(y=0, line_color=BASELINE, line_width=1)
    return fig


def _delta_html(value: float) -> str:
    color = GOOD if value >= 0 else CRITICAL
    arrow = "▲" if value >= 0 else "▼"
    return f'<span style="color:{color}; font-variant-numeric: tabular-nums;">{arrow} {value * 100:+.1f}%</span>'


def _summary_table_html(summary: pd.DataFrame, names: dict[str, str]) -> str:
    rows = []
    for ticker, row in summary.iterrows():
        label = names.get(ticker, ticker)
        badge = "índice" if _is_index(ticker) else "acción"
        rows.append(
            f"<tr>"
            f'<td class="asset-cell">{label}<span class="badge">{badge}</span></td>'
            f'<td class="num">{_delta_html(row["rentabilidad_anualizada"])}</td>'
            f'<td class="num">{row["volatilidad_anualizada"] * 100:.1f}%</td>'
            f'<td class="num">{row["max_drawdown"] * 100:.1f}%</td>'
            f"</tr>"
        )
    return (
        '<table class="summary-table"><thead><tr>'
        "<th>Activo</th><th>Rentabilidad anualizada</th><th>Volatilidad anualizada</th><th>Max drawdown</th>"
        "</tr></thead><tbody>" + "".join(rows) + "</tbody></table>"
    )


def _stat_tile(label: str, value: str, sublabel: str) -> str:
    return f"""<div class="tile">
  <div class="tile-label">{label}</div>
  <div class="tile-value">{value}</div>
  <div class="tile-sublabel">{sublabel}</div>
</div>"""


def _kpi_tiles_html(summary: pd.DataFrame, corr: pd.DataFrame, names: dict[str, str]) -> str:
    best_return = summary["rentabilidad_anualizada"].idxmax()
    worst_return = summary["rentabilidad_anualizada"].idxmin()
    most_volatile = summary["volatilidad_anualizada"].idxmax()

    risk_adj = summary["rentabilidad_anualizada"] / summary["volatilidad_anualizada"]
    best_risk_adj = risk_adj.idxmax()

    mask = ~pd.DataFrame(
        [[i == j for j in range(len(corr))] for i in range(len(corr))], index=corr.index, columns=corr.columns
    )
    avg_corr = corr.where(mask).stack().mean()

    tiles = [
        _stat_tile(
            "Mejor rentabilidad anualizada",
            f'{summary.loc[best_return, "rentabilidad_anualizada"] * 100:+.1f}%',
            names.get(best_return, best_return),
        ),
        _stat_tile(
            "Peor rentabilidad anualizada",
            f'{summary.loc[worst_return, "rentabilidad_anualizada"] * 100:+.1f}%',
            names.get(worst_return, worst_return),
        ),
        _stat_tile(
            "Mayor volatilidad anualizada",
            f'{summary.loc[most_volatile, "volatilidad_anualizada"] * 100:.1f}%',
            names.get(most_volatile, most_volatile),
        ),
        _stat_tile(
            "Mejor ratio rentabilidad/riesgo",
            f'{risk_adj.loc[best_risk_adj]:.2f}×',
            names.get(best_risk_adj, best_risk_adj),
        ),
        _stat_tile(
            "Correlación media entre activos",
            f"{avg_corr:.2f}",
            "de la cesta completa",
        ),
    ]
    return '<div class="tiles">' + "".join(tiles) + "</div>"


def build_dashboard(
    norm_prices: pd.DataFrame,
    corr: pd.DataFrame,
    summary: pd.DataFrame,
    names: dict[str, str],
) -> Path:
    """Genera outputs/dashboard.html: cabecera, KPIs, tabla y 3 gráficos interactivos."""
    prices_html = pio.to_html(
        _normalized_prices_figure(norm_prices, names),
        full_html=False,
        include_plotlyjs="cdn",
        config={"displaylogo": False},
    )
    heatmap_html = pio.to_html(
        _correlation_heatmap_figure(corr, names),
        full_html=False,
        include_plotlyjs=False,
        config={"displaylogo": False},
    )
    scatter_html = pio.to_html(
        _risk_return_figure(summary, names),
        full_html=False,
        include_plotlyjs=False,
        config={"displaylogo": False},
    )
    table_html = _summary_table_html(summary, names)
    tiles_html = _kpi_tiles_html(summary, corr, names)

    n_assets = len(norm_prices.columns)
    date_start = norm_prices.index.min().strftime("%b %Y")
    date_end = norm_prices.index.max().strftime("%b %Y")

    run_timestamp = datetime.now().strftime("%d/%m/%Y %H:%M")

    page = f"""<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Proyecto 1 — Análisis de Datos de Mercado</title>
<style>
  :root {{
    --surface: {SURFACE};
    --page-plane: {PAGE_PLANE};
    --ink-primary: {INK_PRIMARY};
    --ink-secondary: {INK_SECONDARY};
    --ink-muted: {INK_MUTED};
    --gridline: {GRIDLINE};
    --border: {BORDER};
    --accent: {BLUE};
  }}
  * {{ box-sizing: border-box; }}
  body {{
    font-family: {FONT_FAMILY};
    margin: 0;
    background: var(--page-plane);
    color: var(--ink-primary);
  }}
  .wrap {{ max-width: 1080px; margin: 0 auto; padding: 0 24px 64px; }}

  .hero {{
    background: linear-gradient(135deg, #16305e 0%, #2a78d6 100%);
    color: #ffffff;
    padding: 48px 24px 40px;
    margin-bottom: 28px;
  }}
  .hero-inner {{ max-width: 1080px; margin: 0 auto; }}
  .hero h1 {{ font-size: 1.75rem; margin: 0 0 8px; font-weight: 700; }}
  .hero p {{ margin: 0; color: rgba(255,255,255,0.85); font-size: 0.95rem; }}
  .hero .meta {{ margin-top: 18px; font-size: 0.8rem; color: rgba(255,255,255,0.65); letter-spacing: 0.02em; }}

  .tiles {{
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(160px, 1fr));
    gap: 14px;
    margin: 0 0 28px;
  }}
  .tile {{
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: 10px;
    padding: 16px 18px;
  }}
  .tile-label {{ font-size: 0.72rem; color: var(--ink-muted); text-transform: uppercase; letter-spacing: 0.04em; }}
  .tile-value {{
    font-size: 1.55rem; font-weight: 700; color: var(--ink-primary); margin: 6px 0 2px;
    overflow-wrap: break-word;
  }}
  .tile-sublabel {{ font-size: 0.8rem; color: var(--ink-secondary); }}

  .card {{
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: 12px;
    padding: 24px;
    margin-bottom: 22px;
  }}
  .card h2 {{ font-size: 1.05rem; margin: 0 0 16px; color: var(--ink-primary); font-weight: 600; }}

  .summary-table {{ border-collapse: collapse; width: 100%; font-size: 0.88rem; }}
  .summary-table th {{
    text-align: right; padding: 8px 12px; color: var(--ink-muted);
    font-weight: 500; font-size: 0.75rem; text-transform: uppercase; letter-spacing: 0.03em;
    border-bottom: 1px solid var(--gridline);
  }}
  .summary-table td {{
    padding: 10px 12px; text-align: right; border-bottom: 1px solid var(--gridline);
    color: var(--ink-primary); font-variant-numeric: tabular-nums;
  }}
  .summary-table th:first-child, .summary-table td:first-child {{ text-align: left; }}
  .summary-table tbody tr:hover {{ background: var(--page-plane); }}
  .asset-cell {{ font-weight: 600; }}
  .badge {{
    display: inline-block; margin-left: 8px; font-size: 0.68rem; font-weight: 500;
    color: var(--ink-muted); border: 1px solid var(--gridline); border-radius: 20px;
    padding: 1px 8px; text-transform: uppercase; letter-spacing: 0.02em;
  }}

  .conclusions {{ font-size: 0.92rem; line-height: 1.65; color: var(--ink-secondary); }}
  .conclusions li {{ margin-bottom: 10px; }}
  .conclusions strong {{ color: var(--ink-primary); }}

  footer {{ text-align: center; font-size: 0.78rem; color: var(--ink-muted); padding-top: 8px; }}
</style>
</head>
<body>

<div class="hero">
  <div class="hero-inner">
    <h1>Análisis de Datos de Mercado</h1>
    <p>Rentabilidad, volatilidad y correlación de una cesta de {n_assets} activos europeos, españoles y de referencia global.</p>
    <div class="meta">{date_start} — {date_end} · datos diarios vía yfinance · Última ejecución: {run_timestamp}</div>
  </div>
</div>

<div class="wrap">

{tiles_html}

<div class="card">
  <h2>Resumen por activo</h2>
  {table_html}
</div>

<div class="card">
  <h2>Evolución de precios normalizada</h2>
  {prices_html}
</div>

<div class="card">
  <h2>Matriz de correlación</h2>
  {heatmap_html}
</div>

<div class="card">
  <h2>Rentabilidad vs. volatilidad</h2>
  {scatter_html}
</div>

<footer>Proyecto 1 · Roadmap Quant · Python (pandas, numpy, yfinance, Plotly)</footer>

</div>
</body>
</html>"""

    OUTPUTS_DIR.mkdir(exist_ok=True)
    out_path = OUTPUTS_DIR / "dashboard.html"
    out_path.write_text(page, encoding="utf-8")
    return out_path

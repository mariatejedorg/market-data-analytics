# 📊 Proyecto 1 — Análisis de Datos de Mercado en Python

> Convertir precios de mercado en insights claros de rentabilidad, riesgo y diversificación — la tarea central de un Quant Analyst (Sales).

![Python](https://img.shields.io/badge/Python-3.11%2B-3776AB?logo=python&logoColor=white)
![pandas](https://img.shields.io/badge/pandas-data-150458?logo=pandas&logoColor=white)
![Plotly](https://img.shields.io/badge/Plotly-dashboard-3F4F75?logo=plotly&logoColor=white)
![yfinance](https://img.shields.io/badge/yfinance-datos%20de%20mercado-blueviolet)

---

## Qué hace

Descarga precios históricos diarios (~3 años) de una cesta de 10 activos con `yfinance`, calcula métricas de rentabilidad, volatilidad y drawdown por activo y la matriz de correlación entre todos ellos, y lo presenta en un **dashboard interactivo** además de gráficos estáticos.

## Vista previa del dashboard

| Evolución normalizada | Matriz de correlación | Rentabilidad vs. volatilidad |
|---|---|---|
| ![Evolución de precios](outputs/precios_normalizados.png) | ![Correlaciones](outputs/heatmap_correlaciones.png) | ![Riesgo-rentabilidad](outputs/riesgo_rentabilidad.png) |

La versión interactiva completa —con tooltips, zoom y tarjetas de KPI— está en [`outputs/dashboard.html`](outputs/dashboard.html): ábrelo con doble clic, no necesita servidor.

## Activos analizados

| Activo | Ticker | Tipo |
|---|---|---|
| IBEX 35 | `^IBEX` | Índice |
| S&P 500 | `^GSPC` | Índice |
| Banco Santander | `SAN.MC` | Acción |
| Inditex | `ITX.MC` | Acción |
| Iberdrola | `IBE.MC` | Acción |
| Repsol | `REP.MC` | Acción |
| ASML | `ASML.AS` | Acción |
| SAP | `SAP.DE` | Acción |
| LVMH | `MC.PA` | Acción |
| Airbus | `AIR.PA` | Acción |

## Estructura del proyecto

```
proyecto-1-analisis-mercado/
├── README.md
├── requirements.txt
├── data/               <- caché de precios descargados (prices.csv)
├── notebooks/          <- exploración en Jupyter
├── src/
│   ├── data.py          <- descarga y caché de precios (yfinance)
│   ├── metrics.py        <- rentabilidad, volatilidad, drawdown, correlación
│   ├── visualize.py       <- gráficos estáticos (matplotlib/seaborn) -> outputs/*.png
│   ├── dashboard.py        <- dashboard interactivo (Plotly) -> outputs/dashboard.html
│   └── main.py              <- orquesta todo el pipeline
└── outputs/            <- gráficos y dashboard generados
```

## Cómo ejecutarlo

```bash
python -m venv venv
source venv/bin/activate  # en Windows: venv\Scripts\activate
pip install -r requirements.txt
python src/main.py
```

Al terminar, la consola imprime la tabla resumen y la matriz de correlación, y se generan en `outputs/`:
- `precios_normalizados.png`, `heatmap_correlaciones.png`, `riesgo_rentabilidad.png` — gráficos estáticos (para el post de LinkedIn)
- `dashboard.html` — dashboard interactivo autocontenido

Los precios descargados se cachean en `data/prices.csv` para no volver a llamar a la API en cada ejecución; bórralo si quieres forzar una descarga nueva.

### Nota sobre certificados SSL
Si `yfinance` falla con un error de tipo `CERTIFICATE_VERIFY_FAILED`, suele deberse a un antivirus que inspecciona el tráfico HTTPS (p. ej. Norton). `src/data.py` detecta automáticamente si existe un bundle de certificados personalizado en `.certs/cacert.pem` (no versionado, específico de cada máquina) y lo usa; si no existe, usa la verificación estándar.

## Métricas calculadas

| Métrica | Fórmula / definición |
|---|---|
| Retorno logarítmico diario | `log(P_t / P_t-1)` |
| Rentabilidad anualizada (CAGR) | `(P_final / P_inicial)^(1/años) - 1` |
| Volatilidad anualizada | `desviación típica de retornos diarios × √252` |
| Máximo drawdown | mayor caída porcentual desde un máximo histórico hasta un mínimo posterior |
| Correlación | correlación de Pearson entre retornos diarios, por pares de activos |

## Conclusiones clave
_(sobre los últimos ~3 años de datos, a fecha de ejecución)_

- **Banco Santander** fue el activo con mejor relación rentabilidad/riesgo del periodo: +56% anualizado con una volatilidad (29%) similar a la de otros valores del IBEX, y un drawdown máximo contenido (-21%) frente a otros bancarios/industriales comparables.
- Los índices (**IBEX 35** y **S&P 500**) ofrecieron, como cabía esperar, la volatilidad más baja de toda la cesta (15% y 14.8%) gracias a la diversificación interna — confirma por qué invertir en un índice reduce riesgo frente a una acción individual.
- **LVMH** fue el único activo con rentabilidad anualizada negativa (-15%) y el mayor drawdown de la cesta (-48%), reflejo del enfriamiento del sector lujo europeo en el periodo analizado.
- La correlación entre **Banco Santander e IBEX 35** es muy alta (0.85) — lógico dado su peso en el índice — mientras que **Repsol** se mueve de forma casi independiente del resto de la cesta (correlaciones cercanas a 0), lo que la convertiría en una buena candidata de diversificación dentro de una cartera con estos activos.

## Conceptos para poder explicar en entrevista

- Rentabilidad logarítmica vs. simple, y por qué los log-retornos son aditivos en el tiempo.
- Por qué la volatilidad se anualiza con `√252` (la varianza de retornos independientes escala linealmente con el tiempo).
- Qué mide una matriz de correlación y por qué importa para la diversificación de una cartera.


# Moving Average Crossover Backtest

[![Python](https://img.shields.io/badge/Python-3.10%2B-blue?logo=python&logoColor=white)](https://www.python.org/)
[![NumPy](https://img.shields.io/badge/NumPy-Scientific%20Computing-013243?logo=numpy&logoColor=white)](https://numpy.org/)
[![pandas](https://img.shields.io/badge/pandas-Data%20Analysis-150458?logo=pandas&logoColor=white)](https://pandas.pydata.org/)
[![yfinance](https://img.shields.io/badge/yfinance-Market%20Data-FF6F00?logo=yahoo&logoColor=white)](https://pypi.org/project/yfinance/)
[![Matplotlib](https://img.shields.io/badge/Matplotlib-Visualisation-11557C?logo=matplotlib&logoColor=white)](https://matplotlib.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![GitHub](https://img.shields.io/badge/GitHub-ShraddhaRajcoomar13-181717?logo=github&logoColor=white)](https://github.com/ShraddhaRajcoomar13)

A Python-based backtest engine for a simple moving average crossover strategy. The script downloads historical price data, generates signals from a short/long moving average cross, applies next-bar execution to reduce look-ahead bias, deducts transaction costs, and compares strategy performance against a buy-and-hold benchmark.

This project is an educational / research prototype built while studying quantitative finance, systematic trading, and risk analytics. It complements the Monte Carlo portfolio risk and pairs trading / statistical arbitrage projects in this portfolio.

---

## GitHub Skills

This repository demonstrates practical GitHub and software-engineering workflow skills alongside the quantitative finance work:

- **Repository structure & hygiene** — clear project layout, README, `requirements.txt`, `.gitignore`, and MIT license
- **Version control workflow** — atomic commits, descriptive commit messages, and clean history
- **Documentation** — methodology, assumptions, limitations, roadmap, and reproduction steps
- **Reproducibility** — pinned dependencies, virtual environment setup, and deterministic entry point
- **Logging & observability** — structured logging with timestamps, levels, and exception traces on every stage
- **Input validation & error handling** — explicit validation of prices, windows, capital, and cost inputs
- **Backtesting discipline** — next-bar execution, transaction-cost modelling, look-ahead-bias controls
- **Benchmarking** — buy-and-hold comparison alongside strategy performance
- **Risk analytics** — annualised return, annualised volatility, Sharpe ratio, maximum drawdown
- **Visualisation** — moving averages with signals, and strategy vs buy-and-hold equity curves
- **Open-source practice** — MIT license, disclaimer, acknowledgements, and contributor-ready structure

### GitHub Profile

- **GitHub:** [github.com/ShraddhaRajcoomar13](https://github.com/ShraddhaRajcoomar13)
- **LinkedIn:** [linkedin.com/in/shraddha-rajcoomar-4b9276110](https://linkedin.com/in/shraddha-rajcoomar-4b9276110)
- **Portfolio & projects:** [github.com/ShraddhaRajcoomar13](https://github.com/ShraddhaRajcoomar13)

---

## Overview

The script runs a full single-asset backtest pipeline:

1. Download historical price data for a ticker
2. Calculate short and long moving averages
3. Generate long/cash signals from the crossover
4. Shift signals by one bar to prevent look-ahead bias
5. Calculate strategy returns net of transaction costs
6. Compound portfolio value from an initial capital base
7. Compute performance metrics and compare against buy-and-hold
8. Plot moving averages and portfolio performance

It is designed to be readable, modular, and easy to extend to multiple assets or parameter sweeps.

---

## Features

- Historical price retrieval via `yfinance`
- Robust handling of yfinance output formats (single ticker and DataFrame shapes)
- Configurable short and long moving average windows
- Configurable transaction cost in decimal form (e.g. `0.001` = 10 bps)
- Next-bar execution to reduce look-ahead bias
- Transaction costs applied to turnover, including the first entry
- Buy-and-hold benchmark
- Performance metrics:
  - Final strategy value
  - Total return
  - Annualised return
  - Annualised volatility
  - Sharpe ratio (zero risk-free rate)
  - Maximum drawdown
  - Number of entries
- Structured logging at each pipeline stage
- Matplotlib visualisations:
  - Price with short and long moving averages
  - Strategy equity curve vs buy-and-hold

---

## Methodology

### 1. Data collection

Historical adjusted close prices are downloaded via `yfinance` with `auto_adjust=True`. Missing values are dropped and empty or invalid data is rejected.

### 2. Moving averages

Two rolling means are calculated on the close price:

```text
Short_MA_t = mean(P_{t-short_window+1} ... P_t)
Long_MA_t  = mean(P_{t-long_window+1}  ... P_t)
```

Defaults are 20-day short and 50-day long windows.

### 3. Signal generation

A binary signal is generated from the crossover:

```text
Signal_t = 1 if Short_MA_t > Long_MA_t else 0
```

`1` means bullish (long), `0` means bearish (cash).

### 4. Look-ahead bias prevention

Today’s signal is executed on the next bar:

```text
Position_t = Signal_{t-1}
```

This is the single most important line in the backtest. Without the shift, the strategy would trade on information it did not have at the time.

### 5. Returns and costs

Daily market returns:

```text
Market_Return_t = P_t / P_{t-1} - 1
```

Turnover is the absolute change in position:

```text
Turnover_t = |Position_t - Position_{t-1}|
```

The first entry is captured by filling the initial turnover with `|Position|`. Strategy returns net of costs:

```text
Strategy_Return_t = Position_t × Market_Return_t − Turnover_t × TransactionCost
```

### 6. Portfolio value

Portfolio value compounds from the initial capital:

```text
Strategy_Value_t = InitialCapital × Π(1 + Strategy_Return_i)
```

A buy-and-hold benchmark is calculated the same way using `Market_Return`.

### 7. Performance metrics

- **Total return**: final strategy value / initial capital − 1
- **Annualised return**: compounded return scaled to 252 trading days
- **Annualised volatility**: daily standard deviation × √252
- **Sharpe ratio**: annualised return / annualised volatility (zero risk-free rate)
- **Maximum drawdown**: worst peak-to-trough decline in strategy value
- **Number of entries**: count of position increases

---

## Project Structure

```text
moving-average-crossover-backtest/
├── moving_average_crossover_backtest.py
├── README.md
├── requirements.txt
└── .gitignore
```

For a larger project, consider splitting into:

```text
├── data/
│   └── loader.py
├── strategies/
│   └── moving_average.py
├── backtest/
│   ├── engine.py
│   └── costs.py
├── metrics/
│   └── performance.py
└── plotting/
    └── charts.py
```

---

## Installation

```bash
git clone https://github.com/ShraddhaRajcoomar13/moving-average-crossover-backtest.git
cd moving-average-crossover-backtest
python -m venv .venv
source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

### `requirements.txt`

```text
numpy
pandas
matplotlib
yfinance
```

---

## Usage

```bash
python moving_average_crossover_backtest.py
```

By default, the script uses:

```python
ticker = "NVDA"
start_date = "2020-01-01"
end_date = "2026-12-23"
initial_capital = 100000
short_window = 20
long_window = 50
transaction_cost = 0.001
```

These values can be edited directly or exposed as CLI arguments in a future version.

> **Date note:** The end date is set in the future. `yfinance` will simply return data up to the latest available trading day, so the backtest is not affected, but a dynamic end date (`datetime.today()`) is cleaner for reproducibility.

---

## Example Output

The script prints a backtest report similar to:

```text
========== MOVING AVERAGE BACKTEST ==========
Initial Capital: R100,000.00
Final Strategy Value: R...
Total Return: ...%
Annualised Return: ...%
Annualised Volatility: ...%
Sharpe Ratio (zero risk-free rate): ...
Maximum Drawdown: ...%
Number of Entries: ...
Buy & Hold Final Value: R...
=============================================
```

It also generates:

1. **Moving Average Crossover** — price with short and long moving averages
2. **Portfolio Performance** — strategy equity curve vs buy-and-hold

> **Currency note:** The script labels values as `R` (ZAR), but the default ticker `NVDA` is priced in USD. For accurate reporting, either change the label to `$` or add an FX conversion layer.

---

## Interpreting the Results

- **Total return**: cumulative strategy performance over the period
- **Annualised return**: geometric return scaled to a yearly basis
- **Annualised volatility**: dispersion of daily strategy returns
- **Sharpe ratio**: return per unit of volatility; higher is better, but must be read net of costs and alongside trade count
- **Maximum drawdown**: worst peak-to-trough decline; a key downside-risk metric
- **Number of entries**: too few trades can make metrics unreliable; too many can mean costs dominate
- **Buy-and-hold comparison**: the strategy is only useful if it improves risk-adjusted return relative to simply holding the asset

A high Sharpe ratio with very few trades, or a strategy that underperforms buy-and-hold after costs, should be treated with caution.

---

## Assumptions and Limitations

This is an educational prototype, not a production trading system. Key limitations:

- **Single asset, single strategy** — no portfolio construction or multi-asset allocation
- **Long/cash only** — no short selling
- **Fixed parameters** — 20/50 windows are not optimised, and no walk-forward validation is performed
- **No parameter sweep** — results are a single point, not a robustness surface
- **Transaction cost model is simplified** — a flat bps cost on turnover, not a full spread/slippage/borrow model
- **No slippage or market-impact modelling**
- **No risk-free rate** — Sharpe uses a zero risk-free rate
- **No taxes or dividends** beyond adjusted close
- **No survivorship-bias handling** for universe construction
- **No out-of-sample testing** — the full period is used for both signal generation and evaluation
- **Currency mismatch** — ZAR label on USD-priced assets

Simple moving average strategies are prone to whipsaw in sideways markets and lag at turning points. For more robust research, consider:

- Walk-forward / out-of-sample testing
- Parameter sensitivity analysis
- Volatility-scaled position sizing
- Risk-free rate in Sharpe calculation
- Realistic slippage and spread modelling
- Multi-asset portfolio backtests
- Regime detection
- Transaction-cost sensitivity analysis

---

## Roadmap

- [ ] Add CLI arguments for ticker, dates, windows, capital, and costs
- [ ] Add `requirements.txt`
- [ ] Add dynamic end date (`datetime.today()`)
- [ ] Add parameter sweep / heatmap of Sharpe by window pair
- [ ] Add walk-forward / out-of-sample split
- [ ] Add risk-free rate input for Sharpe
- [ ] Add slippage and spread modelling
- [ ] Add multi-asset portfolio support
- [ ] Add short-selling support
- [ ] Add trade log export to CSV
- [ ] Add unit tests for signal, turnover, and drawdown logic
- [ ] Add Streamlit or Plotly dashboard
- [ ] Add GitHub Actions CI workflow for tests and linting

---

## Author

**Shraddha Neerputh**  
Applied AI & Data Science Engineer · Quant Finance Learner  
Durban, KZN, South Africa  
GitHub: [github.com/ShraddhaRajcoomar13](https://github.com/ShraddhaRajcoomar13)  
LinkedIn: [linkedin.com/in/shraddha-rajcoomar-4b9276110](https://linkedin.com/in/shraddha-rajcoomar-4b9276110)

---

## Acknowledgements

- `yfinance` for market data access
- Open-source Python scientific stack: NumPy, pandas, Matplotlib
- Related projects in this portfolio: Monte Carlo portfolio risk simulation, pairs trading / statistical arbitrage engine

---

## Disclaimer

This project is for educational and research purposes only. It is not financial advice, investment advice, or a production trading system. Backtested results are not indicative of future performance. Do not use this project as the sole basis for investment decisions.

---

## License

MIT License — see `LICENSE` file for details.
```

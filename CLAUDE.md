# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

**Trading with Python** is a quantitative trading library for algorithmic trading, historical data analysis, and portfolio management. It targets Python 2.7 (legacy codebase) and uses Pandas, NumPy, SciPy for analytics and PyQt4 for GUI applications.

## Build & Distribution

```bash
# Build distribution package
python createDistribution.py

# Install from distribution
python dist/setup.py install
```

There is no formal test suite or linting configuration.

## Architecture

### Core Library (`lib/`)

**Domain Models (`lib/classes.py`):**
- `Symbol`: Wraps a single stock — holds OHLC data, computes returns and statistics
- `Spread`: Two-leg beta-hedged spread (primary + hedge leg) — auto-downloads data and calculates ratio
- `Portfolio`: Multi-asset portfolio with capital allocation, daily returns, and portfolio value tracking

**Analytics (`lib/functions.py`):**
- Risk metrics: `sharpe()`, `drawdown()`, `profitRatio()`
- Statistical analysis: `pca()`, `estimateBeta()`, `returns()`, `logReturns()`
- Trade utilities: `pos2pnl()`, `tradeBracket()`
- Visualization: `candlestick()`, `plotCorrelationMatrix()`

**Data Sources:**
- `lib/yahooFinance.py`: Historical OHLC data from Yahoo Finance
- `lib/csvDatabase.py`: Intraday 30-second bar data from CSV files
- `lib/cboe.py`: CBOE put/call ratios and VIX expiration data
- `lib/vixFutures.py`: VIX futures utilities

**Infrastructure:**
- `lib/eventSystem.py`: Publisher-subscriber pattern used for IB price tick dispatch
- `lib/interactivebrokers.py`: Interactive Brokers TWS API wrapper
- `lib/qtpandas.py`: PyQt4/Pandas DataFrame integration (`DataFrameModel`)
- `lib/widgets.py`: Custom Qt widgets

### Applications

| App | Location | Purpose |
|-----|----------|---------|
| Nautilus | `nautilus/nautilus.py` | PyQt4 live trading GUI — real-time quote streaming and order management |
| Spread Scanner | `spreadApp/spreadScanner.pyw` | PyQt4 spread analysis tool — symbol selection, spread stats |
| Historic Data Downloader | `historicDataDownloader/historicDataDownloader.py` | Batch IB data downloader with rate limiting (60 req/10 min) |

### Data Flow

```
Data Sources (Yahoo Finance, IB TWS, CSV files)
    ↓
Core Library (Symbol/Spread/Portfolio + functions.py)
    ↓
Event System (eventSystem.py — dispatches price ticks from IB)
    ↓
Qt GUI (Nautilus, Spread Scanner)
    ↓
Order Placement (interactivebrokers.py → TWS)
```

### IB Integration Pattern

Interactive Brokers price ticks flow via `Broker.priceHandler()` → `dispatch('price', message)`. Listeners register callbacks (e.g., `PriceListener.priceHandler()`), which update `DataFrameModel` instances bound to Qt table views in real time.

## Cookbook Examples (`cookbook/`)

Working examples for common tasks: IB connection (`connectToTWS.py`), quote logging (`ib_logQuotes.py`), order placement (`ib_placeOrder.py`), VIX data download (`downloadVixFutures.py`), spread/PnL calculations.

## Key Dependencies

- `ibpy`: Interactive Brokers Python API (for TWS connectivity)
- `PyQt4`: GUI framework
- `pandas`, `numpy`, `scipy`: Data analysis

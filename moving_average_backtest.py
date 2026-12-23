
import logging

import numpy as np
import pandas as pd
import yfinance as yf
import matplotlib.pyplot as plt


# -----------------------------------------
# 1. LOGGING CONFIGURATION
# -----------------------------------------

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s"
)

logger = logging.getLogger(__name__)


# -----------------------------------------
# 2. DOWNLOAD HISTORICAL DATA
# -----------------------------------------

def get_stock_data(ticker, start_date, end_date):

    logger.info("Starting data retrieval for %s", ticker)

    try:
        data = yf.download(
            ticker,
            start=start_date,
            end=end_date,
            auto_adjust=True,
            progress=False
        )

        if data.empty:
            logger.warning("No data returned for %s", ticker)
            return None

        prices = data["Close"]

        # Handle different yfinance output formats
        if isinstance(prices, pd.DataFrame):
            prices = prices[ticker]

        prices = prices.dropna()

        if prices.empty:
            logger.error("No usable closing prices found.")
            return None

        logger.info(
            "Successfully retrieved %d price observations.",
            len(prices)
        )

        return prices

    except Exception:
        logger.exception("Failed to retrieve stock data.")
        return None


# -----------------------------------------
# 3. MOVING AVERAGE CROSSOVER BACKTEST
# -----------------------------------------

def moving_average_backtest(
    prices,
    initial_capital=100000,
    short_window=20,
    long_window=50,
    transaction_cost=0.001
):

    logger.info("Starting moving average backtest.")

    try:

        # Validate inputs
        if prices is None or prices.empty:
            logger.warning("Price data is empty.")
            return None

        if short_window <= 0 or long_window <= short_window:
            logger.error("Invalid moving average windows.")
            return None

        if initial_capital <= 0 or transaction_cost < 0:
            logger.error("Invalid capital or transaction cost.")
            return None

        prices = prices.dropna().copy()

        if len(prices) <= long_window:
            logger.error("Insufficient price history.")
            return None

        # -----------------------------------------
        # 1. CALCULATE MOVING AVERAGES
        # -----------------------------------------

        logger.info("Calculating moving averages.")

        results = pd.DataFrame(index=prices.index)

        results["Price"] = prices

        results["Short_MA"] = prices.rolling(
            window=short_window
        ).mean()

        results["Long_MA"] = prices.rolling(
            window=long_window
        ).mean()

        # -----------------------------------------
        # 2. GENERATE BUY / SELL SIGNALS
        # -----------------------------------------

        logger.info("Generating trading signals.")

        # 1 = bullish, 0 = bearish
        results["Signal"] = (
            results["Short_MA"] > results["Long_MA"]
        ).astype(int)

        # -----------------------------------------
        # 3. PREVENT LOOK-AHEAD BIAS
        # -----------------------------------------

        # Today's signal is traded on the NEXT day.
        results["Position"] = results["Signal"].shift(1).fillna(0)

        # -----------------------------------------
        # 4. CALCULATE DAILY STOCK RETURNS
        # -----------------------------------------

        logger.info("Calculating daily returns.")

        results["Market_Return"] = prices.pct_change()

        # -----------------------------------------
        # 5. CALCULATE STRATEGY RETURNS
        # -----------------------------------------

        logger.info("Calculating strategy returns.")

        # Strategy earns market return only when invested.
        results["Turnover"] = (
            results["Position"].diff().abs()
        )

        # Include the first entry into the market.
        results["Turnover"] = results["Turnover"].fillna(
            results["Position"].abs()
        )

        # Deduct transaction costs.
        results["Strategy_Return"] = (
            results["Position"] * results["Market_Return"]
            - results["Turnover"] * transaction_cost
        )

        # Buy and hold benchmark.
        results["Buy_Hold_Return"] = results["Market_Return"]

        # -----------------------------------------
        # 6. CALCULATE PORTFOLIO VALUE
        # -----------------------------------------

        logger.info("Calculating portfolio performance.")

        results["Strategy_Value"] = (
            initial_capital
            * (1 + results["Strategy_Return"].fillna(0)).cumprod()
        )

        results["Buy_Hold_Value"] = (
            initial_capital
            * (1 + results["Buy_Hold_Return"].fillna(0)).cumprod()
        )

        # -----------------------------------------
        # 7. PERFORMANCE METRICS
        # -----------------------------------------

        logger.info("Calculating performance metrics.")

        strategy_returns = results["Strategy_Return"].dropna()

        total_return = (
            results["Strategy_Value"].iloc[-1]
            / initial_capital - 1
        )

        annual_return = (
            (1 + strategy_returns).prod()
            ** (252 / len(strategy_returns)) - 1
        )

        annual_volatility = (
            strategy_returns.std() * np.sqrt(252)
        )

        sharpe_ratio = (
            annual_return / annual_volatility
            if annual_volatility != 0 else np.nan
        )

        # Calculate maximum drawdown.
        running_peak = results["Strategy_Value"].cummax()

        drawdown = (
            results["Strategy_Value"] / running_peak - 1
        )

        max_drawdown = drawdown.min()

        # Count entries into the market.
        buy_signals = (
            results["Position"].diff() > 0
        ).sum()

        final_value = results["Strategy_Value"].iloc[-1]

        # -----------------------------------------
        # 8. DISPLAY REPORT
        # -----------------------------------------

        logger.info("Preparing backtest report.")

        print("\n========== MOVING AVERAGE BACKTEST ==========")

        print(f"Initial Capital: R{initial_capital:,.2f}")
        print(f"Final Strategy Value: R{final_value:,.2f}")

        print(f"Total Return: {total_return:.2%}")
        print(f"Annualised Return: {annual_return:.2%}")
        print(f"Annualised Volatility: {annual_volatility:.2%}")
        print(f"Sharpe Ratio (zero risk-free rate): {sharpe_ratio:.2f}")
        print(f"Maximum Drawdown: {max_drawdown:.2%}")

        print(f"Number of Entries: {buy_signals}")

        print(
            f"Buy & Hold Final Value: "
            f"R{results['Buy_Hold_Value'].iloc[-1]:,.2f}"
        )

        print("\nLatest observations:")
        print(results.tail())

        print("\n=============================================")

        logger.info("Backtest completed successfully.")

        # -----------------------------------------
        # 9. VISUALISE RESULTS
        # -----------------------------------------

        fig, axes = plt.subplots(2, 1, figsize=(14, 9))

        # Stock price and moving averages
        axes[0].plot(
            results.index,
            results["Price"],
            label="Stock Price"
        )

        axes[0].plot(
            results.index,
            results["Short_MA"],
            label=f"{short_window}-Day MA"
        )

        axes[0].plot(
            results.index,
            results["Long_MA"],
            label=f"{long_window}-Day MA"
        )

        axes[0].set_title("Moving Average Crossover")
        axes[0].set_ylabel("Price")
        axes[0].legend()
        axes[0].grid(True)

        # Strategy versus buy and hold
        axes[1].plot(
            results.index,
            results["Strategy_Value"],
            label="Moving Average Strategy"
        )

        axes[1].plot(
            results.index,
            results["Buy_Hold_Value"],
            label="Buy and Hold"
        )

        axes[1].set_title("Portfolio Performance")
        axes[1].set_ylabel("Portfolio Value (R)")
        axes[1].legend()
        axes[1].grid(True)

        plt.tight_layout()
        plt.show()

        return results

    except Exception:
        logger.exception("Unexpected error in moving average backtest.")
        return None


# -----------------------------------------
# 4. RUN THE BACKTEST
# -----------------------------------------

if __name__ == "__main__":

    prices = get_stock_data(
        ticker="NVDA",
        start_date="2020-01-01",
        end_date="2026-12-23"
    )

    if prices is not None:

        results = moving_average_backtest(
            prices=prices,
            initial_capital=100000,
            short_window=20,
            long_window=50,
            transaction_cost=0.001
        )

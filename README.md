# Trading Bot — Binance Futures Testnet (USDT-M)

A simple, structured Python CLI tool for placing **MARKET** and **LIMIT**
orders on the Binance Futures Testnet (USDT-M), with input validation,
logging, and error handling.

## Project Structure

```
trading_bot/
  bot/
    __init__.py
    client.py        # Binance Futures client wrapper (BasicBot)
    orders.py         # Order validation + execution orchestration
    validators.py     # Standalone input validators
    logging_config.py # Shared logger setup (file + console)
  cli.py              # CLI entry point
  logs/
    trading_bot.log   # Generated log file (requests, responses, errors)
  README.md
  requirements.txt
  .env.example
```

## Setup

### 1. Create a Binance Futures Testnet account

1. Go to https://testnet.binancefuture.com
2. Register / log in (you can use a GitHub account to sign in).
3. Once logged in, generate an **API Key** and **API Secret** from the
   testnet dashboard. You'll also get test USDT funds automatically in
   your futures wallet.

### 2. Install dependencies

It's recommended to use a virtual environment:

```bash
python3 -m venv .venv
source .venv/bin/activate      # on Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

### 3. Configure API credentials

Copy the example env file and fill in your testnet credentials:

```bash
cp .env.example .env
```

Edit `.env`:

```
BINANCE_TESTNET_API_KEY=your_api_key_here
BINANCE_TESTNET_API_SECRET=your_api_secret_here
```

`python-dotenv` will load this file automatically when you run `cli.py`.
Alternatively, you can export these as real environment variables instead
of using a `.env` file.

## Usage

### Place a MARKET order

```bash
python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.01
```

### Place a LIMIT order

```bash
python cli.py --symbol ETHUSDT --side SELL --type LIMIT --quantity 0.5 --price 3800
```

### CLI Arguments

| Argument     | Required          | Description                                  |
|--------------|--------------------|-----------------------------------------------|
| `--symbol`   | yes                | Trading pair, e.g. `BTCUSDT`                  |
| `--side`     | yes                | `BUY` or `SELL` (case-insensitive)            |
| `--type`     | yes                | `MARKET` or `LIMIT` (case-insensitive)        |
| `--quantity` | yes                | Order quantity, must be > 0                   |
| `--price`    | required for LIMIT | Limit price, must be > 0                      |

### Example Output

```
--- Order Request Summary ---
  Symbol   : BTCUSDT
  Side     : BUY
  Type     : MARKET
  Quantity : 0.01
------------------------------

--- Order Response ---
  Order ID     : 5028345678
  Status       : FILLED
  Symbol       : BTCUSDT
  Side         : BUY
  Type         : MARKET
  Executed Qty : 0.01
  Avg Price    : 67890.50
-----------------------

✅ Order placed successfully.
```

On failure (e.g. invalid input or API error):

```
--- Order Request Summary ---
  Symbol   : BTCUSDT
  Side     : SELL
  Type     : LIMIT
  Quantity : 0.5
  Price    : None
------------------------------

❌ Order failed: Validation error: Price is required for LIMIT orders.
```

## Logging

All API requests, responses, and errors are logged to `logs/trading_bot.log`
(rotating, 1MB per file, 5 backups kept). Console output only shows
warnings/errors to keep the CLI clean.

Example log entries:

```
2026-06-12 14:50:25 | INFO  | trading_bot | Placing order with params: {'symbol': 'BTCUSDT', 'side': 'BUY', 'type': 'MARKET', 'quantity': 0.01}
2026-06-12 14:50:25 | INFO  | trading_bot | Order response: {'orderId': 5028345678, 'symbol': 'BTCUSDT', 'status': 'FILLED', ...}
```

## Error Handling

The application handles three categories of errors:

1. **Invalid input** — caught by `bot/validators.py` before any API call
   is made (e.g. missing price for LIMIT orders, non-numeric quantity,
   invalid symbol format).
2. **Binance API errors** — caught via `BinanceAPIException` /
   `BinanceRequestException` (e.g. insufficient balance, invalid symbol,
   precision errors) and reported with the API's error message.
3. **Network / unexpected errors** — caught via a general exception
   handler around the API call (e.g. connection timeouts).

In all cases, the CLI prints a clear `❌ Order failed: <reason>` message
and the full error is logged to `logs/trading_bot.log`.

## Assumptions

- This tool targets **USDT-M Futures** (`futures_create_order`), not
  Spot or Coin-M futures.
- LIMIT orders use `timeInForce=GTC` (Good-Til-Cancelled).
- Quantity and price precision/step-size rules are enforced by Binance's
  API itself; if an order is rejected for precision reasons, the API
  error message will explain the required precision for that symbol.
- API credentials are only ever read from environment variables / `.env`
  and are never logged or printed.
- The CLI is single-shot: one invocation places one order. It can be
  re-run for additional orders, or wrapped in a shell script/loop for
  batch use.

## Bonus Ideas (not implemented)

- Stop-Limit / OCO order support via `futures_create_order(type="STOP")`
  or `futures_create_order(type="STOP_MARKET")`.
- Interactive menu mode using `Typer` or `prompt_toolkit`.
- A simple Streamlit/Flask dashboard for order history.

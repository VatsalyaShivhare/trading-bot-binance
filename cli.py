#!/usr/bin/env python3
"""
CLI entry point for the Binance Futures Testnet trading bot.

Usage examples:

    # Market order
    python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.01

    # Limit order
    python cli.py --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.01 --price 30000

API credentials are read from environment variables:

    BINANCE_TESTNET_API_KEY
    BINANCE_TESTNET_API_SECRET

You can also create a `.env` file (see .env.example) and it will be
loaded automatically if python-dotenv is installed.
"""

import argparse
import os
import sys

from bot.client import BasicBot
from bot.logging_config import setup_logger
from bot.orders import execute_order

# Optional: load a .env file if python-dotenv is available. This keeps the
# tool usable without dotenv installed, but convenient if it is.
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Place MARKET or LIMIT orders on Binance Futures Testnet (USDT-M)."
    )
    parser.add_argument(
        "--symbol", required=True, help="Trading pair symbol, e.g. BTCUSDT"
    )
    parser.add_argument(
        "--side", required=True, choices=["BUY", "SELL", "buy", "sell"],
        help="Order side: BUY or SELL"
    )
    parser.add_argument(
        "--type", required=True, dest="order_type",
        choices=["MARKET", "LIMIT", "market", "limit"],
        help="Order type: MARKET or LIMIT"
    )
    parser.add_argument(
        "--quantity", required=True, type=float,
        help="Order quantity (must be > 0)"
    )
    parser.add_argument(
        "--price", required=False, type=float, default=None,
        help="Order price (required for LIMIT orders)"
    )
    return parser


def print_order_summary(request: dict) -> None:
    print("\n--- Order Request Summary ---")
    print(f"  Symbol   : {request.get('symbol')}")
    print(f"  Side     : {request.get('side')}")
    print(f"  Type     : {request.get('order_type')}")
    print(f"  Quantity : {request.get('quantity')}")
    if request.get("order_type") == "LIMIT":
        print(f"  Price    : {request.get('price')}")
    print("------------------------------\n")


def print_order_response(response: dict) -> None:
    print("--- Order Response ---")
    print(f"  Order ID     : {response.get('orderId')}")
    print(f"  Status       : {response.get('status')}")
    print(f"  Symbol       : {response.get('symbol')}")
    print(f"  Side         : {response.get('side')}")
    print(f"  Type         : {response.get('type')}")
    print(f"  Executed Qty : {response.get('executedQty')}")

    avg_price = response.get("avgPrice")
    if avg_price is not None:
        print(f"  Avg Price    : {avg_price}")

    if response.get("type") == "LIMIT":
        print(f"  Price        : {response.get('price')}")

    print("-----------------------\n")


def main(argv=None) -> int:
    logger = setup_logger()

    parser = build_parser()
    args = parser.parse_args(argv)

    # Normalize choice casing (argparse choices are case-sensitive, but we
    # accept lower/upper for user convenience)
    side = args.side.upper()
    order_type = args.order_type.upper()

    # --- Validate LIMIT requires price up front for a clearer message -------
    if order_type == "LIMIT" and args.price is None:
        print("Error: --price is required when --type is LIMIT.")
        logger.error("CLI error: --price missing for LIMIT order")
        return 1

    # --- Load credentials ----------------------------------------------------
    api_key = os.environ.get("BINANCE_TESTNET_API_KEY")
    api_secret = os.environ.get("BINANCE_TESTNET_API_SECRET")

    if not api_key or not api_secret:
        print(
            "Error: BINANCE_TESTNET_API_KEY and BINANCE_TESTNET_API_SECRET "
            "must be set as environment variables (or in a .env file)."
        )
        logger.error("Missing API credentials in environment")
        return 1

    # --- Initialize bot --------------------------------------------------------
    try:
        bot = BasicBot(api_key=api_key, api_secret=api_secret, logger=logger)
    except Exception as exc:
        print(f"Error: failed to initialize Binance client: {exc}")
        return 1

    # --- Execute order ----------------------------------------------------------
    result = execute_order(
        bot=bot,
        symbol=args.symbol,
        side=side,
        order_type=order_type,
        quantity=args.quantity,
        price=args.price,
        logger=logger,
    )

    print_order_summary(result["request"])

    if result["success"]:
        print_order_response(result["response"])
        print("✅ Order placed successfully.")
        return 0
    else:
        print(f"❌ Order failed: {result['error']}")
        return 1


if __name__ == "__main__":
    sys.exit(main())

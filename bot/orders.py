"""
Order placement logic.

Sits between the CLI layer and the Binance client wrapper. Handles
validation, formats the "order summary" printed to the user, and shapes
the response into a consistent summary dict regardless of order type.
"""

import logging

from .client import BasicBot
from .logging_config import setup_logger
from .validators import validate_order_input


def execute_order(
    bot: BasicBot,
    symbol: str,
    side: str,
    order_type: str,
    quantity,
    price=None,
    logger: logging.Logger = None,
) -> dict:
    """
    Validate inputs, place the order via `bot`, and return a result dict:

        {
            "success": bool,
            "request": {...},          # normalized request params
            "response": {...} | None,  # raw Binance response (if success)
            "error": str | None,       # error message (if failure)
        }

    This function does not print anything itself -- that's left to the
    CLI layer -- but it does log everything via the provided logger.
    """
    logger = logger or setup_logger()

    # --- 1. Validate input -------------------------------------------------
    try:
        validated = validate_order_input(symbol, side, order_type, quantity, price)
    except ValueError as exc:
        logger.error("Input validation failed: %s", exc)
        return {
            "success": False,
            "request": {
                "symbol": symbol,
                "side": side,
                "order_type": order_type,
                "quantity": quantity,
                "price": price,
            },
            "response": None,
            "error": f"Validation error: {exc}",
        }

    # --- 2. Place the order --------------------------------------------------
    try:
        response = bot.place_order(
            symbol=validated["symbol"],
            side=validated["side"],
            order_type=validated["order_type"],
            quantity=validated["quantity"],
            price=validated["price"],
        )
        return {
            "success": True,
            "request": validated,
            "response": response,
            "error": None,
        }

    except RuntimeError as exc:
        # Already logged inside BasicBot.place_order
        return {
            "success": False,
            "request": validated,
            "response": None,
            "error": str(exc),
        }

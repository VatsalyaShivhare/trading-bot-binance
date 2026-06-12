"""
Input validation utilities for the trading bot CLI.

Each validator raises a ValueError with a descriptive message on invalid
input, which the CLI layer catches and reports to the user.
"""

import re

VALID_SIDES = {"BUY", "SELL"}
VALID_ORDER_TYPES = {"MARKET", "LIMIT"}

# Basic pattern: 2-15 uppercase letters/digits, Binance Futures symbols are
# typically like BTCUSDT, ETHUSDT, etc.
SYMBOL_PATTERN = re.compile(r"^[A-Z0-9]{4,15}$")


def validate_symbol(symbol: str) -> str:
    """Validate and normalize a trading pair symbol (e.g. BTCUSDT)."""
    if not symbol:
        raise ValueError("Symbol cannot be empty.")

    symbol = symbol.strip().upper()

    if not SYMBOL_PATTERN.match(symbol):
        raise ValueError(
            f"Invalid symbol '{symbol}'. Expected format like 'BTCUSDT' "
            "(uppercase letters/numbers, 4-15 characters)."
        )
    return symbol


def validate_side(side: str) -> str:
    """Validate order side (BUY/SELL)."""
    if not side:
        raise ValueError("Side cannot be empty.")

    side = side.strip().upper()

    if side not in VALID_SIDES:
        raise ValueError(f"Invalid side '{side}'. Must be one of {sorted(VALID_SIDES)}.")
    return side


def validate_order_type(order_type: str) -> str:
    """Validate order type (MARKET/LIMIT)."""
    if not order_type:
        raise ValueError("Order type cannot be empty.")

    order_type = order_type.strip().upper()

    if order_type not in VALID_ORDER_TYPES:
        raise ValueError(
            f"Invalid order type '{order_type}'. Must be one of {sorted(VALID_ORDER_TYPES)}."
        )
    return order_type


def validate_quantity(quantity) -> float:
    """Validate that quantity is a positive number."""
    try:
        quantity = float(quantity)
    except (TypeError, ValueError):
        raise ValueError(f"Quantity must be a number, got '{quantity}'.")

    if quantity <= 0:
        raise ValueError(f"Quantity must be greater than 0, got {quantity}.")

    return quantity


def validate_price(price, order_type: str):
    """
    Validate price field.

    Price is required (and must be positive) for LIMIT orders.
    For MARKET orders, price is ignored and returned as None.
    """
    if order_type == "MARKET":
        return None

    if price is None:
        raise ValueError("Price is required for LIMIT orders.")

    try:
        price = float(price)
    except (TypeError, ValueError):
        raise ValueError(f"Price must be a number, got '{price}'.")

    if price <= 0:
        raise ValueError(f"Price must be greater than 0, got {price}.")

    return price


def validate_order_input(symbol: str, side: str, order_type: str, quantity, price=None):
    """
    Validate all order inputs together and return a normalized dict.

    Raises ValueError on the first invalid field encountered.
    """
    validated_symbol = validate_symbol(symbol)
    validated_side = validate_side(side)
    validated_order_type = validate_order_type(order_type)
    validated_quantity = validate_quantity(quantity)
    validated_price = validate_price(price, validated_order_type)

    return {
        "symbol": validated_symbol,
        "side": validated_side,
        "order_type": validated_order_type,
        "quantity": validated_quantity,
        "price": validated_price,
    }

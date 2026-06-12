"""
Binance Futures Demo Trading client wrapper.

This module isolates all direct interaction with the Binance API behind a
small wrapper class (`BasicBot`), so the rest of the application doesn't
need to know about python-binance specifics. This makes it easy to:

- swap the underlying library/implementation later
- mock the client in tests
- centralize logging and error handling for all API calls
"""

import logging

from binance import Client
from binance.exceptions import BinanceAPIException, BinanceRequestException

from .logging_config import setup_logger

# Binance Futures Demo Trading base URL
FUTURES_TESTNET_BASE_URL = "https://demo-fapi.binance.com"


class BasicBot:
    """
    A thin wrapper around python-binance's Client, configured for the
    USDT-M Futures Demo Trading environment, with logging and error
    handling baked in.
    """

    def __init__(self, api_key: str, api_secret: str, logger: logging.Logger = None):
        self.logger = logger or setup_logger()

        try:
            self.client = Client(api_key, api_secret, testnet=False)
            # Ensure futures endpoints point at the demo trading base URL.
            # python-binance exposes this via FUTURES_URL.
            self.client.FUTURES_URL = FUTURES_TESTNET_BASE_URL + "/fapi"
        except Exception as exc:
            self.logger.error("Failed to initialize Binance client: %s", exc)
            raise

    def place_order(
        self,
        symbol: str,
        side: str,
        order_type: str,
        quantity: float,
        price: float = None,
    ) -> dict:
        """
        Place a MARKET or LIMIT order on Binance Futures Demo Trading.

        Returns the raw order response dict from Binance on success.
        Raises RuntimeError (with a clear message) on failure, after
        logging the underlying exception.
        """
        order_params = {
            "symbol": symbol,
            "side": side,
            "type": order_type,
            "quantity": quantity,
        }

        if order_type == "LIMIT":
            order_params["price"] = price
            order_params["timeInForce"] = "GTC"  # Good-Til-Cancelled

        self.logger.info("Placing order with params: %s", order_params)

        try:
            response = self.client.futures_create_order(**order_params)
            self.logger.info("Order response: %s", response)
            return response

        except (BinanceAPIException, BinanceRequestException) as exc:
            self.logger.error(
                "Binance API error while placing order (%s %s %s): %s",
                side, order_type, symbol, exc,
            )
            raise RuntimeError(f"Binance API error: {exc}") from exc

        except Exception as exc:
            # Catches network errors (e.g., connection refused, timeouts)
            # and any other unexpected issues.
            self.logger.error(
                "Unexpected error while placing order (%s %s %s): %s",
                side, order_type, symbol, exc,
            )
            raise RuntimeError(f"Unexpected error: {exc}") from exc

    def get_account_balance(self) -> list:
        """
        Fetch futures account balance information. Useful for sanity
        checks before placing orders.
        """
        self.logger.info("Fetching futures account balance")
        try:
            balances = self.client.futures_account_balance()
            self.logger.info("Balance response: %s", balances)
            return balances
        except (BinanceAPIException, BinanceRequestException) as exc:
            self.logger.error("Binance API error while fetching balance: %s", exc)
            raise RuntimeError(f"Binance API error: {exc}") from exc
        except Exception as exc:
            self.logger.error("Unexpected error while fetching balance: %s", exc)
            raise RuntimeError(f"Unexpected error: {exc}") from exc
import ccxt
import logging
from typing import Optional, Dict
from enum import Enum

logger = logging.getLogger(__name__)


class OrderSide(Enum):
    LONG = "buy"
    SHORT = "sell"


class PositionSide(Enum):
    LONG = "long"
    SHORT = "short"


class OKXTrader:
    def __init__(self, api_key: str, secret_key: str, passphrase: str,
                 trading_mode: str = 'demo', leverage: int = 10):
        """
        Initialize OKX trader

        Args:
            api_key: OKX API key
            secret_key: OKX secret key
            passphrase: OKX passphrase
            trading_mode: 'demo' or 'live'
            leverage: Trading leverage
        """
        self.trading_mode = trading_mode
        self.leverage = leverage

        # Initialize OKX exchange
        self.exchange = ccxt.okx({
            'apiKey': api_key,
            'secret': secret_key,
            'password': passphrase,
            'enableRateLimit': True,
        })

        # Set demo trading if requested
        if trading_mode == 'demo':
            self.exchange.set_sandbox_mode(True)
            logger.info("OKX trader initialized in DEMO mode")
        else:
            logger.info("OKX trader initialized in LIVE mode")

        self.current_position = None

    def set_leverage(self, symbol: str, leverage: int) -> bool:
        """
        Set leverage for a symbol

        Args:
            symbol: Trading symbol (e.g., 'BTC/USDT:USDT')
            leverage: Leverage value

        Returns:
            bool: True if successful
        """
        try:
            self.exchange.set_leverage(leverage, symbol)
            logger.info(f"Leverage set to {leverage}x for {symbol}")
            return True
        except Exception as e:
            logger.error(f"Error setting leverage: {e}")
            return False

    def get_current_position(self, symbol: str) -> Optional[Dict]:
        """
        Get current position for symbol

        Args:
            symbol: Trading symbol

        Returns:
            Position info or None
        """
        try:
            positions = self.exchange.fetch_positions([symbol])

            for position in positions:
                if float(position.get('contracts', 0)) > 0:
                    return position

            return None

        except Exception as e:
            logger.error(f"Error fetching position: {e}")
            return None

    def close_position(self, symbol: str) -> bool:
        """
        Close current position

        Args:
            symbol: Trading symbol

        Returns:
            bool: True if successful
        """
        try:
            position = self.get_current_position(symbol)

            if not position:
                logger.info("No open position to close")
                return True

            side = position.get('side')
            contracts = abs(float(position.get('contracts', 0)))

            if contracts == 0:
                return True

            # Close position by placing opposite order
            close_side = 'sell' if side == 'long' else 'buy'

            order = self.exchange.create_market_order(
                symbol=symbol,
                side=close_side,
                amount=contracts,
                params={'reduceOnly': True}
            )

            logger.info(f"Position closed: {order}")
            self.current_position = None
            return True

        except Exception as e:
            logger.error(f"Error closing position: {e}")
            return False

    def open_long(self, symbol: str, amount: float) -> Optional[Dict]:
        """
        Open a long position

        Args:
            symbol: Trading symbol
            amount: Amount to trade

        Returns:
            Order info or None
        """
        try:
            # Close any existing position first
            self.close_position(symbol)

            # Set leverage
            self.set_leverage(symbol, self.leverage)

            # Place long order
            order = self.exchange.create_market_order(
                symbol=symbol,
                side='buy',
                amount=amount,
                params={'posSide': 'long'}
            )

            logger.info(f"LONG position opened: {order}")
            self.current_position = {'side': 'long', 'amount': amount}
            return order

        except Exception as e:
            logger.error(f"Error opening long position: {e}")
            return None

    def open_short(self, symbol: str, amount: float) -> Optional[Dict]:
        """
        Open a short position

        Args:
            symbol: Trading symbol
            amount: Amount to trade

        Returns:
            Order info or None
        """
        try:
            # Close any existing position first
            self.close_position(symbol)

            # Set leverage
            self.set_leverage(symbol, self.leverage)

            # Place short order
            order = self.exchange.create_market_order(
                symbol=symbol,
                side='sell',
                amount=amount,
                params={'posSide': 'short'}
            )

            logger.info(f"SHORT position opened: {order}")
            self.current_position = {'side': 'short', 'amount': amount}
            return order

        except Exception as e:
            logger.error(f"Error opening short position: {e}")
            return None

    def get_balance(self) -> Optional[Dict]:
        """
        Get account balance

        Returns:
            Balance info or None
        """
        try:
            balance = self.exchange.fetch_balance()
            return balance
        except Exception as e:
            logger.error(f"Error fetching balance: {e}")
            return None

    def get_current_price(self, symbol: str) -> Optional[float]:
        """
        Get current price for symbol

        Args:
            symbol: Trading symbol

        Returns:
            Current price or None
        """
        try:
            ticker = self.exchange.fetch_ticker(symbol)
            return float(ticker['last'])
        except Exception as e:
            logger.error(f"Error fetching price: {e}")
            return None

import os
from dotenv import load_dotenv

load_dotenv()


class Config:
    # OKX API Configuration
    OKX_API_KEY = os.getenv('OKX_API_KEY', '')
    OKX_SECRET_KEY = os.getenv('OKX_SECRET_KEY', '')
    OKX_PASSPHRASE = os.getenv('OKX_PASSPHRASE', '')

    # Trading Configuration
    TRADING_SYMBOL = os.getenv('TRADING_SYMBOL', 'BTC/USDT:USDT')
    POSITION_SIZE = float(os.getenv('POSITION_SIZE', '0.01'))
    LEVERAGE = int(os.getenv('LEVERAGE', '10'))
    TRADING_MODE = os.getenv('TRADING_MODE', 'demo')  # demo or live

    # YouTube Configuration
    YOUTUBE_URL = os.getenv('YOUTUBE_URL', '')

    # Candlestick Configuration
    TIMEFRAME = os.getenv('TIMEFRAME', '1m')

    # Signal Detection Configuration
    CONFIDENCE_THRESHOLD = float(os.getenv('CONFIDENCE_THRESHOLD', '0.7'))
    SIGNAL_REGION_TOP = float(os.getenv('SIGNAL_REGION_TOP', '0.0'))
    SIGNAL_REGION_BOTTOM = float(os.getenv('SIGNAL_REGION_BOTTOM', '0.3'))
    SIGNAL_REGION_LEFT = float(os.getenv('SIGNAL_REGION_LEFT', '0.7'))
    SIGNAL_REGION_RIGHT = float(os.getenv('SIGNAL_REGION_RIGHT', '1.0'))

    # Timer Detection Configuration
    USE_VIDEO_TIMER = os.getenv('USE_VIDEO_TIMER', 'true').lower() == 'true'
    TIMER_CONFIDENCE_THRESHOLD = float(os.getenv('TIMER_CONFIDENCE_THRESHOLD', '0.5'))
    TIMER_REGION_TOP = float(os.getenv('TIMER_REGION_TOP', '0.0'))
    TIMER_REGION_BOTTOM = float(os.getenv('TIMER_REGION_BOTTOM', '0.2'))
    TIMER_REGION_LEFT = float(os.getenv('TIMER_REGION_LEFT', '0.0'))
    TIMER_REGION_RIGHT = float(os.getenv('TIMER_REGION_RIGHT', '0.3'))

    # Logging
    LOG_LEVEL = os.getenv('LOG_LEVEL', 'INFO')

    @classmethod
    def validate(cls):
        """Validate required configuration"""
        errors = []

        if not cls.OKX_API_KEY:
            errors.append("OKX_API_KEY is not set")
        if not cls.OKX_SECRET_KEY:
            errors.append("OKX_SECRET_KEY is not set")
        if not cls.OKX_PASSPHRASE:
            errors.append("OKX_PASSPHRASE is not set")
        if not cls.YOUTUBE_URL:
            errors.append("YOUTUBE_URL is not set")

        return errors

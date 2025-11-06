import time
import logging
from datetime import datetime, timedelta
from typing import Callable, Optional

logger = logging.getLogger(__name__)


class CandleTimer:
    def __init__(self, timeframe: str = '1m'):
        """
        Initialize candle timer

        Args:
            timeframe: Timeframe for candles (1m, 5m, 15m, 1h, etc.)
        """
        self.timeframe = timeframe
        self.interval_seconds = self._parse_timeframe(timeframe)
        self.last_candle_time = None

        logger.info(f"Candle timer initialized with {timeframe} timeframe ({self.interval_seconds}s)")

    def _parse_timeframe(self, timeframe: str) -> int:
        """
        Parse timeframe string to seconds

        Args:
            timeframe: Timeframe string (1m, 5m, 15m, 1h, 4h, 1d)

        Returns:
            Interval in seconds
        """
        timeframe = timeframe.lower()

        if timeframe.endswith('s'):
            return int(timeframe[:-1])
        elif timeframe.endswith('m'):
            return int(timeframe[:-1]) * 60
        elif timeframe.endswith('h'):
            return int(timeframe[:-1]) * 3600
        elif timeframe.endswith('d'):
            return int(timeframe[:-1]) * 86400
        else:
            logger.warning(f"Unknown timeframe format: {timeframe}, defaulting to 1 minute")
            return 60

    def get_current_candle_time(self) -> datetime:
        """
        Get the start time of current candle

        Returns:
            Datetime of current candle start
        """
        now = datetime.utcnow()
        timestamp = int(now.timestamp())

        # Round down to the nearest interval
        candle_timestamp = (timestamp // self.interval_seconds) * self.interval_seconds

        return datetime.utcfromtimestamp(candle_timestamp)

    def get_next_candle_time(self) -> datetime:
        """
        Get the start time of next candle

        Returns:
            Datetime of next candle start
        """
        current_candle = self.get_current_candle_time()
        next_candle = current_candle + timedelta(seconds=self.interval_seconds)
        return next_candle

    def seconds_until_candle_close(self) -> int:
        """
        Get seconds until current candle closes

        Returns:
            Seconds until candle close
        """
        next_candle = self.get_next_candle_time()
        now = datetime.utcnow()
        delta = (next_candle - now).total_seconds()
        return max(0, int(delta))

    def is_candle_closing(self, threshold_seconds: int = 5) -> bool:
        """
        Check if candle is about to close

        Args:
            threshold_seconds: Seconds before close to trigger

        Returns:
            True if candle is closing within threshold
        """
        seconds_left = self.seconds_until_candle_close()
        return seconds_left <= threshold_seconds

    def wait_for_candle_close(self, callback: Optional[Callable] = None):
        """
        Wait for current candle to close

        Args:
            callback: Optional callback function to call before waiting
        """
        seconds_left = self.seconds_until_candle_close()

        if seconds_left > 0:
            current_candle = self.get_current_candle_time()
            next_candle = self.get_next_candle_time()

            logger.info(f"Current candle: {current_candle.strftime('%Y-%m-%d %H:%M:%S')}")
            logger.info(f"Next candle: {next_candle.strftime('%Y-%m-%d %H:%M:%S')}")
            logger.info(f"Waiting {seconds_left} seconds for candle close...")

            if callback:
                callback(seconds_left)

            time.sleep(seconds_left)

    def is_new_candle(self) -> bool:
        """
        Check if a new candle has started since last check

        Returns:
            True if new candle
        """
        current_candle_time = self.get_current_candle_time()

        if self.last_candle_time is None:
            self.last_candle_time = current_candle_time
            return True

        if current_candle_time > self.last_candle_time:
            self.last_candle_time = current_candle_time
            logger.info(f"New candle started at {current_candle_time.strftime('%Y-%m-%d %H:%M:%S')}")
            return True

        return False

    def get_candle_info(self) -> dict:
        """
        Get current candle information

        Returns:
            Dict with candle info
        """
        current = self.get_current_candle_time()
        next_candle = self.get_next_candle_time()
        seconds_left = self.seconds_until_candle_close()

        return {
            'timeframe': self.timeframe,
            'current_candle_start': current.strftime('%Y-%m-%d %H:%M:%S'),
            'next_candle_start': next_candle.strftime('%Y-%m-%d %H:%M:%S'),
            'seconds_until_close': seconds_left,
            'is_closing': self.is_candle_closing()
        }

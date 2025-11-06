#!/usr/bin/env python3
"""
AI YouTube Trading Signal Bot
Monitors YouTube live stream for trading signals and executes trades on OKX
"""

import time
import logging
import signal
import sys
from colorama import Fore, Style

from config import Config
from logger_config import setup_logging
from youtube_stream_capture import YouTubeStreamCapture
from signal_detector import SignalDetector, SignalType
from okx_trader import OKXTrader
from candle_timer import CandleTimer

logger = logging.getLogger(__name__)

# Global flag for graceful shutdown
shutdown_flag = False


def signal_handler(sig, frame):
    """Handle shutdown signals"""
    global shutdown_flag
    logger.info("Shutdown signal received. Closing gracefully...")
    shutdown_flag = True


def print_banner():
    """Print application banner"""
    banner = f"""
{Fore.CYAN}╔══════════════════════════════════════════════════════════════╗
║                                                              ║
║         🤖 AI YouTube Trading Signal Bot 🤖                 ║
║                                                              ║
║              Automated Trading with Video Analysis          ║
║                                                              ║
╚══════════════════════════════════════════════════════════════╝{Style.RESET_ALL}
"""
    print(banner)


def main():
    """Main application entry point"""
    global shutdown_flag

    # Setup signal handlers
    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)

    # Print banner
    print_banner()

    # Setup logging
    setup_logging(Config.LOG_LEVEL)
    logger.info("Starting AI YouTube Trading Signal Bot")

    # Validate configuration
    errors = Config.validate()
    if errors:
        logger.error("Configuration validation failed:")
        for error in errors:
            logger.error(f"  - {error}")
        logger.error("Please check your .env file")
        sys.exit(1)

    logger.info(f"Trading Mode: {Config.TRADING_MODE.upper()}")
    logger.info(f"Symbol: {Config.TRADING_SYMBOL}")
    logger.info(f"Timeframe: {Config.TIMEFRAME}")
    logger.info(f"Leverage: {Config.LEVERAGE}x")
    logger.info(f"Position Size: {Config.POSITION_SIZE}")

    # Initialize components
    logger.info("Initializing components...")

    try:
        # Initialize YouTube stream capture
        stream_capture = YouTubeStreamCapture(Config.YOUTUBE_URL)

        # Initialize signal detector
        signal_detector = SignalDetector(
            confidence_threshold=Config.CONFIDENCE_THRESHOLD,
            region_top=Config.SIGNAL_REGION_TOP,
            region_bottom=Config.SIGNAL_REGION_BOTTOM,
            region_left=Config.SIGNAL_REGION_LEFT,
            region_right=Config.SIGNAL_REGION_RIGHT
        )

        # Initialize OKX trader
        trader = OKXTrader(
            api_key=Config.OKX_API_KEY,
            secret_key=Config.OKX_SECRET_KEY,
            passphrase=Config.OKX_PASSPHRASE,
            trading_mode=Config.TRADING_MODE,
            leverage=Config.LEVERAGE
        )

        # Initialize candle timer
        candle_timer = CandleTimer(Config.TIMEFRAME)

        logger.info("All components initialized successfully")

    except Exception as e:
        logger.error(f"Failed to initialize components: {e}")
        sys.exit(1)

    # Start stream capture
    logger.info("Starting YouTube stream capture...")
    if not stream_capture.start():
        logger.error("Failed to start stream capture")
        sys.exit(1)

    logger.info("Stream capture started successfully")
    logger.info("Bot is now running. Press Ctrl+C to stop.")
    print(f"\n{Fore.GREEN}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━{Style.RESET_ALL}\n")

    # Main loop
    frame_skip = 0
    max_reconnect_attempts = 5
    reconnect_attempts = 0
    last_signal = None
    frames_processed = 0

    try:
        while not shutdown_flag:
            # Check stream health
            if not stream_capture.is_active():
                logger.warning("Stream is not active, attempting to reconnect...")

                if reconnect_attempts >= max_reconnect_attempts:
                    logger.error("Max reconnection attempts reached. Exiting.")
                    break

                if stream_capture.reconnect():
                    logger.info("Stream reconnected successfully")
                    reconnect_attempts = 0
                else:
                    reconnect_attempts += 1
                    wait_time = min(30, 2 ** reconnect_attempts)
                    logger.warning(f"Reconnection failed. Waiting {wait_time}s before retry...")
                    time.sleep(wait_time)
                    continue

            # Read frame from stream
            frame = stream_capture.read_frame()

            if frame is None:
                logger.warning("Failed to read frame")
                time.sleep(1)
                continue

            frames_processed += 1

            # Skip frames for performance (process every 2nd frame)
            frame_skip += 1
            if frame_skip < 2:
                continue
            frame_skip = 0

            # Check if we're near candle close
            if not candle_timer.is_candle_closing(threshold_seconds=10):
                # Only log every 100 frames to reduce spam
                if frames_processed % 100 == 0:
                    info = candle_timer.get_candle_info()
                    logger.debug(f"Waiting for candle close... {info['seconds_until_close']}s remaining")
                time.sleep(0.1)
                continue

            # We're near candle close - detect signals
            signal, confidence = signal_detector.detect_signal(frame, save_debug=False)

            if signal and confidence > 0:
                # Check if this is a new signal
                if signal_detector.is_new_signal(signal):
                    logger.info(f"{Fore.YELLOW}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━{Style.RESET_ALL}")
                    logger.info(f"{Fore.CYAN}NEW SIGNAL DETECTED: {signal.value} (Confidence: {confidence:.2%}){Style.RESET_ALL}")

                    # Wait for exact candle close
                    seconds_left = candle_timer.seconds_until_candle_close()
                    if seconds_left > 0:
                        logger.info(f"Waiting {seconds_left}s for candle close before executing trade...")
                        time.sleep(seconds_left)

                    # Execute trade based on signal
                    if signal == SignalType.LONG:
                        logger.info(f"{Fore.GREEN}Opening LONG position...{Style.RESET_ALL}")
                        order = trader.open_long(Config.TRADING_SYMBOL, Config.POSITION_SIZE)
                        if order:
                            logger.info(f"{Fore.GREEN}✓ LONG position opened successfully{Style.RESET_ALL}")
                        else:
                            logger.error(f"{Fore.RED}✗ Failed to open LONG position{Style.RESET_ALL}")

                    elif signal == SignalType.SHORT:
                        logger.info(f"{Fore.RED}Opening SHORT position...{Style.RESET_ALL}")
                        order = trader.open_short(Config.TRADING_SYMBOL, Config.POSITION_SIZE)
                        if order:
                            logger.info(f"{Fore.GREEN}✓ SHORT position opened successfully{Style.RESET_ALL}")
                        else:
                            logger.error(f"{Fore.RED}✗ Failed to open SHORT position{Style.RESET_ALL}")

                    elif signal == SignalType.TAKE_PROFIT:
                        logger.info(f"{Fore.YELLOW}Take Profit signal - Closing position...{Style.RESET_ALL}")
                        if trader.close_position(Config.TRADING_SYMBOL):
                            logger.info(f"{Fore.GREEN}✓ Position closed successfully{Style.RESET_ALL}")
                        else:
                            logger.error(f"{Fore.RED}✗ Failed to close position{Style.RESET_ALL}")

                    logger.info(f"{Fore.YELLOW}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━{Style.RESET_ALL}")

                    last_signal = signal

            # Small delay to prevent CPU overload
            time.sleep(0.1)

    except KeyboardInterrupt:
        logger.info("Keyboard interrupt received")
    except Exception as e:
        logger.error(f"Unexpected error in main loop: {e}", exc_info=True)
    finally:
        logger.info("Shutting down...")

        # Stop stream capture
        if stream_capture:
            stream_capture.stop()

        logger.info("Bot stopped successfully")
        print(f"\n{Fore.CYAN}Thank you for using AI YouTube Trading Signal Bot!{Style.RESET_ALL}\n")


if __name__ == "__main__":
    main()

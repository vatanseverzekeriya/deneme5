import cv2
import easyocr
import logging
import numpy as np
import re
from typing import Optional, Tuple

logger = logging.getLogger(__name__)


class TimerDetector:
    def __init__(self, confidence_threshold: float = 0.5,
                 region_top: float = 0.0, region_bottom: float = 0.2,
                 region_left: float = 0.0, region_right: float = 0.3):
        """
        Initialize timer detector for reading countdown from video

        Args:
            confidence_threshold: Minimum confidence for OCR detection
            region_top, region_bottom, region_left, region_right: ROI coordinates (0-1 normalized)
        """
        self.confidence_threshold = confidence_threshold
        self.region = (region_top, region_bottom, region_left, region_right)

        logger.info("Initializing EasyOCR reader for timer detection...")
        self.reader = easyocr.Reader(['en'], gpu=True if cv2.cuda.getCudaEnabledDeviceCount() > 0 else False)
        logger.info("Timer detector initialized")

        # Regex patterns for time formats
        # Matches: 2:37, 02:37, 4:59, 0:05, etc.
        self.time_patterns = [
            r'(\d{1,2}):(\d{2})',  # MM:SS or M:SS
            r'(\d{1,2})\.(\d{2})',  # MM.SS or M.SS
            r'(\d{1,2})\s*:\s*(\d{2})',  # MM : SS (with spaces)
        ]

    def extract_roi(self, frame: np.ndarray) -> np.ndarray:
        """
        Extract region of interest from frame

        Args:
            frame: Input frame

        Returns:
            ROI frame
        """
        height, width = frame.shape[:2]

        top = int(height * self.region[0])
        bottom = int(height * self.region[1])
        left = int(width * self.region[2])
        right = int(width * self.region[3])

        roi = frame[top:bottom, left:right]
        return roi

    def preprocess_frame(self, frame: np.ndarray) -> np.ndarray:
        """
        Preprocess frame for better OCR results

        Args:
            frame: Input frame

        Returns:
            Preprocessed frame
        """
        # Convert to grayscale
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

        # Apply adaptive thresholding
        thresh = cv2.adaptiveThreshold(
            gray, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
            cv2.THRESH_BINARY, 11, 2
        )

        # Increase contrast
        clahe = cv2.createCLAHE(clipLimit=3.0, tileGridSize=(8, 8))
        enhanced = clahe.apply(thresh)

        # Denoise
        denoised = cv2.fastNlMeansDenoising(enhanced)

        return denoised

    def parse_time_string(self, text: str) -> Optional[int]:
        """
        Parse time string to seconds

        Args:
            text: Text containing time (e.g., "2:37", "0:05")

        Returns:
            Total seconds or None
        """
        for pattern in self.time_patterns:
            match = re.search(pattern, text)
            if match:
                minutes = int(match.group(1))
                seconds = int(match.group(2))

                # Validate reasonable time range (0-59 minutes, 0-59 seconds)
                if 0 <= minutes <= 59 and 0 <= seconds <= 59:
                    total_seconds = minutes * 60 + seconds
                    return total_seconds

        return None

    def detect_countdown(self, frame: np.ndarray, save_debug: bool = False) -> Tuple[Optional[int], float]:
        """
        Detect countdown timer from frame

        Args:
            frame: Input frame
            save_debug: Save debug images

        Returns:
            Tuple of (seconds_remaining, confidence)
        """
        try:
            # Extract ROI
            roi = self.extract_roi(frame)

            if roi.size == 0:
                logger.warning("Timer ROI is empty")
                return None, 0.0

            # Preprocess
            processed = self.preprocess_frame(roi)

            # Save debug images if requested
            if save_debug:
                cv2.imwrite('debug_timer_roi.jpg', roi)
                cv2.imwrite('debug_timer_processed.jpg', processed)

            # Perform OCR
            results = self.reader.readtext(processed)

            # Parse results
            best_time = None
            best_confidence = 0.0

            for (bbox, text, confidence) in results:
                if confidence < self.confidence_threshold:
                    continue

                logger.debug(f"Timer OCR detected: '{text}' (confidence: {confidence:.2f})")

                # Try to parse time
                seconds = self.parse_time_string(text)

                if seconds is not None:
                    if confidence > best_confidence:
                        best_time = seconds
                        best_confidence = confidence
                        logger.debug(f"Parsed time: {seconds}s ({seconds//60}:{seconds%60:02d})")

            if best_time is not None:
                return best_time, best_confidence

            return None, 0.0

        except Exception as e:
            logger.error(f"Error detecting countdown: {e}")
            return None, 0.0

    def is_candle_closing(self, seconds_remaining: Optional[int], threshold: int = 5) -> bool:
        """
        Check if candle is about to close

        Args:
            seconds_remaining: Seconds left on countdown
            threshold: Seconds threshold

        Returns:
            True if closing within threshold
        """
        if seconds_remaining is None:
            return False

        return 0 <= seconds_remaining <= threshold

    def format_time(self, seconds: int) -> str:
        """
        Format seconds to MM:SS

        Args:
            seconds: Total seconds

        Returns:
            Formatted time string
        """
        minutes = seconds // 60
        secs = seconds % 60
        return f"{minutes}:{secs:02d}"

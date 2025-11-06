import cv2
import easyocr
import logging
import numpy as np
from typing import Optional, Tuple, List
from enum import Enum

logger = logging.getLogger(__name__)


class SignalType(Enum):
    LONG = "LONG"
    SHORT = "SHORT"
    TAKE_PROFIT = "TP"
    UNKNOWN = "UNKNOWN"


class SignalDetector:
    def __init__(self, confidence_threshold: float = 0.7,
                 region_top: float = 0.0, region_bottom: float = 0.3,
                 region_left: float = 0.7, region_right: float = 1.0):
        """
        Initialize signal detector with OCR

        Args:
            confidence_threshold: Minimum confidence for OCR detection
            region_top, region_bottom, region_left, region_right: ROI coordinates (0-1 normalized)
        """
        self.confidence_threshold = confidence_threshold
        self.region = (region_top, region_bottom, region_left, region_right)

        logger.info("Initializing EasyOCR reader...")
        self.reader = easyocr.Reader(['en'], gpu=True if cv2.cuda.getCudaEnabledDeviceCount() > 0 else False)
        logger.info("EasyOCR reader initialized")

        self.last_signal = None
        self.signal_keywords = {
            SignalType.LONG: ['LONG', 'BUY', 'LONG ENTRY', 'ENTRY LONG'],
            SignalType.SHORT: ['SHORT', 'SELL', 'SHORT ENTRY', 'ENTRY SHORT'],
            SignalType.TAKE_PROFIT: ['TP', 'TAKE PROFIT', 'TARGET', 'T.P', 'PROFIT']
        }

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

        # Denoise
        denoised = cv2.fastNlMeansDenoising(thresh)

        # Increase contrast
        clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
        enhanced = clahe.apply(denoised)

        return enhanced

    def detect_signal(self, frame: np.ndarray, save_debug: bool = False) -> Tuple[Optional[SignalType], float]:
        """
        Detect trading signal from frame

        Args:
            frame: Input frame
            save_debug: Save debug images

        Returns:
            Tuple of (SignalType, confidence)
        """
        try:
            # Extract ROI
            roi = self.extract_roi(frame)

            if roi.size == 0:
                logger.warning("ROI is empty")
                return None, 0.0

            # Preprocess
            processed = self.preprocess_frame(roi)

            # Save debug images if requested
            if save_debug:
                cv2.imwrite('debug_roi.jpg', roi)
                cv2.imwrite('debug_processed.jpg', processed)

            # Perform OCR
            results = self.reader.readtext(processed)

            # Parse results
            detected_signals = []

            for (bbox, text, confidence) in results:
                text_upper = text.upper().strip()

                if confidence < self.confidence_threshold:
                    continue

                logger.debug(f"OCR detected: '{text}' (confidence: {confidence:.2f})")

                # Check for signal keywords
                for signal_type, keywords in self.signal_keywords.items():
                    for keyword in keywords:
                        if keyword in text_upper:
                            detected_signals.append((signal_type, confidence))
                            logger.info(f"Signal detected: {signal_type.value} (confidence: {confidence:.2f})")
                            break

            # Return the signal with highest confidence
            if detected_signals:
                best_signal = max(detected_signals, key=lambda x: x[1])
                return best_signal

            return None, 0.0

        except Exception as e:
            logger.error(f"Error detecting signal: {e}")
            return None, 0.0

    def is_new_signal(self, signal: SignalType) -> bool:
        """
        Check if this is a new signal (different from last)

        Args:
            signal: Current signal

        Returns:
            True if new signal
        """
        if signal != self.last_signal:
            self.last_signal = signal
            return True
        return False

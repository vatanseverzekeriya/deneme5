import cv2
import streamlink
import logging
from typing import Optional
import numpy as np

logger = logging.getLogger(__name__)


class YouTubeStreamCapture:
    def __init__(self, youtube_url: str):
        """
        Initialize YouTube stream capture

        Args:
            youtube_url: YouTube live stream URL
        """
        self.youtube_url = youtube_url
        self.capture = None
        self.stream_url = None

    def start(self) -> bool:
        """
        Start capturing the YouTube live stream

        Returns:
            bool: True if successful, False otherwise
        """
        try:
            logger.info(f"Getting stream URL from: {self.youtube_url}")

            # Get stream URL using streamlink
            streams = streamlink.streams(self.youtube_url)

            if not streams:
                logger.error("No streams found")
                return False

            # Try to get best quality, fallback to available qualities
            stream_qualities = ['best', '720p', '480p', '360p', 'worst']
            stream = None

            for quality in stream_qualities:
                if quality in streams:
                    stream = streams[quality]
                    logger.info(f"Using stream quality: {quality}")
                    break

            if not stream:
                logger.error("No suitable stream quality found")
                return False

            # Get the actual stream URL
            self.stream_url = stream.url
            logger.info("Stream URL obtained successfully")

            # Open the stream with OpenCV
            self.capture = cv2.VideoCapture(self.stream_url)

            if not self.capture.isOpened():
                logger.error("Failed to open video stream")
                return False

            logger.info("YouTube stream capture started successfully")
            return True

        except Exception as e:
            logger.error(f"Error starting stream capture: {e}")
            return False

    def read_frame(self) -> Optional[np.ndarray]:
        """
        Read a frame from the stream

        Returns:
            Optional[np.ndarray]: Frame if successful, None otherwise
        """
        if not self.capture or not self.capture.isOpened():
            logger.error("Stream is not open")
            return None

        try:
            ret, frame = self.capture.read()

            if not ret:
                logger.warning("Failed to read frame from stream")
                return None

            return frame

        except Exception as e:
            logger.error(f"Error reading frame: {e}")
            return None

    def stop(self):
        """Stop the stream capture"""
        if self.capture:
            self.capture.release()
            logger.info("Stream capture stopped")

    def is_active(self) -> bool:
        """Check if the stream is active"""
        return self.capture is not None and self.capture.isOpened()

    def reconnect(self) -> bool:
        """Reconnect to the stream"""
        logger.info("Attempting to reconnect to stream...")
        self.stop()
        return self.start()

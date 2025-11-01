"""
Camera Stream Handler
Manages camera connections and frame capture
"""

import cv2
import numpy as np
from typing import Optional

from utils.logger import get_logger
from utils.video_utils import VideoStream

logger = get_logger(__name__)


class CameraHandler:
    """Handles camera stream management"""
    
    def __init__(self, source=0, resolution=(1280, 720), fps=30):
        """
        Initialize camera handler
        
        Args:
            source: Camera index or RTSP URL
            resolution: Camera resolution (width, height)
            fps: Target frames per second
        """
        self.source = source
        self.resolution = resolution
        self.fps = fps
        self.stream = None
        
        logger.info(f"Camera handler initialized: source={source}, resolution={resolution}, fps={fps}")
    
    def start(self):
        """Start camera stream"""
        self.stream = VideoStream(
            source=self.source,
            resolution=self.resolution,
            fps=self.fps
        )
        self.stream.start()
        logger.info("Camera stream started")
    
    def read(self) -> Optional[np.ndarray]:
        """Read a frame from camera"""
        if self.stream:
            return self.stream.read()
        return None
    
    def stop(self):
        """Stop camera stream"""
        if self.stream:
            self.stream.stop()
        logger.info("Camera stream stopped")
    
    def is_active(self) -> bool:
        """Check if camera is active"""
        return self.stream is not None and self.stream.is_opened()

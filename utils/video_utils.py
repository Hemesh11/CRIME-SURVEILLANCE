"""
Video Processing Utilities
Handles video capture, frame extraction, preprocessing, and storage
"""

import cv2
import numpy as np
from typing import Tuple, Optional, List, Generator
from pathlib import Path
import time
from datetime import datetime
import threading
from queue import Queue

from utils.logger import get_logger

logger = get_logger(__name__)


class VideoStream:
    """Video stream handler with threading for better performance"""
    
    def __init__(self, source, resolution: Tuple[int, int] = (1280, 720), fps: int = 30):
        """
        Initialize video stream
        
        Args:
            source: Camera index (0, 1, ...) or video file path or RTSP URL
            resolution: Target resolution (width, height)
            fps: Target frames per second
        """
        self.source = source
        self.resolution = resolution
        self.target_fps = fps
        self.cap = None
        self.frame = None
        self.stopped = False
        self.thread = None
        self.frame_count = 0
        self.start_time = None
        
        logger.info(f"Initializing video stream from source: {source}")
        
    def start(self):
        """Start video capture in a separate thread"""
        try:
            # Use DSHOW backend on Windows for better performance
            if isinstance(self.source, int):
                self.cap = cv2.VideoCapture(self.source, cv2.CAP_DSHOW)
            else:
                self.cap = cv2.VideoCapture(self.source)
            
            if not self.cap.isOpened():
                raise RuntimeError(f"Failed to open video source: {self.source}")
            
            # Set resolution
            self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, self.resolution[0])
            self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, self.resolution[1])
            self.cap.set(cv2.CAP_PROP_FPS, self.target_fps)
            
            # Get actual properties
            actual_width = int(self.cap.get(cv2.CAP_PROP_FRAME_WIDTH))
            actual_height = int(self.cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
            actual_fps = int(self.cap.get(cv2.CAP_PROP_FPS))
            
            logger.info(f"Video stream initialized: {actual_width}x{actual_height} @ {actual_fps} FPS")
            
            # Start the thread
            self.stopped = False
            self.start_time = time.time()
            self.thread = threading.Thread(target=self._update, daemon=True)
            self.thread.start()
            
            return self
            
        except Exception as e:
            logger.error("Failed to start video stream", exception=e)
            raise
    
    def _update(self):
        """Update frames in background thread"""
        while not self.stopped:
            if self.cap.isOpened():
                ret, frame = self.cap.read()
                if ret:
                    self.frame = frame
                    self.frame_count += 1
                else:
                    logger.warning("Failed to read frame from video stream")
                    self.stopped = True
            else:
                self.stopped = True
    
    def read(self) -> Optional[np.ndarray]:
        """Read the current frame"""
        return self.frame
    
    def stop(self):
        """Stop the video stream"""
        self.stopped = True
        if self.thread is not None:
            self.thread.join()
        if self.cap is not None:
            self.cap.release()
        logger.info("Video stream stopped")
    
    def get_fps(self) -> float:
        """Calculate actual FPS"""
        if self.start_time is None:
            return 0.0
        elapsed = time.time() - self.start_time
        return self.frame_count / elapsed if elapsed > 0 else 0.0
    
    def is_opened(self) -> bool:
        """Check if video stream is active"""
        return self.cap is not None and self.cap.isOpened() and not self.stopped


class VideoWriter:
    """Video writer for saving clips"""
    
    def __init__(self, output_path: str, fps: int = 30, 
                 resolution: Tuple[int, int] = (1280, 720),
                 codec: str = 'mp4v'):
        """
        Initialize video writer
        
        Args:
            output_path: Path to save video
            fps: Frames per second
            resolution: Video resolution (width, height)
            codec: Video codec (mp4v, XVID, H264)
        """
        self.output_path = output_path
        self.fps = fps
        self.resolution = resolution
        self.codec = codec
        
        # Create output directory
        Path(output_path).parent.mkdir(parents=True, exist_ok=True)
        
        # Initialize writer
        fourcc = cv2.VideoWriter_fourcc(*codec)
        self.writer = cv2.VideoWriter(output_path, fourcc, fps, resolution)
        
        if not self.writer.isOpened():
            raise RuntimeError(f"Failed to create video writer: {output_path}")
        
        logger.info(f"Video writer initialized: {output_path}")
    
    def write(self, frame: np.ndarray):
        """Write a frame to video"""
        if self.writer.isOpened():
            # Resize if necessary
            if frame.shape[1] != self.resolution[0] or frame.shape[0] != self.resolution[1]:
                frame = cv2.resize(frame, self.resolution)
            self.writer.write(frame)
    
    def release(self):
        """Release the video writer"""
        if self.writer is not None:
            self.writer.release()
        logger.info(f"Video saved: {self.output_path}")


class FrameBuffer:
    """Circular buffer for storing recent frames"""
    
    def __init__(self, max_size: int = 30):
        """
        Initialize frame buffer
        
        Args:
            max_size: Maximum number of frames to store
        """
        self.max_size = max_size
        self.buffer = []
        self.lock = threading.Lock()
    
    def add(self, frame: np.ndarray):
        """Add frame to buffer"""
        with self.lock:
            self.buffer.append(frame.copy())
            if len(self.buffer) > self.max_size:
                self.buffer.pop(0)
    
    def get_recent(self, n: int = 30) -> List[np.ndarray]:
        """Get n most recent frames"""
        with self.lock:
            return self.buffer[-n:] if len(self.buffer) >= n else self.buffer.copy()
    
    def clear(self):
        """Clear the buffer"""
        with self.lock:
            self.buffer.clear()
    
    def size(self) -> int:
        """Get current buffer size"""
        with self.lock:
            return len(self.buffer)


def preprocess_frame(frame: np.ndarray, 
                     target_size: Optional[Tuple[int, int]] = None,
                     normalize: bool = False,
                     blur: bool = False) -> np.ndarray:
    """
    Preprocess frame for model input
    
    Args:
        frame: Input frame
        target_size: Target size (width, height)
        normalize: Whether to normalize pixel values
        blur: Whether to apply Gaussian blur
    
    Returns:
        Preprocessed frame
    """
    processed = frame.copy()
    
    # Resize
    if target_size is not None:
        processed = cv2.resize(processed, target_size)
    
    # Blur
    if blur:
        processed = cv2.GaussianBlur(processed, (5, 5), 0)
    
    # Normalize
    if normalize:
        processed = processed.astype(np.float32) / 255.0
    
    return processed


def extract_frames(video_path: str, 
                   max_frames: Optional[int] = None,
                   frame_skip: int = 1) -> Generator[np.ndarray, None, None]:
    """
    Extract frames from video file
    
    Args:
        video_path: Path to video file
        max_frames: Maximum number of frames to extract
        frame_skip: Extract every nth frame
    
    Yields:
        Video frames
    """
    cap = cv2.VideoCapture(video_path)
    frame_count = 0
    extracted = 0
    
    try:
        while cap.isOpened():
            ret, frame = cap.read()
            if not ret:
                break
            
            if frame_count % frame_skip == 0:
                yield frame
                extracted += 1
                
                if max_frames is not None and extracted >= max_frames:
                    break
            
            frame_count += 1
    
    finally:
        cap.release()


def save_frame(frame: np.ndarray, output_path: str):
    """
    Save frame as image
    
    Args:
        frame: Frame to save
        output_path: Output file path
    """
    Path(output_path).parent.mkdir(parents=True, exist_ok=True)
    cv2.imwrite(output_path, frame)
    logger.debug(f"Frame saved: {output_path}")


def draw_bbox(frame: np.ndarray, 
              bbox: Tuple[int, int, int, int],
              label: str,
              confidence: float,
              color: Tuple[int, int, int] = (0, 255, 0),
              thickness: int = 2) -> np.ndarray:
    """
    Draw bounding box and label on frame
    
    Args:
        frame: Input frame
        bbox: Bounding box (x1, y1, x2, y2)
        label: Class label
        confidence: Detection confidence
        color: Box color (B, G, R)
        thickness: Line thickness
    
    Returns:
        Frame with drawn bounding box
    """
    x1, y1, x2, y2 = map(int, bbox)
    
    # Draw rectangle
    cv2.rectangle(frame, (x1, y1), (x2, y2), color, thickness)
    
    # Draw label background
    label_text = f"{label}: {confidence:.2f}"
    (label_width, label_height), _ = cv2.getTextSize(
        label_text, cv2.FONT_HERSHEY_SIMPLEX, 0.5, 1
    )
    cv2.rectangle(frame, (x1, y1 - label_height - 10), 
                  (x1 + label_width, y1), color, -1)
    
    # Draw label text
    cv2.putText(frame, label_text, (x1, y1 - 5),
                cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
    
    return frame


def create_clip(frames: List[np.ndarray], 
                output_path: str,
                fps: int = 30) -> str:
    """
    Create video clip from frames
    
    Args:
        frames: List of frames
        output_path: Output video path
        fps: Frames per second
    
    Returns:
        Output video path
    """
    if not frames:
        raise ValueError("No frames to create clip")
    
    # Generate output path with timestamp
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    output_file = output_path.replace(".mp4", f"_{timestamp}.mp4")
    
    # Get frame dimensions
    height, width = frames[0].shape[:2]
    
    # Create video writer
    writer = VideoWriter(output_file, fps=fps, resolution=(width, height))
    
    # Write frames
    for frame in frames:
        writer.write(frame)
    
    writer.release()
    
    return output_file


# Example usage
if __name__ == "__main__":
    # Test video stream
    stream = VideoStream(0)
    stream.start()
    
    try:
        while True:
            frame = stream.read()
            if frame is not None:
                cv2.imshow("Video Stream", frame)
                
                if cv2.waitKey(1) & 0xFF == ord('q'):
                    break
    finally:
        stream.stop()
        cv2.destroyAllWindows()

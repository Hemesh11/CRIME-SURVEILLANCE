"""
Privacy Filter Module
Applies face blurring and anonymization
"""

import cv2
import numpy as np
from typing import Tuple, List

from utils.logger import get_logger

logger = get_logger(__name__)


class PrivacyFilter:
    """Applies privacy protection to video frames"""
    
    def __init__(self, 
                 blur_faces: bool = True,
                 blur_kernel_size: Tuple[int, int] = (51, 51),
                 anonymize_plates: bool = False):
        """
        Initialize privacy filter
        
        Args:
            blur_faces: Whether to blur detected faces
            blur_kernel_size: Size of blur kernel (width, height) - must be odd
            anonymize_plates: Whether to blur license plates
        """
        self.blur_faces = blur_faces
        self.blur_kernel_size = blur_kernel_size
        self.anonymize_plates = anonymize_plates
        
        # Load face detector (Haar Cascade)
        cascade_path = cv2.data.haarcascades + 'haarcascade_frontalface_default.xml'
        self.face_cascade = cv2.CascadeClassifier(cascade_path)
        
        if self.face_cascade.empty():
            logger.warning("Failed to load face cascade classifier")
        
        logger.info("Privacy filter initialized")
    
    def apply(self, frame: np.ndarray) -> np.ndarray:
        """
        Apply privacy filter to frame
        
        Args:
            frame: Input frame
        
        Returns:
            Frame with privacy protection applied
        """
        output = frame.copy()
        
        if self.blur_faces:
            output = self._blur_faces(output)
        
        if self.anonymize_plates:
            output = self._blur_plates(output)
        
        return output
    
    def _blur_faces(self, frame: np.ndarray) -> np.ndarray:
        """Detect and blur faces"""
        # Convert to grayscale for detection
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        
        # Detect faces
        faces = self.face_cascade.detectMultiScale(
            gray,
            scaleFactor=1.1,
            minNeighbors=5,
            minSize=(30, 30)
        )
        
        # Blur each detected face
        for (x, y, w, h) in faces:
            # Extract face ROI
            face_roi = frame[y:y+h, x:x+w]
            
            # Apply Gaussian blur
            blurred_face = cv2.GaussianBlur(face_roi, self.blur_kernel_size, 0)
            
            # Replace original face with blurred version
            frame[y:y+h, x:x+w] = blurred_face
        
        if len(faces) > 0:
            logger.debug(f"Blurred {len(faces)} faces")
        
        return frame
    
    def _blur_plates(self, frame: np.ndarray) -> np.ndarray:
        """Detect and blur license plates"""
        # Placeholder for plate detection
        # In production, use specialized plate detection model
        return frame


# Example usage
if __name__ == "__main__":
    privacy_filter = PrivacyFilter(blur_faces=True)
    
    cap = cv2.VideoCapture(0)
    
    while True:
        ret, frame = cap.read()
        if not ret:
            break
        
        # Apply privacy filter
        filtered = privacy_filter.apply(frame)
        
        cv2.imshow("Privacy Filter", filtered)
        
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break
    
    cap.release()
    cv2.destroyAllWindows()

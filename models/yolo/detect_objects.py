"""
YOLOv8 Object Detection Module
Detects objects, weapons, and persons in real-time
"""

import torch
import cv2
import numpy as np
from typing import List, Tuple, Dict, Optional
from pathlib import Path
from ultralytics import YOLO

from utils.logger import get_logger

logger = get_logger(__name__)


class ObjectDetector:
    """YOLO-based object detector for surveillance"""
    
    def __init__(self, 
                 model_name: str = 'yolov8n.pt',
                 confidence_threshold: float = 0.5,
                 iou_threshold: float = 0.45,
                 device: str = 'cpu'):
        """
        Initialize YOLO detector
        
        Args:
            model_name: YOLO model variant (yolov8n, yolov8s, yolov8m, yolov8l, yolov8x)
            confidence_threshold: Minimum confidence for detection
            iou_threshold: IOU threshold for NMS
            device: Device to run on ('cpu', 'cuda', 'mps')
        """
        self.model_name = model_name
        self.confidence_threshold = confidence_threshold
        self.iou_threshold = iou_threshold
        self.device = device
        
        logger.info(f"Initializing YOLO detector: {model_name} on {device}")
        
        try:
            # Load YOLO model
            self.model = YOLO(model_name)
            self.model.to(device)
            
            # Get class names
            self.class_names = self.model.names
            
            # Define threat classes (weapons, suspicious objects)
            self.threat_classes = {
                'knife', 'gun', 'rifle', 'pistol', 'weapon',
                'baseball bat', 'bottle'
            }
            
            logger.info(f"YOLO model loaded successfully. Classes: {len(self.class_names)}")
            
        except Exception as e:
            logger.error("Failed to initialize YOLO model", exception=e)
            raise
    
    def detect(self, frame: np.ndarray) -> List[Dict]:
        """
        Perform object detection on frame
        
        Args:
            frame: Input frame (BGR format)
        
        Returns:
            List of detections, each containing:
                - bbox: [x1, y1, x2, y2]
                - class: class name
                - confidence: detection confidence
                - is_threat: whether object is a threat
        """
        try:
            # Run inference
            results = self.model(
                frame,
                conf=self.confidence_threshold,
                iou=self.iou_threshold,
                verbose=False
            )
            
            detections = []
            
            for result in results:
                boxes = result.boxes
                
                for box in boxes:
                    # Extract box data
                    x1, y1, x2, y2 = box.xyxy[0].cpu().numpy()
                    confidence = float(box.conf[0])
                    class_id = int(box.cls[0])
                    class_name = self.class_names[class_id]
                    
                    # Check if threat
                    is_threat = any(threat in class_name.lower() 
                                   for threat in self.threat_classes)
                    
                    detection = {
                        'bbox': [int(x1), int(y1), int(x2), int(y2)],
                        'class': class_name,
                        'class_id': class_id,
                        'confidence': confidence,
                        'is_threat': is_threat
                    }
                    
                    detections.append(detection)
            
            # Log threats
            threats = [d for d in detections if d['is_threat']]
            if threats:
                logger.warning(f"Threats detected: {[t['class'] for t in threats]}")
            
            return detections
            
        except Exception as e:
            logger.error("Detection failed", exception=e)
            return []
    
    def detect_threats(self, frame: np.ndarray) -> Tuple[bool, List[Dict]]:
        """
        Detect threats specifically
        
        Args:
            frame: Input frame
        
        Returns:
            (has_threats, threat_detections)
        """
        all_detections = self.detect(frame)
        threats = [d for d in all_detections if d['is_threat']]
        return len(threats) > 0, threats
    
    def draw_detections(self, 
                       frame: np.ndarray, 
                       detections: List[Dict],
                       show_all: bool = True) -> np.ndarray:
        """
        Draw bounding boxes on frame
        
        Args:
            frame: Input frame
            detections: List of detections
            show_all: Show all detections or only threats
        
        Returns:
            Frame with drawn detections
        """
        output = frame.copy()
        
        for det in detections:
            # Skip non-threats if show_all is False
            if not show_all and not det['is_threat']:
                continue
            
            x1, y1, x2, y2 = det['bbox']
            class_name = det['class']
            confidence = det['confidence']
            is_threat = det['is_threat']
            
            # Color: red for threats, green for normal
            color = (0, 0, 255) if is_threat else (0, 255, 0)
            thickness = 3 if is_threat else 2
            
            # Draw rectangle
            cv2.rectangle(output, (x1, y1), (x2, y2), color, thickness)
            
            # Draw label
            label = f"{class_name}: {confidence:.2f}"
            if is_threat:
                label = f"⚠️ {label}"
            
            # Label background
            (label_w, label_h), _ = cv2.getTextSize(
                label, cv2.FONT_HERSHEY_SIMPLEX, 0.6, 2
            )
            cv2.rectangle(output, (x1, y1 - label_h - 10), 
                         (x1 + label_w, y1), color, -1)
            
            # Label text
            cv2.putText(output, label, (x1, y1 - 5),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
        
        return output
    
    def count_persons(self, detections: List[Dict]) -> int:
        """Count number of persons detected"""
        return sum(1 for d in detections if d['class'].lower() == 'person')
    
    def get_detection_summary(self, detections: List[Dict]) -> Dict:
        """
        Get summary of detections
        
        Returns:
            Dictionary with detection statistics
        """
        summary = {
            'total_objects': len(detections),
            'persons': self.count_persons(detections),
            'threats': sum(1 for d in detections if d['is_threat']),
            'threat_types': list(set(d['class'] for d in detections if d['is_threat'])),
            'max_confidence': max([d['confidence'] for d in detections]) if detections else 0.0
        }
        return summary


class WeaponDetector(ObjectDetector):
    """Specialized detector for weapons"""
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        
        # Override threat classes to focus on weapons
        self.threat_classes = {'knife', 'gun', 'rifle', 'pistol', 'weapon'}
    
    def detect_weapons(self, frame: np.ndarray) -> Tuple[bool, List[Dict]]:
        """Detect weapons specifically"""
        detections = self.detect(frame)
        weapons = [d for d in detections if d['is_threat']]
        return len(weapons) > 0, weapons


# Example usage
if __name__ == "__main__":
    import time
    
    # Initialize detector
    detector = ObjectDetector(model_name='yolov8n.pt', device='cpu')
    
    # Test with webcam
    cap = cv2.VideoCapture(0)
    
    logger.info("Starting detection. Press 'q' to quit.")
    
    fps_list = []
    
    try:
        while True:
            ret, frame = cap.read()
            if not ret:
                break
            
            # Measure FPS
            start_time = time.time()
            
            # Detect objects
            detections = detector.detect(frame)
            
            # Calculate FPS
            fps = 1.0 / (time.time() - start_time)
            fps_list.append(fps)
            
            # Draw detections
            output = detector.draw_detections(frame, detections)
            
            # Draw FPS
            cv2.putText(output, f"FPS: {fps:.1f}", (10, 30),
                       cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
            
            # Display summary
            summary = detector.get_detection_summary(detections)
            y_offset = 70
            for key, value in summary.items():
                text = f"{key}: {value}"
                cv2.putText(output, text, (10, y_offset),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 1)
                y_offset += 30
            
            # Show frame
            cv2.imshow("Object Detection", output)
            
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break
    
    finally:
        cap.release()
        cv2.destroyAllWindows()
        
        # Print average FPS
        if fps_list:
            avg_fps = sum(fps_list) / len(fps_list)
            logger.info(f"Average FPS: {avg_fps:.2f}")

"""
Edge Processor
Runs AI models on edge device for real-time detection
"""

import numpy as np
from typing import Dict, Any, List
import time

from utils.logger import get_logger

logger = get_logger(__name__)


class EdgeProcessor:
    """Edge computing processor for AI models"""
    
    def __init__(self, config: Dict[str, Any]):
        """
        Initialize edge processor
        
        Args:
            config: System configuration dictionary
        """
        self.config = config
        self.models_config = config.get('models', {})
        
        # Initialize models
        self.object_detector = None
        self.weapon_detector = None
        self.violence_detector = None
        
        self._initialize_models()
        
        logger.info("Edge processor initialized")
    
    def _initialize_models(self):
        """Initialize AI models"""
        try:
            # Object Detection (YOLO)
            if self.models_config.get('object_detection', {}).get('enabled', False):
                from models.yolo.detect_objects import ObjectDetector
                
                model_name = self.models_config['object_detection'].get('model', 'yolov8n')
                confidence = self.models_config['object_detection'].get('confidence_threshold', 0.5)
                device = self.models_config['object_detection'].get('device', 'cpu')
                
                self.object_detector = ObjectDetector(
                    model_name=f"{model_name}.pt",
                    confidence_threshold=confidence,
                    device=device
                )
                logger.info("[OK] Object detector loaded")
            
            # Weapon Detection
            if self.models_config.get('weapon_detection', {}).get('enabled', False):
                from models.yolo.detect_objects import ObjectDetector
                
                model_path = self.models_config['weapon_detection'].get('model')
                confidence = self.models_config['weapon_detection'].get('confidence_threshold', 0.4)
                device = self.models_config['weapon_detection'].get('device', 'cpu')
                
                self.weapon_detector = ObjectDetector(
                    model_name=model_path,
                    confidence_threshold=confidence,
                    device=device
                )
                logger.info(f"[OK] Weapon detector loaded: {model_path}")
            
            # Violence Detection
            if self.models_config.get('violence_detection', {}).get('enabled', False):
                from models.violence_detection.cnn_model import ViolenceDetector
                
                model_path = self.models_config['violence_detection'].get('model_path')
                sequence_length = self.models_config['violence_detection'].get('frame_sequence_length', 16)
                confidence = self.models_config['violence_detection'].get('confidence_threshold', 0.7)
                
                self.violence_detector = ViolenceDetector(
                    model_path=model_path,
                    sequence_length=sequence_length,
                    confidence_threshold=confidence,
                    device='cpu'
                )
                logger.info("[OK] Violence detector loaded")
                
        except Exception as e:
            logger.error("Failed to initialize models", exception=e)
            # Continue with available models
    
    def process(self, frame: np.ndarray) -> Dict[str, Any]:
        """
        Process frame through AI models
        
        Args:
            frame: Input frame
        
        Returns:
            Processing results
        """
        result = {
            'timestamp': time.time(),
            'detections': [],
            'is_threat': False,
            'threat_level': 0.0,
            'threat_type': None
        }
        
        # Object detection
        if self.object_detector:
            detections = self.object_detector.detect(frame)
            # Add label field for compatibility with drawing code
            for det in detections:
                det['label'] = det.get('class', 'object')
                det['class_name'] = det.get('class', 'object')
            result['detections'] = detections
            
            # Check for threats
            has_threats, threats = self.object_detector.detect_threats(frame)
            if has_threats:
                result['is_threat'] = True
                result['threat_level'] = max([t['confidence'] for t in threats])
                result['threat_type'] = threats[0]['class']
        
        # Weapon detection (CRITICAL PRIORITY)
        if self.weapon_detector:
            try:
                weapon_detections = self.weapon_detector.detect(frame)
                if weapon_detections:
                    # Add to detections list with special marking
                    for det in weapon_detections:
                        det['is_weapon'] = True
                        det['label'] = det.get('class', 'weapon')  # Add label field for compatibility
                        det['class_name'] = det.get('class', 'weapon')  # Add class_name field
                    result['detections'].extend(weapon_detections)
                    
                    # CRITICAL THREAT - highest priority
                    result['is_threat'] = True
                    result['threat_level'] = 90  # Critical threat level
                    result['threat_type'] = 'WEAPON'
                    
                    weapon_names = [d.get('class', 'weapon') for d in weapon_detections]
                    logger.warning(f"[WEAPON DETECTED] {len(weapon_detections)} weapon(s): {weapon_names}")
            except Exception as e:
                logger.error(f"Weapon detection error: {e}")
        
        # Violence detection
        if self.violence_detector:
            ready, violence_result = self.violence_detector.add_frame(frame)
            if ready:
                is_violence, confidence, class_name = violence_result
                if is_violence:
                    result['is_threat'] = True
                    result['threat_level'] = max(result['threat_level'], confidence)
                    result['threat_type'] = 'Violence'
        
        return result


# Example usage
if __name__ == "__main__":
    import yaml
    
    # Load config
    with open('config/config.yaml', 'r') as f:
        config = yaml.safe_load(f)
    
    processor = EdgeProcessor(config)
    
    # Test with webcam
    import cv2
    cap = cv2.VideoCapture(0)
    
    while True:
        ret, frame = cap.read()
        if not ret:
            break
        
        result = processor.process(frame)
        
        print(f"Threat: {result['is_threat']}, Level: {result['threat_level']:.2f}")
        
        cv2.imshow("Edge Processing", frame)
        
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break
    
    cap.release()
    cv2.destroyAllWindows()

"""
Fusion Engine
Combines vision and sensor data for multi-modal threat assessment
"""

import numpy as np
from typing import Dict, Any, List
from datetime import datetime

from utils.logger import get_logger

logger = get_logger(__name__)


class FusionEngine:
    """Multi-modal sensor fusion for threat detection"""
    
    def __init__(self, config: Dict[str, Any]):
        """
        Initialize fusion engine
        
        Args:
            config: System configuration
        """
        self.config = config
        self.fusion_config = config.get('fusion', {})
        self.weights = self.fusion_config.get('weights', {})
        self.thresholds = self.fusion_config.get('thresholds', {})
        
        logger.info("Fusion engine initialized")
        logger.debug(f"Fusion weights: {self.weights}")
    
    def fuse(self, vision_data: Dict[str, Any], sensor_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Fuse vision and sensor data
        
        Args:
            vision_data: Data from vision processing (cameras, AI models)
            sensor_data: Data from IoT sensors (PIR, sound, vibration, etc.)
        
        Returns:
            Fused result with threat assessment
        """
        # Calculate threat confidence score
        confidence_score = self._calculate_confidence(vision_data, sensor_data)
        
        # Determine threat level
        threat_level = self._get_threat_level(confidence_score)
        
        # Classify event type
        event_type = self._classify_event(vision_data, sensor_data, confidence_score)
        
        result = {
            'fusion_confidence': confidence_score,
            'threat_level': threat_level,
            'threat_level_name': self._get_threat_level_name(threat_level),
            'event_type': event_type,
            'is_threat': confidence_score >= self.thresholds.get('high', 0.8),
            'fusion_details': {
                'vision_contribution': self._get_vision_contribution(vision_data),
                'sensor_contribution': self._get_sensor_contribution(sensor_data)
            }
        }
        
        if result['is_threat']:
            logger.warning(
                f"FUSION ALERT: {event_type} detected with confidence {confidence_score:.2f}"
            )
        
        return result
    
    def _calculate_confidence(self, vision_data: Dict, sensor_data: Dict) -> float:
        """Calculate weighted confidence score"""
        score = 0.0
        total_weight = 0.0
        
        # Vision detection contribution
        if vision_data.get('is_threat', False):
            vision_weight = self.weights.get('vision_detection', 0.7)
            vision_confidence = vision_data.get('threat_level', 0.0)
            score += vision_weight * vision_confidence
            total_weight += vision_weight
        
        # PIR motion sensor contribution
        if sensor_data.get('pir_motion', False):
            pir_weight = self.weights.get('pir_motion', 0.2)
            score += pir_weight * 1.0
            total_weight += pir_weight
        
        # Sound detection contribution
        if sensor_data.get('sound_detected', False):
            sound_weight = self.weights.get('sound_detection', 0.8)
            sound_confidence = sensor_data.get('sound_confidence', 0.0)
            score += sound_weight * sound_confidence
            total_weight += sound_weight
        
        # Vibration detection contribution
        if sensor_data.get('vibration_detected', False):
            vibration_weight = self.weights.get('vibration_detection', 0.5)
            score += vibration_weight * 1.0
            total_weight += vibration_weight
        
        # RFID unauthorized access
        if sensor_data.get('rfid_unauthorized', False):
            rfid_weight = self.weights.get('rfid_unauthorized', 0.7)
            score += rfid_weight * 1.0
            total_weight += rfid_weight
        
        # Normalize score
        if total_weight > 0:
            score = score / total_weight
        
        return min(score, 1.0)
    
    def _get_threat_level(self, confidence: float) -> float:
        """Convert confidence to threat level (0-1)"""
        return confidence
    
    def _get_threat_level_name(self, level: float) -> str:
        """Get threat level name"""
        thresholds = self.thresholds
        
        if level >= thresholds.get('critical', 0.9):
            return "CRITICAL"
        elif level >= thresholds.get('high', 0.8):
            return "HIGH"
        elif level >= thresholds.get('medium', 0.6):
            return "MEDIUM"
        elif level >= thresholds.get('low', 0.3):
            return "LOW"
        else:
            return "NORMAL"
    
    def _classify_event(self, vision_data: Dict, sensor_data: Dict, confidence: float) -> str:
        """Classify event type based on sensor combination"""
        
        # Weapon detected (HIGHEST PRIORITY)
        if vision_data.get('threat_type') == 'WEAPON':
            if sensor_data.get('sound_detected') and 'gunshot' in str(sensor_data.get('sound_type', '')):
                return "ARMED_ATTACK"
            return "WEAPON_DETECTED"
        
        # Legacy weapon detection
        if vision_data.get('threat_type') in ['gun', 'knife', 'weapon', 'rifle']:
            if sensor_data.get('sound_detected') and 'gunshot' in str(sensor_data.get('sound_type', '')):
                return "ARMED_ATTACK"
            return "WEAPON_DETECTED"
        
        # Violence detected
        if vision_data.get('threat_type') == 'Violence':
            if sensor_data.get('sound_detected'):
                return "VIOLENT_ASSAULT"
            return "VIOLENCE_DETECTED"
        
        # Unauthorized access
        if sensor_data.get('rfid_unauthorized'):
            if sensor_data.get('pir_motion'):
                return "UNAUTHORIZED_ENTRY"
            return "ACCESS_VIOLATION"
        
        # Break-in attempt
        if sensor_data.get('vibration_detected') and sensor_data.get('sound_detected'):
            if 'glass_break' in str(sensor_data.get('sound_type', '')):
                return "BREAK_IN"
            return "FORCED_ENTRY"
        
        # Suspicious activity
        if vision_data.get('is_threat') or sensor_data.get('pir_motion'):
            return "SUSPICIOUS_ACTIVITY"
        
        return "UNKNOWN"
    
    def _get_vision_contribution(self, vision_data: Dict) -> Dict:
        """Get vision data contribution details"""
        return {
            'threat_detected': vision_data.get('is_threat', False),
            'threat_type': vision_data.get('threat_type'),
            'confidence': vision_data.get('threat_level', 0.0),
            'num_detections': len(vision_data.get('detections', []))
        }
    
    def _get_sensor_contribution(self, sensor_data: Dict) -> Dict:
        """Get sensor data contribution details"""
        return {
            'pir_motion': sensor_data.get('pir_motion', False),
            'sound_detected': sensor_data.get('sound_detected', False),
            'vibration_detected': sensor_data.get('vibration_detected', False),
            'rfid_unauthorized': sensor_data.get('rfid_unauthorized', False)
        }


# Example usage
if __name__ == "__main__":
    import yaml
    
    # Load config
    with open('config/config.yaml', 'r') as f:
        config = yaml.safe_load(f)
    
    engine = FusionEngine(config)
    
    # Test case 1: Weapon detected with gunshot sound
    vision_data = {
        'is_threat': True,
        'threat_level': 0.95,
        'threat_type': 'gun',
        'detections': [{'class': 'gun', 'confidence': 0.95}]
    }
    
    sensor_data = {
        'pir_motion': True,
        'sound_detected': True,
        'sound_type': 'gunshot',
        'sound_confidence': 0.9,
        'vibration_detected': False,
        'rfid_unauthorized': False
    }
    
    result = engine.fuse(vision_data, sensor_data)
    
    print("Test Case: Weapon Detection + Gunshot")
    print(f"  Fusion Confidence: {result['fusion_confidence']:.2f}")
    print(f"  Threat Level: {result['threat_level_name']}")
    print(f"  Event Type: {result['event_type']}")
    print(f"  Is Threat: {result['is_threat']}")

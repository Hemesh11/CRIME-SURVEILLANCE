"""
IoT Sensor Reader
Reads data from PIR, sound, vibration, and RFID sensors
"""

import time
import random
from typing import Dict, Any, Optional
from datetime import datetime

from utils.logger import get_logger

logger = get_logger(__name__)


class SensorReader:
    """Reads data from IoT sensors"""
    
    def __init__(self, config: Dict[str, Any]):
        """
        Initialize sensor reader
        
        Args:
            config: System configuration
        """
        self.config = config
        self.sensor_config = config.get('sensors', {})
        self.enabled = self.sensor_config.get('enabled', False)
        
        # Sensor states
        self.pir_enabled = self.sensor_config.get('pir', {}).get('enabled', False)
        self.sound_enabled = self.sensor_config.get('sound', {}).get('enabled', False)
        self.vibration_enabled = self.sensor_config.get('vibration', {}).get('enabled', False)
        self.rfid_enabled = self.sensor_config.get('rfid', {}).get('enabled', False)
        
        # Try to import GPIO (Raspberry Pi)
        self.gpio_available = False
        try:
            import RPi.GPIO as GPIO
            self.GPIO = GPIO
            self.gpio_available = True
            self._setup_gpio()
            logger.info("GPIO initialized for Raspberry Pi")
        except ImportError:
            logger.info("RPi.GPIO not available. Using simulated sensors.")
        
        logger.info(f"Sensor reader initialized. Enabled: {self.enabled}")
    
    def _setup_gpio(self):
        """Setup GPIO pins"""
        if not self.gpio_available:
            return
        
        self.GPIO.setmode(self.GPIO.BCM)
        
        # PIR sensor
        if self.pir_enabled:
            pir_pin = self.sensor_config['pir'].get('gpio_pin', 17)
            self.GPIO.setup(pir_pin, self.GPIO.IN)
            logger.info(f"PIR sensor configured on GPIO {pir_pin}")
        
        # Sound sensor
        if self.sound_enabled:
            sound_pin = self.sensor_config['sound'].get('gpio_pin', 27)
            self.GPIO.setup(sound_pin, self.GPIO.IN)
            logger.info(f"Sound sensor configured on GPIO {sound_pin}")
        
        # Vibration sensor
        if self.vibration_enabled:
            vibration_pin = self.sensor_config['vibration'].get('gpio_pin', 22)
            self.GPIO.setup(vibration_pin, self.GPIO.IN)
            logger.info(f"Vibration sensor configured on GPIO {vibration_pin}")
    
    def read_all(self) -> Dict[str, Any]:
        """
        Read all sensors
        
        Returns:
            Dictionary with sensor readings
        """
        if not self.enabled:
            return {}
        
        data = {
            'timestamp': datetime.now().isoformat(),
            'pir_motion': self._read_pir(),
            'sound_detected': self._read_sound(),
            'sound_type': None,
            'sound_confidence': 0.0,
            'vibration_detected': self._read_vibration(),
            'rfid_unauthorized': self._read_rfid()
        }
        
        # Add sound type if detected
        if data['sound_detected']:
            data['sound_type'], data['sound_confidence'] = self._classify_sound()
        
        return data
    
    def _read_pir(self) -> bool:
        """Read PIR motion sensor"""
        if not self.pir_enabled:
            return False
        
        if self.gpio_available:
            pir_pin = self.sensor_config['pir'].get('gpio_pin', 17)
            motion = self.GPIO.input(pir_pin) == self.GPIO.HIGH
            if motion:
                logger.debug("PIR: Motion detected")
            return motion
        else:
            # Simulate for demo (10% chance of motion)
            return random.random() < 0.1
    
    def _read_sound(self) -> bool:
        """Read sound/acoustic sensor"""
        if not self.sound_enabled:
            return False
        
        if self.gpio_available:
            sound_pin = self.sensor_config['sound'].get('gpio_pin', 27)
            sound = self.GPIO.input(sound_pin) == self.GPIO.HIGH
            if sound:
                logger.debug("SOUND: Detected")
            return sound
        else:
            # Simulate for demo (5% chance of sound)
            return random.random() < 0.05
    
    def _read_vibration(self) -> bool:
        """Read vibration sensor"""
        if not self.vibration_enabled:
            return False
        
        if self.gpio_available:
            vibration_pin = self.sensor_config['vibration'].get('gpio_pin', 22)
            vibration = self.GPIO.input(vibration_pin) == self.GPIO.HIGH
            if vibration:
                logger.debug("VIBRATION: Detected")
            return vibration
        else:
            # Simulate for demo (3% chance of vibration)
            return random.random() < 0.03
    
    def _read_rfid(self) -> bool:
        """Read RFID sensor for unauthorized access"""
        if not self.rfid_enabled:
            return False
        
        # RFID reading implementation
        # This is a placeholder - actual implementation would use RFID library
        
        # Simulate for demo (2% chance of unauthorized)
        return random.random() < 0.02
    
    def _classify_sound(self) -> tuple:
        """
        Classify sound type (placeholder)
        
        Returns:
            (sound_type, confidence)
        """
        # In production, use audio classification model
        sound_types = ['gunshot', 'glass_break', 'scream', 'explosion', 'unknown']
        
        # Simulate
        sound_type = random.choice(sound_types)
        confidence = random.uniform(0.6, 0.95)
        
        return sound_type, confidence
    
    def cleanup(self):
        """Cleanup GPIO resources"""
        if self.gpio_available:
            self.GPIO.cleanup()
            logger.info("GPIO cleaned up")


class MockSensorReader(SensorReader):
    """Mock sensor reader for testing without hardware"""
    
    def __init__(self, config: Dict[str, Any]):
        # Don't try to initialize GPIO
        self.config = config
        self.sensor_config = config.get('sensors', {})
        self.enabled = True
        
        self.pir_enabled = True
        self.sound_enabled = True
        self.vibration_enabled = True
        self.rfid_enabled = True
        
        self.gpio_available = False
        
        logger.info("Mock sensor reader initialized")
    
    def simulate_threat(self) -> Dict[str, Any]:
        """Simulate a threat scenario"""
        return {
            'timestamp': datetime.now().isoformat(),
            'pir_motion': True,
            'sound_detected': True,
            'sound_type': 'gunshot',
            'sound_confidence': 0.92,
            'vibration_detected': True,
            'rfid_unauthorized': False
        }


# Example usage
if __name__ == "__main__":
    import yaml
    
    # Load config
    with open('config/config.yaml', 'r') as f:
        config = yaml.safe_load(f)
    
    # Test sensor reader
    sensor_reader = SensorReader(config)
    
    print("Reading sensors for 10 seconds...")
    
    for i in range(10):
        data = sensor_reader.read_all()
        
        print(f"\n[{i+1}] Sensor Data:")
        print(f"  PIR Motion: {data.get('pir_motion', False)}")
        print(f"  Sound: {data.get('sound_detected', False)}")
        if data.get('sound_detected'):
            print(f"    Type: {data.get('sound_type')}")
            print(f"    Confidence: {data.get('sound_confidence', 0):.2%}")
        print(f"  Vibration: {data.get('vibration_detected', False)}")
        print(f"  RFID Unauthorized: {data.get('rfid_unauthorized', False)}")
        
        time.sleep(1)
    
    sensor_reader.cleanup()

"""
Main Application Entry Point
Runs the complete Smart Surveillance System
"""

import cv2
import yaml
import argparse
import time
from pathlib import Path
from datetime import datetime
from typing import Dict, Any

from utils.logger import get_logger
from utils.video_utils import VideoStream, FrameBuffer, create_clip
from edge.camera_stream import CameraHandler
from edge.privacy_filter import PrivacyFilter
from edge.edge_processor import EdgeProcessor
from fusion.fusion_engine import FusionEngine
from alerts.alert_manager import AlertManager

logger = get_logger(__name__)


class SmartSurveillanceSystem:
    """Main surveillance system coordinator"""
    
    def __init__(self, config_path: str = "config/config.yaml"):
        """
        Initialize the surveillance system
        
        Args:
            config_path: Path to configuration file
        """
        logger.info("="*60)
        logger.info("🧠 Smart Surveillance System Initializing...")
        logger.info("="*60)
        
        # Load configuration
        self.config = self._load_config(config_path)
        
        # Initialize components
        self.video_stream = None
        self.privacy_filter = None
        self.edge_processor = None
        self.fusion_engine = None
        self.alert_manager = None
        self.frame_buffer = FrameBuffer(max_size=30)
        
        # Runtime state
        self.running = False
        self.stats = {
            'frames_processed': 0,
            'threats_detected': 0,
            'alerts_sent': 0,
            'start_time': None
        }
        
        self._initialize_components()
    
    def _load_config(self, config_path: str) -> Dict[str, Any]:
        """Load configuration from YAML file"""
        try:
            with open(config_path, 'r') as f:
                config = yaml.safe_load(f)
            logger.info(f"Configuration loaded from {config_path}")
            return config
        except Exception as e:
            logger.error(f"Failed to load configuration", exception=e)
            raise
    
    def _initialize_components(self):
        """Initialize all system components"""
        try:
            # Video Stream
            camera_config = self.config['edge']['camera']
            logger.info(f"Initializing video stream from source: {camera_config['source']}")
            self.video_stream = VideoStream(
                source=camera_config['source'],
                resolution=tuple(camera_config['resolution']),
                fps=camera_config['fps']
            )
            
            # Privacy Filter
            if self.config['edge']['privacy']['enabled']:
                logger.info("Initializing privacy filter (face blurring)")
                self.privacy_filter = PrivacyFilter(
                    blur_faces=self.config['edge']['privacy']['blur_faces'],
                    blur_kernel_size=tuple(self.config['edge']['privacy']['blur_kernel_size'])
                )
            
            # Edge Processor (AI Models)
            logger.info("Initializing edge processor with AI models...")
            self.edge_processor = EdgeProcessor(config=self.config)
            
            # Fusion Engine
            if self.config['fusion']['enabled']:
                logger.info("Initializing multi-modal fusion engine...")
                self.fusion_engine = FusionEngine(config=self.config)
            
            # Alert Manager
            if self.config['alerts']['enabled']:
                logger.info("Initializing alert system...")
                self.alert_manager = AlertManager(config=self.config)
            
            logger.info("✓ All components initialized successfully")
            
        except Exception as e:
            logger.critical("Failed to initialize components", exception=e)
            raise
    
    def start(self):
        """Start the surveillance system"""
        logger.info("🚀 Starting Smart Surveillance System...")
        
        try:
            # Start video stream
            self.video_stream.start()
            time.sleep(1)  # Allow camera to warm up
            
            if not self.video_stream.is_opened():
                raise RuntimeError("Failed to start video stream")
            
            self.running = True
            self.stats['start_time'] = datetime.now()
            
            logger.info("✓ System running. Press 'q' to quit.")
            
            # Main processing loop
            self._main_loop()
            
        except KeyboardInterrupt:
            logger.info("Received keyboard interrupt")
        except Exception as e:
            logger.error("System error", exception=e)
        finally:
            self.stop()
    
    def _main_loop(self):
        """Main processing loop"""
        frame_skip = self.config.get('performance', {}).get('frame_skip', 1)
        frame_count = 0
        
        while self.running:
            # Read frame
            frame = self.video_stream.read()
            
            if frame is None:
                logger.warning("No frame received")
                time.sleep(0.1)
                continue
            
            frame_count += 1
            
            # Skip frames if configured
            if frame_count % frame_skip != 0:
                continue
            
            # Add to buffer
            self.frame_buffer.add(frame)
            
            # Apply privacy filter
            if self.privacy_filter:
                frame = self.privacy_filter.apply(frame)
            
            # Process frame
            result = self._process_frame(frame)
            
            # Handle threat detection
            if result.get('is_threat', False):
                self._handle_threat(frame, result)
            
            # Display (for demo/debug)
            self._display_frame(frame, result)
            
            # Update stats
            self.stats['frames_processed'] += 1
            
            # Check for quit
            if cv2.waitKey(1) & 0xFF == ord('q'):
                logger.info("Quit signal received")
                break
    
    def _process_frame(self, frame) -> Dict[str, Any]:
        """
        Process a single frame
        
        Returns:
            Processing result dictionary
        """
        result = {
            'timestamp': datetime.now(),
            'is_threat': False,
            'threat_level': 0.0,
            'detections': [],
            'sensor_data': {},
            'alert_sent': False
        }
        
        # Vision processing (Edge Processor)
        if self.edge_processor:
            vision_result = self.edge_processor.process(frame)
            result.update(vision_result)
        
        # Sensor fusion
        if self.fusion_engine:
            fusion_result = self.fusion_engine.fuse(
                vision_data=result,
                sensor_data=result.get('sensor_data', {})
            )
            result.update(fusion_result)
        
        return result
    
    def _handle_threat(self, frame, result: Dict[str, Any]):
        """Handle detected threat"""
        threat_level = result.get('threat_level', 0.0)
        threat_type = result.get('threat_type', 'Unknown')
        
        logger.event(
            event_type="THREAT_DETECTED",
            message=f"{threat_type} detected with confidence {threat_level:.2f}",
            severity="CRITICAL" if threat_level > 0.9 else "WARNING",
            threat_level=threat_level,
            threat_type=threat_type
        )
        
        # Save event clip
        event_frames = self.frame_buffer.get_recent(n=30)
        if event_frames:
            clip_path = f"events/{datetime.now().strftime('%Y%m%d_%H%M%S')}.mp4"
            Path(clip_path).parent.mkdir(parents=True, exist_ok=True)
            create_clip(event_frames, clip_path, fps=30)
            logger.info(f"Event clip saved: {clip_path}")
            result['clip_path'] = clip_path
        
        # Send alert
        if self.alert_manager:
            self.alert_manager.send_alert(
                threat_type=threat_type,
                threat_level=threat_level,
                timestamp=result['timestamp'],
                clip_path=result.get('clip_path'),
                detections=result.get('detections', [])
            )
            result['alert_sent'] = True
            self.stats['alerts_sent'] += 1
        
        self.stats['threats_detected'] += 1
    
    def _display_frame(self, frame, result: Dict[str, Any]):
        """Display frame with overlays"""
        display = frame.copy()
        
        # Draw threat indicator
        if result.get('is_threat', False):
            color = (0, 0, 255)
            status = f"⚠️ THREAT: {result.get('threat_type', 'Unknown')}"
        else:
            color = (0, 255, 0)
            status = "✓ Normal"
        
        cv2.rectangle(display, (10, 10), (400, 60), color, -1)
        cv2.putText(display, status, (20, 45),
                   cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 255), 2)
        
        # Draw stats
        y_offset = 80
        stats_text = [
            f"Frames: {self.stats['frames_processed']}",
            f"Threats: {self.stats['threats_detected']}",
            f"Alerts: {self.stats['alerts_sent']}",
            f"FPS: {self.video_stream.get_fps():.1f}"
        ]
        
        for text in stats_text:
            cv2.putText(display, text, (10, y_offset),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 1)
            y_offset += 30
        
        # Show frame
        cv2.imshow("Smart Surveillance System", display)
    
    def stop(self):
        """Stop the surveillance system"""
        logger.info("Stopping surveillance system...")
        
        self.running = False
        
        # Stop video stream
        if self.video_stream:
            self.video_stream.stop()
        
        # Close windows
        cv2.destroyAllWindows()
        
        # Print final stats
        if self.stats['start_time']:
            runtime = datetime.now() - self.stats['start_time']
            logger.info("="*60)
            logger.info("📊 System Statistics:")
            logger.info(f"  Runtime: {runtime}")
            logger.info(f"  Frames Processed: {self.stats['frames_processed']}")
            logger.info(f"  Threats Detected: {self.stats['threats_detected']}")
            logger.info(f"  Alerts Sent: {self.stats['alerts_sent']}")
            logger.info("="*60)
        
        logger.info("✓ System stopped successfully")


def main():
    """Main entry point"""
    parser = argparse.ArgumentParser(
        description="Smart Surveillance and Crime Detection System"
    )
    parser.add_argument(
        '--config',
        type=str,
        default='config/config.yaml',
        help='Path to configuration file'
    )
    parser.add_argument(
        '--mode',
        type=str,
        choices=['demo', 'production', 'test'],
        default='demo',
        help='Operating mode'
    )
    
    args = parser.parse_args()
    
    # Create and start system
    system = SmartSurveillanceSystem(config_path=args.config)
    system.start()


if __name__ == "__main__":
    main()

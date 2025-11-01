"""
Web Dashboard for Smart Surveillance System
Flask-based real-time monitoring interface
"""

import os
import sys
import json
from datetime import datetime
from pathlib import Path
from flask import Flask, render_template, Response, jsonify, request
from flask_cors import CORS
import cv2
import numpy as np
from threading import Thread, Lock
import time
import torch

# Add project root to path
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

from edge.camera_stream import CameraHandler
from edge.edge_processor import EdgeProcessor
from edge.sensor_reader import SensorReader
from fusion.fusion_engine import FusionEngine
from alerts.alert_manager import AlertManager
from utils.logger import get_logger

logger = get_logger(__name__)

# Check GPU availability
if torch.cuda.is_available():
    DEVICE = 'cuda'
    logger.info(f"[OK] GPU detected: {torch.cuda.get_device_name(0)}")
    logger.info(f"[OK] Real-time detection will use GPU")
else:
    DEVICE = 'cpu'
    logger.info("[OK] Using CPU for detection")

# Initialize Flask app
app = Flask(__name__)
CORS(app)

# Global state
class DashboardState:
    def __init__(self):
        self.camera = None
        self.processor = None
        self.sensor_reader = None
        self.fusion_engine = None
        self.alert_manager = None
        
        self.latest_frame = None
        self.latest_detections = []
        self.sensor_data = {}
        self.alerts_history = []
        self.stats = {
            'total_detections': 0,
            'total_alerts': 0,
            'system_uptime': 0,
            'fps': 0
        }
        self.is_running = False
        self.frame_lock = Lock()
        self.start_time = datetime.now()
        self.direct_capture = None  # Fallback direct capture
        
    def initialize_system(self):
        """Initialize surveillance components"""
        try:
            logger.info("Initializing surveillance system...")
            
            # Camera - use DSHOW backend on Windows
            logger.info("Initializing camera with DSHOW backend...")
            camera_initialized = False
            
            # Try multiple camera sources and backends
            camera_configs = [
                (0, cv2.CAP_DSHOW, "Camera 0 with DSHOW"),
                (0, cv2.CAP_MSMF, "Camera 0 with MSMF"),
                (1, cv2.CAP_DSHOW, "Camera 1 with DSHOW"),
                (0, cv2.CAP_ANY, "Camera 0 with ANY backend"),
            ]
            
            for cam_id, backend, desc in camera_configs:
                if camera_initialized:
                    break
                    
                try:
                    logger.info(f"Trying: {desc}")
                    self.direct_capture = cv2.VideoCapture(cam_id, backend)
                    
                    if self.direct_capture.isOpened():
                        # Wait a moment for camera to initialize
                        import time
                        time.sleep(0.5)
                        
                        # Test frame capture
                        ret, test_frame = self.direct_capture.read()
                        
                        if ret and test_frame is not None:
                            logger.info(f"[OK] Camera initialized: {desc}")
                            logger.info(f"     Resolution: {test_frame.shape[1]}x{test_frame.shape[0]}")
                            camera_initialized = True
                            break
                        else:
                            logger.warning(f"{desc} opened but cannot read frames")
                            self.direct_capture.release()
                            self.direct_capture = None
                    else:
                        logger.warning(f"Failed to open: {desc}")
                        self.direct_capture = None
                        
                except Exception as e:
                    logger.warning(f"{desc} failed: {e}")
                    self.direct_capture = None
            
            if not camera_initialized:
                logger.error("=" * 60)
                logger.error("NO WORKING CAMERA FOUND!")
                logger.error("Possible causes:")
                logger.error("  1. Camera is being used by another app (Zoom, Teams, etc.)")
                logger.error("  2. Camera permissions not granted")
                logger.error("  3. No camera connected")
                logger.error("Dashboard will run without video feed.")
                logger.error("=" * 60)
            
            # Edge processor - create proper config
            processor_config = {
                'processing': {
                    'enabled': True,
                    'privacy_filter': False  # Disabled for better detection
                },
                'models': {
                    'object_detection': {
                        'enabled': True,
                        'model': 'yolov8n',  # Fast model for general objects
                        'confidence_threshold': 0.25,  # Lower threshold for better detection
                        'device': DEVICE  # Auto-detected: 'cuda' or 'cpu'
                    },
                    'weapon_detection': {
                        'enabled': True,
                        'model': 'models/weapon_detection/weapon_detector9/weights/best.pt',  # Trained weapon model
                        'confidence_threshold': 0.40,  # Higher threshold for weapons (precision)
                        'device': DEVICE,  # Auto-detected: 'cuda' or 'cpu'
                        'classes': ['knife', 'pistol']
                    },
                    'violence_detection': {
                        'enabled': False
                    }
                }
            }
            self.processor = EdgeProcessor(processor_config)
            logger.info(f"[OK] Edge processor initialized on {DEVICE.upper()}")
            
            # Sensor reader (will fail gracefully if not on Pi)
            try:
                # Need to pass config - let's create minimal config
                sensor_config = {
                    'sensors': {
                        'enabled': True,
                        'pir': {'enabled': True},
                        'sound': {'enabled': True},
                        'vibration': {'enabled': True},
                        'rfid': {'enabled': True}
                    }
                }
                self.sensor_reader = SensorReader(sensor_config)
                logger.info("[OK] IoT sensors initialized")
            except Exception as e:
                logger.warning(f"IoT sensors not available: {e}")
                self.sensor_reader = None
            
            # Fusion engine
            fusion_config = {'fusion': {'enabled': True}}
            self.fusion_engine = FusionEngine(fusion_config)
            logger.info("[OK] Fusion engine initialized")
            
            # Alert manager
            alert_config = {
                'alerts': {
                    'email': {'enabled': False},
                    'sms': {'enabled': False}
                }
            }
            self.alert_manager = AlertManager(alert_config)
            logger.info("[OK] Alert manager initialized")
            
            self.is_running = True
            logger.info("[OK] System initialized successfully")
            
            return True
            
        except Exception as e:
            logger.error(f"System initialization failed: {e}")
            return False
    
    def process_frame(self, frame):
        """Process single frame"""
        try:
            # Edge processing
            processed_data = self.processor.process(frame)
            
            # Get sensor data
            if self.sensor_reader:
                self.sensor_data = self.sensor_reader.read_all()
            else:
                self.sensor_data = {
                    'pir': False,
                    'sound': 0,
                    'vibration': False,
                    'rfid': None
                }
            
            # Fusion assessment
            fusion_result = self.fusion_engine.fuse(
                processed_data, self.sensor_data
            )
            threat_level = fusion_result.get('threat_level', 0)
            confidence = fusion_result.get('fusion_confidence', 0)
            
            # Update stats
            self.latest_detections = processed_data.get('detections', [])
            self.stats['total_detections'] += len(self.latest_detections)
            self.stats['fps'] = processed_data.get('fps', 0)
            
            # Check for alerts
            if threat_level >= 0.7:
                timestamp = datetime.now()
                alert_data = {
                    'timestamp': timestamp.isoformat(),
                    'threat_level': threat_level,
                    'confidence': confidence,
                    'detections': self.latest_detections,
                    'sensors': self.sensor_data
                }
                
                # Send alert with correct parameters
                self.alert_manager.send_alert(
                    threat_type=fusion_result.get('event_type', 'UNKNOWN_THREAT'),
                    threat_level=threat_level,
                    timestamp=timestamp,
                    detections=self.latest_detections
                )
                
                # Add to history
                self.alerts_history.insert(0, alert_data)
                if len(self.alerts_history) > 100:
                    self.alerts_history.pop()
                
                self.stats['total_alerts'] += 1
            
            # Annotate frame
            annotated_frame = self._annotate_frame(frame, processed_data, threat_level)
            
            with self.frame_lock:
                self.latest_frame = annotated_frame
            
            return annotated_frame
            
        except Exception as e:
            logger.error(f"Frame processing error: {e}")
            return frame
    
    def _annotate_frame(self, frame, processed_data, threat_level):
        """Add annotations to frame"""
        annotated = frame.copy()
        
        # Draw detections
        for det in processed_data.get('detections', []):
            x1, y1, x2, y2 = det['bbox']
            label = det['label']
            conf = det['confidence']
            
            # Color based on object type
            is_weapon = det.get('is_weapon', False)
            if is_weapon or 'weapon' in label.lower() or 'gun' in label.lower() or 'knife' in label.lower() or 'pistol' in label.lower():
                color = (0, 0, 255)  # Red for weapons
                label = f"⚠️ WEAPON: {label}"  # Add warning prefix
            elif 'person' in label.lower():
                color = (0, 255, 0)  # Green for persons
            else:
                color = (255, 255, 0)  # Yellow for others
            
            # Draw box (thicker for weapons)
            thickness = 3 if is_weapon else 2
            cv2.rectangle(annotated, (x1, y1), (x2, y2), color, thickness)
            
            # Draw label
            label_text = f"{label} {conf:.2f}"
            cv2.putText(annotated, label_text, (x1, y1-10),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, color, 2)
        
        # Draw threat level bar
        bar_width = 200
        bar_height = 20
        bar_x = 10
        bar_y = frame.shape[0] - 40
        
        # Background
        cv2.rectangle(annotated, (bar_x, bar_y), 
                     (bar_x + bar_width, bar_y + bar_height),
                     (50, 50, 50), -1)
        
        # Threat level
        threat_width = int(bar_width * threat_level)
        threat_color = (0, int(255 * (1-threat_level)), int(255 * threat_level))
        cv2.rectangle(annotated, (bar_x, bar_y),
                     (bar_x + threat_width, bar_y + bar_height),
                     threat_color, -1)
        
        # Text
        cv2.putText(annotated, f"Threat: {threat_level:.2f}",
                   (bar_x, bar_y - 5),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
        
        return annotated

# Global state instance
state = DashboardState()


# Routes
@app.route('/')
def index():
    """Main dashboard page"""
    return render_template('dashboard.html')


@app.route('/api/status')
def get_status():
    """Get system status"""
    uptime = (datetime.now() - state.start_time).total_seconds()
    
    return jsonify({
        'status': 'running' if state.is_running else 'stopped',
        'uptime': uptime,
        'camera_active': state.camera is not None,
        'sensors_active': state.sensor_reader is not None
    })


@app.route('/api/stats')
def get_stats():
    """Get system statistics"""
    uptime = (datetime.now() - state.start_time).total_seconds()
    state.stats['system_uptime'] = uptime
    
    return jsonify(state.stats)


@app.route('/api/detections')
def get_detections():
    """Get latest detections"""
    return jsonify({
        'timestamp': datetime.now().isoformat(),
        'detections': state.latest_detections
    })


@app.route('/api/sensors')
def get_sensors():
    """Get sensor readings"""
    return jsonify({
        'timestamp': datetime.now().isoformat(),
        'sensors': state.sensor_data
    })


@app.route('/api/alerts')
def get_alerts():
    """Get alerts history"""
    limit = request.args.get('limit', 50, type=int)
    return jsonify({
        'alerts': state.alerts_history[:limit]
    })


@app.route('/api/control/<action>', methods=['POST'])
def control_system(action):
    """Control system (start/stop/reset)"""
    try:
        if action == 'start':
            if not state.is_running:
                if state.initialize_system():
                    return jsonify({'success': True, 'message': 'System started'})
                else:
                    return jsonify({'success': False, 'message': 'Failed to start system'}), 500
            else:
                return jsonify({'success': True, 'message': 'System already running'})
        
        elif action == 'stop':
            state.is_running = False
            if state.camera:
                state.camera.stop()
            return jsonify({'success': True, 'message': 'System stopped'})
        
        elif action == 'reset':
            state.alerts_history.clear()
            state.stats = {
                'total_detections': 0,
                'total_alerts': 0,
                'system_uptime': 0,
                'fps': 0
            }
            return jsonify({'success': True, 'message': 'System reset'})
        
        else:
            return jsonify({'success': False, 'message': 'Invalid action'}), 400
    
    except Exception as e:
        logger.error(f"Control action failed: {e}")
        return jsonify({'success': False, 'message': str(e)}), 500


def generate_frames():
    """Generate video frames for streaming"""
    import time
    logger.info("=== VIDEO STREAM STARTED ===")
    logger.info(f"State: direct_capture={state.direct_capture is not None}, camera={state.camera is not None}, is_running={state.is_running}")
    
    if state.direct_capture:
        logger.info(f"Direct capture isOpened: {state.direct_capture.isOpened()}")
    
    frame_count = 0
    failed_reads = 0
    max_failed_reads = 10
    
    while True:
        try:
            # Always try to get frames (even if system is "stopped" for monitoring)
            frame = None
            
            # Try direct capture first
            if state.direct_capture and state.direct_capture.isOpened():
                ret, frame = state.direct_capture.read()
                
                if not ret or frame is None:
                    failed_reads += 1
                    if frame_count < 3 or failed_reads % 30 == 0:  # Log first 3 and every 30 failures
                        logger.warning(f"Direct capture read failed ({failed_reads} times): ret={ret}")
                    
                    # Try to reconnect after too many failures
                    if failed_reads >= max_failed_reads:
                        logger.warning("Too many failed reads, attempting camera reconnection...")
                        try:
                            state.direct_capture.release()
                            time.sleep(1)
                            state.direct_capture = cv2.VideoCapture(0, cv2.CAP_DSHOW)
                            if state.direct_capture.isOpened():
                                logger.info("[OK] Camera reconnected successfully")
                                failed_reads = 0
                            else:
                                logger.error("Camera reconnection failed")
                        except Exception as reconnect_err:
                            logger.error(f"Camera reconnection error: {reconnect_err}")
                    
                    frame = None
                else:
                    # Successful read
                    if failed_reads > 0:
                        logger.info(f"Camera recovered after {failed_reads} failed reads")
                    failed_reads = 0
                    
                    if frame_count < 3:
                        logger.info(f"Direct capture read: ret={ret}, frame={'OK' if frame is not None else 'None'}")
            elif frame_count < 3:
                logger.warning(f"Direct capture not available: exists={state.direct_capture is not None}, opened={state.direct_capture.isOpened() if state.direct_capture else 'N/A'}")
            
            # Try camera handler as backup
            if frame is None and state.camera:
                frame = state.camera.read()
                if frame_count < 3:
                    logger.info(f"Camera handler read: frame={'OK' if frame is not None else 'None'}")
            
            if frame is not None:
                # Only process if system is running, otherwise just show raw feed
                if state.is_running:
                    try:
                        processed_frame = state.process_frame(frame)
                    except Exception as proc_err:
                        logger.error(f"Frame processing error: {proc_err}")
                        processed_frame = frame  # Show raw frame if processing fails
                else:
                    # System stopped - show raw frame with overlay
                    processed_frame = frame.copy()
                    cv2.putText(processed_frame, 'MONITORING MODE (System Stopped)', (10, 30),
                               cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 255), 2)
                
                # Log first few frames
                frame_count += 1
                if frame_count <= 3:
                    logger.info(f"Streaming frame #{frame_count}, shape: {processed_frame.shape}, system_running: {state.is_running}")
                
                # Encode as JPEG
                ret, buffer = cv2.imencode('.jpg', processed_frame,
                                          [cv2.IMWRITE_JPEG_QUALITY, 85])
                
                if ret:
                    frame_bytes = buffer.tobytes()
                    yield (b'--frame\r\n'
                           b'Content-Type: image/jpeg\r\n\r\n' + frame_bytes + b'\r\n')
            else:
                # If no frame, generate a placeholder
                placeholder = np.zeros((480, 640, 3), dtype=np.uint8)
                cv2.putText(placeholder, 'No Camera Signal', (180, 220),
                           cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 2)
                cv2.putText(placeholder, 'Check camera permissions', (150, 270),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 1)
                ret, buffer = cv2.imencode('.jpg', placeholder)
                if ret:
                    frame_bytes = buffer.tobytes()
                    yield (b'--frame\r\n'
                           b'Content-Type: image/jpeg\r\n\r\n' + frame_bytes + b'\r\n')
            
            time.sleep(0.033)  # ~30 FPS
        
        except Exception as e:
            logger.error(f"Frame generation error: {e}")
            # Generate error frame
            error_frame = np.zeros((480, 640, 3), dtype=np.uint8)
            cv2.putText(error_frame, f'Error: {str(e)[:40]}', (50, 240),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)
            ret, buffer = cv2.imencode('.jpg', error_frame)
            if ret:
                frame_bytes = buffer.tobytes()
                yield (b'--frame\r\n'
                       b'Content-Type: image/jpeg\r\n\r\n' + frame_bytes + b'\r\n')
            time.sleep(1)


@app.route('/video_feed')
def video_feed():
    """Video streaming route"""
    logger.info("[VIDEO FEED] Client requesting video stream")
    return Response(generate_frames(),
                   mimetype='multipart/x-mixed-replace; boundary=frame')


@app.route('/api/camera/snapshot')
def get_snapshot():
    """Get current frame snapshot"""
    try:
        with state.frame_lock:
            if state.latest_frame is not None:
                ret, buffer = cv2.imencode('.jpg', state.latest_frame)
                if ret:
                    return Response(buffer.tobytes(), mimetype='image/jpeg')
        
        return jsonify({'error': 'No frame available'}), 404
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500


def run_server(host='0.0.0.0', port=5000, debug=False):
    """Run Flask server"""
    logger.info(f"Starting web dashboard on http://{host}:{port}")
    
    # Initialize system
    if state.initialize_system():
        logger.info("[OK] System ready")
        
        # Run Flask
        app.run(host=host, port=port, debug=debug, threaded=True)
    else:
        logger.error("Failed to initialize system")


if __name__ == '__main__':
    run_server(debug=False)  # FIXED: debug=True causes camera stream issues

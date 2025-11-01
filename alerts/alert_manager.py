"""
Alert Manager
Coordinates all alert mechanisms (email, SMS, buzzer, dashboard)
"""

import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.image import MIMEImage
from datetime import datetime
from typing import Dict, Any, List, Optional
import json

from utils.logger import get_logger

logger = get_logger(__name__)


class AlertManager:
    """Manages all alert systems"""
    
    def __init__(self, config: Dict[str, Any]):
        """
        Initialize alert manager
        
        Args:
            config: System configuration
        """
        self.config = config
        self.alert_config = config.get('alerts', {})
        
        # Initialize alert mechanisms
        self.email_enabled = self.alert_config.get('email', {}).get('enabled', False)
        self.sms_enabled = self.alert_config.get('sms', {}).get('enabled', False)
        self.buzzer_enabled = self.alert_config.get('buzzer', {}).get('enabled', False)
        
        # Alert history
        self.alert_history: List[Dict] = []
        
        logger.info(f"Alert manager initialized. Email: {self.email_enabled}, "
                   f"SMS: {self.sms_enabled}, Buzzer: {self.buzzer_enabled}")
    
    def send_alert(self, 
                   threat_type: str,
                   threat_level: float,
                   timestamp: datetime,
                   clip_path: Optional[str] = None,
                   detections: Optional[List[Dict]] = None):
        """
        Send alert through all enabled channels
        
        Args:
            threat_type: Type of threat detected
            threat_level: Threat confidence (0-1)
            timestamp: Time of detection
            clip_path: Path to saved video clip
            detections: List of detections
        """
        logger.warning(f"[ALERT] SENDING ALERT: {threat_type} (Level: {threat_level:.2f})")
        
        # Create alert data
        alert_data = {
            'id': len(self.alert_history) + 1,
            'threat_type': threat_type,
            'threat_level': threat_level,
            'timestamp': timestamp.isoformat(),
            'clip_path': clip_path,
            'detections': detections or []
        }
        
        # Store in history
        self.alert_history.append(alert_data)
        
        # Send through enabled channels
        if self.email_enabled:
            self._send_email_alert(alert_data)
        
        if self.sms_enabled:
            self._send_sms_alert(alert_data)
        
        if self.buzzer_enabled:
            self._trigger_buzzer(alert_data)
        
        logger.info(f"[OK] Alert sent successfully (ID: {alert_data['id']})")
    
    def _send_email_alert(self, alert_data: Dict):
        """Send email alert"""
        try:
            email_config = self.alert_config.get('email', {})
            
            sender = email_config.get('sender_email')
            password = email_config.get('sender_password')
            recipients = email_config.get('recipients', [])
            smtp_server = email_config.get('smtp_server', 'smtp.gmail.com')
            smtp_port = email_config.get('smtp_port', 587)
            
            if not sender or not password or not recipients:
                logger.warning("Email configuration incomplete. Skipping email alert.")
                return
            
            # Create message
            msg = MIMEMultipart()
            msg['From'] = sender
            msg['To'] = ', '.join(recipients)
            msg['Subject'] = f"[SECURITY ALERT] {alert_data['threat_type']} Detected"
            
            # Email body
            body = f"""
            <html>
            <body>
                <h2 style="color: red;">🚨 SECURITY ALERT</h2>
                <p><strong>Threat Type:</strong> {alert_data['threat_type']}</p>
                <p><strong>Threat Level:</strong> {alert_data['threat_level']:.2%}</p>
                <p><strong>Time:</strong> {alert_data['timestamp']}</p>
                <p><strong>Alert ID:</strong> {alert_data['id']}</p>
                
                <h3>Detections:</h3>
                <ul>
                {''.join([f"<li>{d.get('class', 'Unknown')}: {d.get('confidence', 0):.2%}</li>" 
                         for d in alert_data.get('detections', [])])}
                </ul>
                
                <p style="color: gray;">
                This is an automated alert from the Smart Surveillance System.
                </p>
            </body>
            </html>
            """
            
            msg.attach(MIMEText(body, 'html'))
            
            # Send email
            with smtplib.SMTP(smtp_server, smtp_port) as server:
                server.starttls()
                server.login(sender, password)
                server.send_message(msg)
            
            logger.info(f"[OK] Email alert sent to {len(recipients)} recipients")
            
        except Exception as e:
            logger.error("Failed to send email alert", exception=e)
    
    def _send_sms_alert(self, alert_data: Dict):
        """Send SMS alert using Twilio"""
        try:
            sms_config = self.alert_config.get('sms', {})
            provider = sms_config.get('provider', 'twilio')
            
            if provider == 'twilio':
                self._send_twilio_sms(alert_data, sms_config)
            else:
                logger.warning(f"Unsupported SMS provider: {provider}")
                
        except Exception as e:
            logger.error("Failed to send SMS alert", exception=e)
    
    def _send_twilio_sms(self, alert_data: Dict, sms_config: Dict):
        """Send SMS using Twilio"""
        try:
            from twilio.rest import Client
            
            account_sid = sms_config.get('account_sid')
            auth_token = sms_config.get('auth_token')
            from_number = sms_config.get('from_number')
            to_numbers = sms_config.get('to_numbers', [])
            
            if not all([account_sid, auth_token, from_number, to_numbers]):
                logger.warning("Twilio configuration incomplete")
                return
            
            client = Client(account_sid, auth_token)
            
            message_body = (f"🚨 SECURITY ALERT\n"
                           f"Type: {alert_data['threat_type']}\n"
                           f"Level: {alert_data['threat_level']:.0%}\n"
                           f"Time: {alert_data['timestamp']}")
            
            for to_number in to_numbers:
                message = client.messages.create(
                    body=message_body,
                    from_=from_number,
                    to=to_number
                )
                logger.info(f"[OK] SMS sent to {to_number} (SID: {message.sid})")
                
        except ImportError:
            logger.warning("Twilio library not installed. Install with: pip install twilio")
        except Exception as e:
            logger.error("Failed to send Twilio SMS", exception=e)
    
    def _trigger_buzzer(self, alert_data: Dict):
        """Trigger hardware buzzer"""
        try:
            buzzer_config = self.alert_config.get('buzzer', {})
            gpio_pin = buzzer_config.get('gpio_pin', 23)
            duration = buzzer_config.get('duration_seconds', 10)
            
            # Check if running on Raspberry Pi
            try:
                import RPi.GPIO as GPIO
                
                GPIO.setmode(GPIO.BCM)
                GPIO.setup(gpio_pin, GPIO.OUT)
                
                # Beep pattern
                for _ in range(int(duration)):
                    GPIO.output(gpio_pin, GPIO.HIGH)
                    time.sleep(0.5)
                    GPIO.output(gpio_pin, GPIO.LOW)
                    time.sleep(0.5)
                
                GPIO.cleanup()
                
                logger.info("[OK] Buzzer alert triggered")
                
            except ImportError:
                logger.debug("RPi.GPIO not available. Simulating buzzer alert.")
                print(f"🔔 BUZZER ALERT: {alert_data['threat_type']}")
                
        except Exception as e:
            logger.error("Failed to trigger buzzer", exception=e)
    
    def get_recent_alerts(self, limit: int = 10) -> List[Dict]:
        """Get recent alerts"""
        return self.alert_history[-limit:]
    
    def get_alert_count(self) -> int:
        """Get total alert count"""
        return len(self.alert_history)


# Example usage
if __name__ == "__main__":
    import yaml
    import time
    
    # Load config
    with open('config/config.yaml', 'r') as f:
        config = yaml.safe_load(f)
    
    # Test alert manager
    alert_manager = AlertManager(config)
    
    # Send test alert
    alert_manager.send_alert(
        threat_type="WEAPON_DETECTED",
        threat_level=0.95,
        timestamp=datetime.now(),
        detections=[
            {'class': 'gun', 'confidence': 0.95},
            {'class': 'person', 'confidence': 0.87}
        ]
    )
    
    # Get recent alerts
    recent = alert_manager.get_recent_alerts(limit=5)
    print(f"\nRecent alerts: {len(recent)}")
    for alert in recent:
        print(f"  - {alert['threat_type']}: {alert['threat_level']:.0%}")

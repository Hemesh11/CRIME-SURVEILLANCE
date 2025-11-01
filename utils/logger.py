"""
Logging Utility for Smart Surveillance System
Provides structured logging with different levels and output formats
"""

import os
import sys
import logging
from logging.handlers import RotatingFileHandler
from datetime import datetime
from pathlib import Path
import yaml
from typing import Optional


class SurveillanceLogger:
    """Custom logger for the surveillance system"""
    
    def __init__(self, name: str, config_path: str = "config/config.yaml"):
        self.name = name
        self.logger = logging.getLogger(name)
        self._setup_logger(config_path)
        
    def _setup_logger(self, config_path: str):
        """Setup logger with configuration"""
        
        # Load configuration
        try:
            with open(config_path, 'r') as f:
                config = yaml.safe_load(f)
            log_config = config.get('logging', {})
        except Exception as e:
            # Default configuration if config file not found
            log_config = {
                'level': 'INFO',
                'format': '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
                'log_to_file': True,
                'log_file_path': 'logs/system.log',
                'max_file_size_mb': 100,
                'backup_count': 5
            }
        
        # Set log level
        level = getattr(logging, log_config.get('level', 'INFO').upper())
        self.logger.setLevel(level)
        
        # Clear existing handlers
        self.logger.handlers.clear()
        
        # Create formatters
        log_format = log_config.get('format', 
                                     '%(asctime)s - %(name)s - %(levelname)s - %(message)s')
        formatter = logging.Formatter(log_format)
        
        # Console handler with colors
        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setLevel(level)
        console_handler.setFormatter(ColoredFormatter(log_format))
        self.logger.addHandler(console_handler)
        
        # File handler
        if log_config.get('log_to_file', True):
            log_file = log_config.get('log_file_path', 'logs/system.log')
            log_dir = os.path.dirname(log_file)
            
            # Create log directory if it doesn't exist
            if log_dir:
                Path(log_dir).mkdir(parents=True, exist_ok=True)
            
            max_bytes = log_config.get('max_file_size_mb', 100) * 1024 * 1024
            backup_count = log_config.get('backup_count', 5)
            
            file_handler = RotatingFileHandler(
                log_file,
                maxBytes=max_bytes,
                backupCount=backup_count
            )
            file_handler.setLevel(level)
            file_handler.setFormatter(formatter)
            self.logger.addHandler(file_handler)
    
    def debug(self, message: str, **kwargs):
        """Log debug message"""
        self.logger.debug(message, extra=kwargs)
    
    def info(self, message: str, **kwargs):
        """Log info message"""
        self.logger.info(message, extra=kwargs)
    
    def warning(self, message: str, **kwargs):
        """Log warning message"""
        self.logger.warning(message, extra=kwargs)
    
    def error(self, message: str, exception: Optional[Exception] = None, **kwargs):
        """Log error message"""
        if exception:
            self.logger.error(f"{message}: {str(exception)}", exc_info=True, extra=kwargs)
        else:
            self.logger.error(message, extra=kwargs)
    
    def critical(self, message: str, exception: Optional[Exception] = None, **kwargs):
        """Log critical message"""
        if exception:
            self.logger.critical(f"{message}: {str(exception)}", exc_info=True, extra=kwargs)
        else:
            self.logger.critical(message, extra=kwargs)
    
    def event(self, event_type: str, message: str, severity: str = "INFO", **kwargs):
        """Log a security event"""
        event_data = {
            'timestamp': datetime.now().isoformat(),
            'event_type': event_type,
            'severity': severity,
            'message': message,
            **kwargs
        }
        
        log_message = f"[EVENT:{event_type}] {message}"
        
        if severity == "CRITICAL":
            self.logger.critical(log_message, extra=event_data)
        elif severity == "ERROR":
            self.logger.error(log_message, extra=event_data)
        elif severity == "WARNING":
            self.logger.warning(log_message, extra=event_data)
        else:
            self.logger.info(log_message, extra=event_data)


class ColoredFormatter(logging.Formatter):
    """Colored formatter for console output"""
    
    COLORS = {
        'DEBUG': '\033[36m',      # Cyan
        'INFO': '\033[32m',       # Green
        'WARNING': '\033[33m',    # Yellow
        'ERROR': '\033[31m',      # Red
        'CRITICAL': '\033[35m',   # Magenta
        'RESET': '\033[0m'        # Reset
    }
    
    def format(self, record):
        # Add color to level name
        levelname = record.levelname
        if levelname in self.COLORS:
            record.levelname = f"{self.COLORS[levelname]}{levelname}{self.COLORS['RESET']}"
        
        return super().format(record)


# Singleton logger instance
_loggers = {}


def get_logger(name: str, config_path: str = "config/config.yaml") -> SurveillanceLogger:
    """Get or create a logger instance"""
    if name not in _loggers:
        _loggers[name] = SurveillanceLogger(name, config_path)
    return _loggers[name]


# Example usage
if __name__ == "__main__":
    logger = get_logger("test")
    
    logger.debug("This is a debug message")
    logger.info("System started successfully")
    logger.warning("High CPU usage detected")
    logger.error("Failed to connect to camera", Exception("Connection timeout"))
    logger.critical("System security breach detected!")
    
    logger.event(
        event_type="WEAPON_DETECTED",
        message="Gun detected in main entrance",
        severity="CRITICAL",
        location="Camera_01",
        confidence=0.95
    )

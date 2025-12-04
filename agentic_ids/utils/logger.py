"""
Logging utility for the IDS system
"""
import logging
import json
from datetime import datetime
from pathlib import Path
from utils.config import LOGS_DIR, LOG_LEVEL, LOG_FORMAT

class IDSLogger:
    """Centralized logging system for IDS"""
    
    def __init__(self, name: str):
        self.logger = logging.getLogger(name)
        self.logger.setLevel(getattr(logging, LOG_LEVEL))
        
        # Console handler
        console_handler = logging.StreamHandler()
        console_handler.setLevel(logging.INFO)
        console_formatter = logging.Formatter(LOG_FORMAT)
        console_handler.setFormatter(console_formatter)
        self.logger.addHandler(console_handler)
        
        # File handler
        log_file = LOGS_DIR / f"{name}_{datetime.now().strftime('%Y%m%d')}.log"
        file_handler = logging.FileHandler(log_file)
        file_handler.setLevel(logging.DEBUG)
        file_handler.setFormatter(console_formatter)
        self.logger.addHandler(file_handler)
        
        # JSON log file for structured logging
        self.json_log_file = LOGS_DIR / f"{name}_json_{datetime.now().strftime('%Y%m%d')}.log"
    
    def info(self, message: str, **kwargs):
        self.logger.info(message)
        self._log_json("INFO", message, **kwargs)
    
    def warning(self, message: str, **kwargs):
        self.logger.warning(message)
        self._log_json("WARNING", message, **kwargs)
    
    def error(self, message: str, **kwargs):
        self.logger.error(message)
        self._log_json("ERROR", message, **kwargs)
    
    def debug(self, message: str, **kwargs):
        self.logger.debug(message)
        self._log_json("DEBUG", message, **kwargs)
    
    def _log_json(self, level: str, message: str, **kwargs):
        """Write structured JSON log"""
        log_entry = {
            "timestamp": datetime.now().isoformat(),
            "level": level,
            "message": message,
            **kwargs
        }
        try:
            with open(self.json_log_file, "a") as f:
                f.write(json.dumps(log_entry) + "\n")
        except Exception as e:
            self.logger.error(f"Failed to write JSON log: {e}")


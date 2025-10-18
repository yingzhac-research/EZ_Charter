"""
Logging configuration for the chart generation workflow
"""

import logging
import sys
from pathlib import Path
from datetime import datetime


class ColoredFormatter(logging.Formatter):
    """Custom formatter with colors for console output"""
    
    # ANSI color codes
    COLORS = {
        'DEBUG': '\033[36m',      # Cyan
        'INFO': '\033[32m',       # Green
        'WARNING': '\033[33m',    # Yellow
        'ERROR': '\033[31m',      # Red
        'CRITICAL': '\033[35m',   # Magenta
    }
    RESET = '\033[0m'
    
    # Custom level colors for specific tags
    TAG_COLORS = {
        'DATA': '\033[94m',       # Blue
        'TIME': '\033[36m',       # Cyan
        'MODEL': '\033[35m',      # Magenta
        'OK': '\033[92m',         # Bright Green
        'FAILED': '\033[91m',     # Bright Red
        'FEEDBACK': '\033[93m',   # Bright Yellow
        'TOKENS': '\033[96m',     # Bright Cyan
    }
    
    def format(self, record):
        # Check if message starts with a tag [XXX]
        msg = record.getMessage()
        for tag, color in self.TAG_COLORS.items():
            if msg.startswith(f'[{tag}]'):
                return f"{color}{msg}{self.RESET}"
        
        # Default color by level
        level_color = self.COLORS.get(record.levelname, self.RESET)
        formatted = super().format(record)
        return f"{level_color}{formatted}{self.RESET}"


class WorkflowLogger:
    """
    Centralized logger for the workflow with both console and file output
    """
    
    def __init__(self, name: str = "chart_workflow", log_dir: str = "outputs/logs"):
        self.name = name
        self.log_dir = Path(log_dir)
        self.log_dir.mkdir(parents=True, exist_ok=True)
        
        # Create logger
        self.logger = logging.getLogger(name)
        self.logger.setLevel(logging.DEBUG)
        
        # Remove existing handlers to avoid duplicates
        self.logger.handlers.clear()
        
        # Setup handlers
        self._setup_console_handler()
        self._setup_file_handler()
    
    def _setup_console_handler(self):
        """Setup colored console output"""
        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setLevel(logging.INFO)
        
        # Use colored formatter for console
        console_formatter = ColoredFormatter('%(message)s')
        console_handler.setFormatter(console_formatter)
        
        self.logger.addHandler(console_handler)
    
    def _setup_file_handler(self):
        """Setup file output with timestamps"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        log_file = self.log_dir / f"workflow_{timestamp}.log"
        
        file_handler = logging.FileHandler(log_file, encoding='utf-8')
        file_handler.setLevel(logging.DEBUG)
        
        # Use detailed formatter for file
        file_formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )
        file_handler.setFormatter(file_formatter)
        
        self.logger.addHandler(file_handler)
        
        # Log the file location
        self.logger.debug(f"Log file: {log_file}")
    
    def header(self, title: str):
        """Print a header section"""
        self.logger.info("")
        self.logger.info("=" * 70)
        self.logger.info(f"  {title}")
        self.logger.info("=" * 70)
    
    def section(self, title: str):
        """Print a section divider"""
        self.logger.info("")
        self.logger.info("=" * 70)
        self.logger.info(title)
        self.logger.info("=" * 70)
    
    def data(self, message: str):
        """Log data-related information"""
        self.logger.info(f"[DATA] {message}")
    
    def time(self, message: str):
        """Log time-related information"""
        self.logger.info(f"[TIME] {message}")
    
    def model(self, message: str):
        """Log model-related information"""
        self.logger.info(f"[MODEL] {message}")
    
    def instruction(self, message: str, is_auto: bool = False):
        """Log instruction information"""
        prefix = "Auto-generated" if is_auto else "User provided"
        self.logger.info(f"[INSTRUCTION] {prefix}:")
        self.logger.info(f"  {message}")
    
    def success(self, message: str):
        """Log success message"""
        self.logger.info(f"[OK] {message}")
    
    def failure(self, message: str):
        """Log failure message"""
        self.logger.error(f"[FAILED] {message}")
    
    def feedback(self, message: str):
        """Log AI feedback"""
        self.logger.info(f"[FEEDBACK] AI reflection:")
        for line in message.split('\n'):
            self.logger.info(f"  {line}")
    
    def result(self, label: str, value: str):
        """Log a result with label"""
        self.logger.info(f"[{label}] {value}")
    
    def info(self, message: str):
        """Log general info"""
        self.logger.info(f"[INFO] {message}")
    
    def warning(self, message: str):
        """Log warning"""
        self.logger.warning(f"[WARNING] {message}")
    
    def error(self, message: str):
        """Log error"""
        self.logger.error(f"[ERROR] {message}")
    
    def debug(self, message: str):
        """Log debug information"""
        self.logger.debug(message)


# Global logger instance
_logger_instance = None


def get_logger(name: str = "chart_workflow", log_dir: str = "outputs/logs") -> WorkflowLogger:
    """
    Get or create the global logger instance
    
    Args:
        name: Logger name
        log_dir: Directory for log files
        
    Returns:
        WorkflowLogger instance
    """
    global _logger_instance
    if _logger_instance is None:
        _logger_instance = WorkflowLogger(name, log_dir)
    return _logger_instance


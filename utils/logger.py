"""
Logging Utility
Centralized logging configuration for the agent swarm system
"""

import logging
import logging.handlers
import os
import sys
from datetime import datetime
from typing import Optional

def setup_logger(name: str, level: Optional[str] = None) -> logging.Logger:
    """Set up logger with consistent configuration"""
    
    # Get log level from environment or default to INFO
    if level is None:
        level = os.getenv('LOG_LEVEL', 'INFO').upper()
    
    # Create logger
    logger = logging.getLogger(name)
    
    # Avoid duplicate handlers
    if logger.handlers:
        return logger
    
    logger.setLevel(getattr(logging, level, logging.INFO))
    
    # Create formatter
    formatter = logging.Formatter(
        fmt='%(asctime)s | %(name)s | %(levelname)s | %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    
    # Console handler
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(logging.DEBUG)
    console_handler.setFormatter(formatter)
    logger.addHandler(console_handler)
    
    # File handler (if enabled)
    log_to_file = os.getenv('LOG_TO_FILE', 'False').lower() == 'true'
    if log_to_file:
        log_file_path = os.getenv('LOG_FILE_PATH', 'moirai_swarm.log')
        max_log_size = int(os.getenv('MAX_LOG_SIZE', '10485760'))  # 10MB
        backup_count = int(os.getenv('LOG_BACKUP_COUNT', '5'))
        
        try:
            # Create rotating file handler
            file_handler = logging.handlers.RotatingFileHandler(
                log_file_path,
                maxBytes=max_log_size,
                backupCount=backup_count
            )
            file_handler.setLevel(logging.DEBUG)
            file_handler.setFormatter(formatter)
            logger.addHandler(file_handler)
            
        except Exception as e:
            logger.warning(f"Could not create file handler: {e}")
    
    return logger

def log_agent_activity(agent_id: str, activity: str, details: str = ""):
    """Log agent-specific activity"""
    logger = logging.getLogger(f"agent.{agent_id}")
    logger.info(f"{activity} | {details}")

def log_command_processing(command: str, agent: str, duration: float, success: bool):
    """Log command processing details"""
    logger = logging.getLogger("command_processor")
    status = "SUCCESS" if success else "FAILED"
    logger.info(f"Command: {command[:50]}... | Agent: {agent} | Duration: {duration:.3f}s | Status: {status}")

def log_validation_result(validation_id: int, passed: bool, issues: list):
    """Log validation results"""
    logger = logging.getLogger("validator")
    status = "PASSED" if passed else "FAILED"
    issue_count = len(issues)
    logger.info(f"Validation #{validation_id} | Status: {status} | Issues: {issue_count}")

def log_sentiment_analysis(text_length: int, sentiment: str, score: float):
    """Log sentiment analysis results"""
    logger = logging.getLogger("sentiment_analyzer")
    logger.info(f"Text Length: {text_length} | Sentiment: {sentiment} | Score: {score:.3f}")

def log_system_event(event_type: str, description: str, level: str = "INFO"):
    """Log system-wide events"""
    logger = logging.getLogger("system")
    log_level = getattr(logging, level.upper(), logging.INFO)
    logger.log(log_level, f"{event_type} | {description}")

def log_performance_metric(metric_name: str, value: float, unit: str = ""):
    """Log performance metrics"""
    logger = logging.getLogger("performance")
    logger.info(f"Metric: {metric_name} | Value: {value} {unit}")

def log_error_with_context(error: Exception, context: dict, logger_name: str = "error"):
    """Log error with contextual information"""
    logger = logging.getLogger(logger_name)
    
    error_details = [
        f"Error: {type(error).__name__}: {str(error)}",
        f"Context: {context}"
    ]
    
    logger.error(" | ".join(error_details))

class AgentLogger:
    """Specialized logger for agents"""
    
    def __init__(self, agent_id: str):
        self.agent_id = agent_id
        self.logger = setup_logger(f"agent.{agent_id}")
        self.start_time = datetime.utcnow()
    
    def info(self, message: str, **kwargs):
        """Log info message with agent context"""
        self._log_with_context(logging.INFO, message, kwargs)
    
    def warning(self, message: str, **kwargs):
        """Log warning message with agent context"""
        self._log_with_context(logging.WARNING, message, kwargs)
    
    def error(self, message: str, **kwargs):
        """Log error message with agent context"""
        self._log_with_context(logging.ERROR, message, kwargs)
    
    def debug(self, message: str, **kwargs):
        """Log debug message with agent context"""
        self._log_with_context(logging.DEBUG, message, kwargs)
    
    def _log_with_context(self, level: int, message: str, context: dict):
        """Log message with agent context"""
        uptime = (datetime.utcnow() - self.start_time).total_seconds()
        context_str = " | ".join([f"{k}: {v}" for k, v in context.items()]) if context else ""
        
        full_message = f"Agent: {self.agent_id} | Uptime: {uptime:.1f}s | {message}"
        if context_str:
            full_message += f" | {context_str}"
        
        self.logger.log(level, full_message)
    
    def log_command_execution(self, command: dict, execution_time: float, success: bool):
        """Log command execution"""
        status = "SUCCESS" if success else "FAILED"
        self.info(
            f"Command executed: {command.get('action', 'unknown')}",
            execution_time=f"{execution_time:.3f}s",
            status=status,
            command_type=command.get('type', 'unknown')
        )
    
    def log_message_processing(self, message_type: str, processing_time: float):
        """Log message processing"""
        self.info(
            f"Message processed: {message_type}",
            processing_time=f"{processing_time:.3f}s"
        )

class SwarmLogger:
    """Specialized logger for swarm operations"""
    
    def __init__(self):
        self.logger = setup_logger("swarm")
        self.start_time = datetime.utcnow()
    
    def log_swarm_start(self, agent_count: int):
        """Log swarm startup"""
        self.logger.info(f"Swarm started with {agent_count} agents")
    
    def log_swarm_stop(self, agent_count: int):
        """Log swarm shutdown"""
        uptime = (datetime.utcnow() - self.start_time).total_seconds()
        self.logger.info(f"Swarm stopped. Uptime: {uptime:.1f}s | Agents: {agent_count}")
    
    def log_agent_status_change(self, agent_id: str, old_status: str, new_status: str):
        """Log agent status changes"""
        self.logger.info(f"Agent {agent_id} status: {old_status} -> {new_status}")
    
    def log_command_routing(self, command_type: str, target_agent: str, routing_time: float):
        """Log command routing"""
        self.logger.debug(f"Command routed: {command_type} -> {target_agent} ({routing_time:.3f}s)")
    
    def log_system_health(self, health_data: dict):
        """Log system health metrics"""
        health_str = " | ".join([f"{k}: {v}" for k, v in health_data.items()])
        self.logger.info(f"System Health: {health_str}")

# Create default loggers
default_logger = setup_logger('moirai_swarm')

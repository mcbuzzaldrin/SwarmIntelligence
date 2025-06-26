"""
Configuration Settings
Application-wide configuration and settings management
"""

import os
from typing import Dict, Any

class Config:
    """Main configuration class"""
    
    # Flask settings
    SECRET_KEY = os.getenv('SECRET_KEY', 'moirai-swarm-secret-key-2025')
    DEBUG = os.getenv('DEBUG', 'False').lower() == 'true'
    
    # Application settings
    APP_NAME = 'Moirai AI Agent Swarm'
    APP_VERSION = '1.0.0'
    
    # Agent settings
    AGENT_SETTINGS = {
        'default_timeout': 30.0,
        'max_queue_size': 1000,
        'heartbeat_interval': 10.0,
        'max_retries': 3
    }
    
    # Parser settings
    PARSER_SETTINGS = {
        'max_command_length': 5000,
        'default_agent': 'echo',
        'enable_syntax_validation': True,
        'command_timeout': 10.0
    }
    
    # Validation settings
    VALIDATION_SETTINGS = {
        'enable_ra_gates': True,
        'max_response_length': 5000,
        'forbidden_patterns_enabled': True,
        'warning_patterns_enabled': True,
        'agent_specific_validation': True
    }
    
    # Sentiment analysis settings
    SENTIMENT_SETTINGS = {
        'enable_sentiment_analysis': True,
        'detailed_analysis': False,
        'confidence_threshold': 0.5,
        'cache_results': True
    }
    
    # Logging settings
    LOGGING_SETTINGS = {
        'log_level': os.getenv('LOG_LEVEL', 'INFO'),
        'log_to_file': os.getenv('LOG_TO_FILE', 'False').lower() == 'true',
        'log_file_path': os.getenv('LOG_FILE_PATH', 'moirai_swarm.log'),
        'max_log_size': int(os.getenv('MAX_LOG_SIZE', '10485760')),  # 10MB
        'backup_count': int(os.getenv('LOG_BACKUP_COUNT', '5'))
    }
    
    # Performance settings
    PERFORMANCE_SETTINGS = {
        'enable_monitoring': True,
        'max_concurrent_commands': 10,
        'command_queue_size': 100,
        'response_cache_size': 1000,
        'cleanup_interval': 300  # 5 minutes
    }
    
    # Security settings
    SECURITY_SETTINGS = {
        'enable_input_sanitization': True,
        'max_input_length': 5000,
        'rate_limiting': False,
        'require_agent_authentication': False
    }

class DevelopmentConfig(Config):
    """Development configuration"""
    DEBUG = True
    LOGGING_SETTINGS = {
        **Config.LOGGING_SETTINGS,
        'log_level': 'DEBUG'
    }

class ProductionConfig(Config):
    """Production configuration"""
    DEBUG = False
    LOGGING_SETTINGS = {
        **Config.LOGGING_SETTINGS,
        'log_level': 'WARNING',
        'log_to_file': True
    }
    
    SECURITY_SETTINGS = {
        **Config.SECURITY_SETTINGS,
        'rate_limiting': True,
        'require_agent_authentication': True
    }

class TestConfig(Config):
    """Testing configuration"""
    TESTING = True
    DEBUG = True
    AGENT_SETTINGS = {
        **Config.AGENT_SETTINGS,
        'default_timeout': 5.0,
        'max_queue_size': 10
    }

def get_config() -> Config:
    """Get configuration based on environment"""
    env = os.getenv('FLASK_ENV', 'development').lower()
    
    if env == 'production':
        return ProductionConfig()
    elif env == 'testing':
        return TestConfig()
    else:
        return DevelopmentConfig()

def get_setting(category: str, key: str, default: Any = None) -> Any:
    """Get specific setting value"""
    config = get_config()
    
    category_settings = getattr(config, category.upper() + '_SETTINGS', {})
    return category_settings.get(key, default)

def update_setting(category: str, key: str, value: Any):
    """Update setting value (runtime only)"""
    config = get_config()
    category_attr = category.upper() + '_SETTINGS'
    
    if hasattr(config, category_attr):
        category_settings = getattr(config, category_attr)
        category_settings[key] = value

# Configuration validation
def validate_config(config: Config) -> Dict[str, Any]:
    """Validate configuration settings"""
    validation_results = {
        'valid': True,
        'errors': [],
        'warnings': []
    }
    
    # Validate agent settings
    agent_settings = config.AGENT_SETTINGS
    if agent_settings['default_timeout'] <= 0:
        validation_results['errors'].append("default_timeout must be positive")
        validation_results['valid'] = False
    
    if agent_settings['max_queue_size'] <= 0:
        validation_results['errors'].append("max_queue_size must be positive")
        validation_results['valid'] = False
    
    # Validate parser settings
    parser_settings = config.PARSER_SETTINGS
    if parser_settings['max_command_length'] <= 0:
        validation_results['errors'].append("max_command_length must be positive")
        validation_results['valid'] = False
    
    # Validate logging settings
    logging_settings = config.LOGGING_SETTINGS
    valid_log_levels = ['DEBUG', 'INFO', 'WARNING', 'ERROR', 'CRITICAL']
    if logging_settings['log_level'] not in valid_log_levels:
        validation_results['warnings'].append(f"Invalid log level: {logging_settings['log_level']}")
    
    # Check file permissions if logging to file
    if logging_settings['log_to_file']:
        log_file = logging_settings['log_file_path']
        try:
            # Try to create/write to log file
            with open(log_file, 'a') as f:
                pass
        except PermissionError:
            validation_results['errors'].append(f"Cannot write to log file: {log_file}")
            validation_results['valid'] = False
        except Exception as e:
            validation_results['warnings'].append(f"Log file issue: {e}")
    
    return validation_results

# Environment-specific configurations
ENVIRONMENT_CONFIGS = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'testing': TestConfig
}

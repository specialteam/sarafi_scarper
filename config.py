"""
Configuration file for the Exchange Scraper project
Loads configuration from environment variables with .env file support
"""
import os
from typing import Dict, Any
from pathlib import Path

# Load environment variables from .env file
try:
    from dotenv import load_dotenv
    # Load .env file from project root
    env_path = Path(__file__).parent / '.env'
    load_dotenv(dotenv_path=env_path)
except ImportError:
    # python-dotenv not installed, use environment variables only
    pass


def get_bool_env(key: str, default: bool = False) -> bool:
    """Get boolean value from environment variable"""
    value = os.getenv(key, str(default)).lower()
    return value in ('true', '1', 'yes', 'on')


def get_int_env(key: str, default: int) -> int:
    """Get integer value from environment variable"""
    try:
        return int(os.getenv(key, str(default)))
    except ValueError:
        return default


# API Configuration
API_HOST = os.getenv('API_HOST', '0.0.0.0')
API_PORT = get_int_env('API_PORT', 5000)
API_DEBUG = get_bool_env('API_DEBUG', True)

# Scraper Configuration
SCRAPER_BASE_URL = os.getenv('SCRAPER_BASE_URL', 'https://arzdigital.com')
SCRAPER_EXCHANGES_URL = os.getenv('SCRAPER_EXCHANGES_URL', f'{SCRAPER_BASE_URL}/exchanges/')
SCRAPER_TIMEOUT = get_int_env('SCRAPER_TIMEOUT', 30)
SCRAPER_USER_AGENT = os.getenv(
    'SCRAPER_USER_AGENT',
    'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
)

# File Configuration
JSON_FILE = os.getenv('JSON_FILE', 'exchanges.json')

# Cache Configuration
CACHE_TTL = get_int_env('CACHE_TTL', 300)  # 5 minutes

# Logging Configuration
LOG_LEVEL = os.getenv('LOG_LEVEL', 'INFO')
LOG_FORMAT = os.getenv('LOG_FORMAT', '%(asctime)s - %(name)s - %(levelname)s - %(message)s')

# Frontend Configuration
FRONTEND_API_URL = os.getenv('FRONTEND_API_URL', 'http://localhost:5000/api/exchanges')
FRONTEND_MAX_RETRIES = get_int_env('FRONTEND_MAX_RETRIES', 3)
FRONTEND_RETRY_DELAY = get_int_env('FRONTEND_RETRY_DELAY', 1000)

# CORS Configuration
CORS_ORIGINS = os.getenv('CORS_ORIGINS', '*').split(',')

# Validation
def validate_config():
    """Validate configuration values"""
    errors = []
    
    if API_PORT < 1 or API_PORT > 65535:
        errors.append(f"Invalid API_PORT: {API_PORT}. Must be between 1 and 65535")
    
    if SCRAPER_TIMEOUT < 1:
        errors.append(f"Invalid SCRAPER_TIMEOUT: {SCRAPER_TIMEOUT}. Must be positive")
    
    if CACHE_TTL < 0:
        errors.append(f"Invalid CACHE_TTL: {CACHE_TTL}. Must be non-negative")
    
    if LOG_LEVEL not in ['DEBUG', 'INFO', 'WARNING', 'ERROR', 'CRITICAL']:
        errors.append(f"Invalid LOG_LEVEL: {LOG_LEVEL}")
    
    if errors:
        raise ValueError("Configuration errors:\n" + "\n".join(f"  - {e}" for e in errors))
    
    return True


def get_config() -> Dict[str, Any]:
    """Get all configuration as a dictionary"""
    return {
        'api': {
            'host': API_HOST,
            'port': API_PORT,
            'debug': API_DEBUG,
        },
        'scraper': {
            'base_url': SCRAPER_BASE_URL,
            'exchanges_url': SCRAPER_EXCHANGES_URL,
            'timeout': SCRAPER_TIMEOUT,
            'user_agent': SCRAPER_USER_AGENT,
        },
        'file': {
            'json_file': JSON_FILE,
        },
        'cache': {
            'ttl': CACHE_TTL,
        },
        'logging': {
            'level': LOG_LEVEL,
            'format': LOG_FORMAT,
        },
        'frontend': {
            'api_url': FRONTEND_API_URL,
            'max_retries': FRONTEND_MAX_RETRIES,
            'retry_delay': FRONTEND_RETRY_DELAY,
        },
        'cors': {
            'origins': CORS_ORIGINS,
        }
    }


# Validate configuration on import
try:
    validate_config()
except ValueError as e:
    import warnings
    warnings.warn(str(e))

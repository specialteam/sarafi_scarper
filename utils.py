"""
Utility functions for the Exchange Scraper project
"""
import re
import logging
from typing import Optional, Dict, Any, List
from urllib.parse import urlparse, urljoin

logger = logging.getLogger(__name__)

# Persian character range
PERSIAN_CHAR_RANGE = '\u0600-\u06FF'


def is_persian_text(text: str) -> bool:
    """Check if text contains Persian characters"""
    if not text:
        return False
    return bool(re.search(f'[{PERSIAN_CHAR_RANGE}]', text))


def is_english_text(text: str) -> bool:
    """Check if text is likely English (contains Latin letters, no Persian)"""
    if not text:
        return False
    has_latin = any(char.isalpha() and ord(char) < 128 for char in text)
    has_persian = is_persian_text(text)
    return has_latin and not has_persian


def escape_html(text: Any) -> str:
    """Escape HTML special characters to prevent XSS"""
    if text is None:
        return ''
    
    text = str(text)
    escape_map = {
        '&': '&amp;',
        '<': '&lt;',
        '>': '&gt;',
        '"': '&quot;',
        "'": '&#039;'
    }
    return ''.join(escape_map.get(c, c) for c in text)


def validate_url(url: str) -> bool:
    """Validate URL format and protocol"""
    if not url:
        return False
    
    try:
        parsed = urlparse(url)
        return bool(parsed.scheme in ['http', 'https'] and parsed.netloc)
    except Exception:
        return False


def normalize_url(url: str, base_url: str = '') -> str:
    """Normalize URL - convert relative to absolute"""
    if not url:
        return ''
    
    if url.startswith('http://') or url.startswith('https://'):
        return url
    
    if base_url:
        return urljoin(base_url, url)
    
    return url


def clean_text(text: str) -> str:
    """Clean and normalize text"""
    if not text:
        return ''
    
    # Remove extra whitespace
    text = ' '.join(text.split())
    return text.strip()


def parse_number(text: str) -> Optional[float]:
    """Extract number from text (handles Persian/English digits)"""
    if not text:
        return None
    
    # Replace Persian digits with English
    persian_digits = '۰۱۲۳۴۵۶۷۸۹'
    english_digits = '0123456789'
    text = text.translate(str.maketrans(persian_digits, english_digits))
    
    # Extract number (handles decimals, commas, etc.)
    match = re.search(r'[\d,]+\.?\d*', text.replace(',', ''))
    if match:
        try:
            return float(match.group().replace(',', ''))
        except ValueError:
            return None
    
    return None


def format_currency(value: Optional[float], currency: str = '$') -> str:
    """Format currency value"""
    if value is None:
        return 'نامشخص'
    
    if value >= 1_000_000_000:
        return f"{currency}{value / 1_000_000_000:.2f}B"
    elif value >= 1_000_000:
        return f"{currency}{value / 1_000_000:.2f}M"
    elif value >= 1_000:
        return f"{currency}{value / 1_000:.2f}K"
    else:
        return f"{currency}{value:.2f}"


def validate_exchange_data(data: Dict[str, Any]) -> tuple[bool, List[str]]:
    """Validate exchange data structure"""
    errors = []
    required_fields = ['rank', 'persian_name']
    
    for field in required_fields:
        if field not in data:
            errors.append(f"Missing required field: {field}")
    
    if 'rank' in data:
        if not isinstance(data['rank'], int) or data['rank'] < 1:
            errors.append("Invalid rank: must be a positive integer")
    
    if 'url' in data and data['url']:
        if not validate_url(data['url']):
            errors.append(f"Invalid URL: {data['url']}")
    
    return len(errors) == 0, errors


def sanitize_filename(filename: str) -> str:
    """Sanitize filename to remove invalid characters"""
    # Remove invalid characters for filenames
    invalid_chars = r'[<>:"/\\|?*]'
    filename = re.sub(invalid_chars, '_', filename)
    # Remove leading/trailing dots and spaces
    filename = filename.strip('. ')
    return filename


def retry_on_exception(max_retries: int = 3, delay: float = 1.0, backoff: float = 2.0):
    """Decorator for retrying functions on exception"""
    def decorator(func):
        def wrapper(*args, **kwargs):
            last_exception = None
            current_delay = delay
            
            for attempt in range(max_retries):
                try:
                    return func(*args, **kwargs)
                except Exception as e:
                    last_exception = e
                    if attempt < max_retries - 1:
                        logger.warning(
                            f"Attempt {attempt + 1} failed for {func.__name__}: {e}. "
                            f"Retrying in {current_delay}s..."
                        )
                        import time
                        time.sleep(current_delay)
                        current_delay *= backoff
                    else:
                        logger.error(f"All {max_retries} attempts failed for {func.__name__}")
            
            raise last_exception
        return wrapper
    return decorator


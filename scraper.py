"""
Exchange Scraper for arzdigital.com
Extracts cryptocurrency exchange data from the exchanges page.
"""
import requests
from bs4 import BeautifulSoup
import json
import logging
from typing import List, Dict, Optional
from urllib.parse import urljoin

# Import configuration
try:
    from config import (
        SCRAPER_BASE_URL as BASE_URL,
        SCRAPER_EXCHANGES_URL as EXCHANGES_URL,
        SCRAPER_TIMEOUT as REQUEST_TIMEOUT,
        SCRAPER_USER_AGENT as USER_AGENT,
        LOG_LEVEL,
        LOG_FORMAT
    )
except ImportError:
    BASE_URL = "https://arzdigital.com"
    EXCHANGES_URL = f"{BASE_URL}/exchanges/"
    REQUEST_TIMEOUT = 30
    USER_AGENT = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
    LOG_LEVEL = 'INFO'
    LOG_FORMAT = '%(asctime)s - %(levelname)s - %(message)s'

# Import utilities
try:
    from utils import (
        is_persian_text,
        is_english_text,
        clean_text,
        validate_url,
        normalize_url,
        validate_exchange_data
    )
except ImportError:
    # Fallback if utils not available
    def is_persian_text(text: str) -> bool:
        import re
        return bool(re.search(r'[\u0600-\u06FF]', text or ''))
    
    def is_english_text(text: str) -> bool:
        if not text:
            return False
        has_latin = any(char.isalpha() and ord(char) < 128 for char in text)
        has_persian = is_persian_text(text)
        return has_latin and not has_persian
    
    def clean_text(text: str) -> str:
        return ' '.join((text or '').split()).strip()
    
    def validate_url(url: str) -> bool:
        return bool(url and (url.startswith('http://') or url.startswith('https://')))
    
    def normalize_url(url: str, base_url: str = '') -> str:
        if url.startswith('http'):
            return url
        return urljoin(base_url, url) if base_url else url
    
    def validate_exchange_data(data: Dict) -> tuple:
        return True, []

# Configure logging
logging.basicConfig(
    level=getattr(logging, LOG_LEVEL, logging.INFO),
    format=LOG_FORMAT
)
logger = logging.getLogger(__name__)


def extract_english_name(name_cell) -> Optional[str]:
    """Extract English name from exchange name cell"""
    # First, try to find in div/span elements
    for elem in name_cell.find_all(['div', 'span']):
        text = elem.get_text(strip=True)
        if text and is_english_text(text) and not text.startswith('صرافی'):
            return text
    
    # If not found, try splitting by newlines
    all_text = name_cell.get_text('\n', strip=True)
    lines = [line.strip() for line in all_text.split('\n') if line.strip()]
    
    for line in lines:
        if is_english_text(line) and not line.startswith('صرافی'):
            return line
    
    return None


def parse_volume_and_growth(volume_cell) -> tuple[str, str]:
    """Parse daily volume and growth percentage from volume cell"""
    volume_text = volume_cell.get_text('\n', strip=True)
    volume_lines = [line.strip() for line in volume_text.split('\n') if line.strip()]
    
    daily_volume = "نامشخص"
    growth = ""
    
    if not volume_lines:
        return daily_volume, growth
    
    # First line is usually the volume
    daily_volume = volume_lines[0]
    
    # Look for percentage in any line
    for line in volume_lines:
        if '%' in line:
            growth = line
            # Remove growth from daily_volume if it's concatenated
            daily_volume = daily_volume.replace(growth, '').strip()
            break
    
    # Clean up daily_volume - remove any percentage that might be stuck
    if '%' in daily_volume:
        parts = re.split(r'([\d.]+%)', daily_volume)
        daily_volume = parts[0].strip() if parts else daily_volume
        if len(parts) > 1 and not growth:
            growth = parts[1]
    
    return daily_volume, growth


def parse_currencies_and_pairs(currencies_cell) -> tuple[str, str]:
    """Parse number of currencies and pairs from currencies cell"""
    currencies_text = currencies_cell.get_text('\n', strip=True)
    currencies_lines = [line.strip() for line in currencies_text.split('\n') if line.strip()]
    
    num_currencies = ""
    num_pairs = ""
    
    for line in currencies_lines:
        if 'ارز' in line and 'جفت' not in line:
            num_currencies = line.strip()
        elif 'جفت ارز' in line:
            num_pairs = line.strip()
    
    return num_currencies, num_pairs


def parse_exchange_row(row) -> Optional[Dict]:
    """Parse a single exchange row from the table"""
    cells = row.find_all('td')
    if len(cells) < 6:
        return None
    
    # Skip ad rows
    row_text = row.get_text()
    if 'Ad' in row_text or 'کیف پول من' in row_text:
        return None
    
    try:
        # Rank
        rank_cell = cells[0]
        rank = rank_cell.get_text(strip=True)
        if not rank.isdigit():
            return None
        
        rank = int(rank)
        
        # Exchange name (Persian and English)
        name_cell = cells[1]
        name_link = name_cell.find('a')
        if not name_link:
            return None
        
        persian_name = clean_text(name_link.get_text(strip=True))
        if not persian_name:
            return None
        
        english_name = extract_english_name(name_cell) or ""
        english_name = clean_text(english_name)
        
        # Exchange URL
        exchange_url = name_link.get('href', '')
        if exchange_url:
            exchange_url = normalize_url(exchange_url, BASE_URL)
            if not validate_url(exchange_url):
                logger.warning(f"Invalid URL for exchange {persian_name}: {exchange_url}")
                exchange_url = ""
        
        # Daily trading volume and growth
        volume_cell = cells[2]
        daily_volume, growth = parse_volume_and_growth(volume_cell)
        
        # Number of currencies and pairs
        currencies_cell = cells[3]
        num_currencies, num_pairs = parse_currencies_and_pairs(currencies_cell)
        
        # Market depth
        depth_cell = cells[4]
        market_depth = clean_text(depth_cell.get_text(strip=True)) or "نامشخص"
        
        # Fees
        fees_cell = cells[5]
        fees = clean_text(fees_cell.get_text(strip=True)) or "نامشخص"
        
        exchange_data = {
            "rank": rank,
            "persian_name": persian_name,
            "english_name": english_name,
            "daily_volume": daily_volume,
            "growth_percentage": growth,
            "num_currencies": num_currencies,
            "num_pairs": num_pairs,
            "market_depth": market_depth,
            "fees": fees,
            "url": exchange_url
        }
        
        # Validate data
        is_valid, errors = validate_exchange_data(exchange_data)
        if not is_valid:
            logger.warning(f"Validation errors for exchange {persian_name}: {', '.join(errors)}")
        
        return exchange_data
        
    except Exception as e:
        logger.warning(f"Error processing row with rank {rank if 'rank' in locals() else 'unknown'}: {e}")
        return None


def scrape_exchanges() -> List[Dict]:
    """
    Scrape exchange data from arzdigital.com/exchanges/
    
    Returns:
        List of dictionaries containing exchange information
    """
    headers = {
        'User-Agent': USER_AGENT,
        'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
        'Accept-Language': 'fa-IR,fa;q=0.9,en-US;q=0.8,en;q=0.7',
    }
    
    try:
        logger.info(f"Fetching data from {EXCHANGES_URL}")
        response = requests.get(EXCHANGES_URL, headers=headers, timeout=REQUEST_TIMEOUT)
        response.raise_for_status()
        response.encoding = 'utf-8'
        
        soup = BeautifulSoup(response.text, 'html.parser')
        table = soup.find('table')
        
        if not table:
            logger.error("Table not found in the page")
            return []
        
        tbody = table.find('tbody')
        if not tbody:
            logger.warning("Table body not found")
            return []
        
        rows = tbody.find_all('tr')
        logger.info(f"Found {len(rows)} rows in table")
        
        exchanges = []
        for row in rows:
            exchange_data = parse_exchange_row(row)
            if exchange_data:
                exchanges.append(exchange_data)
        
        # Sort by rank to ensure correct order
        exchanges.sort(key=lambda x: x['rank'])
        
        logger.info(f"Successfully extracted {len(exchanges)} exchanges")
        return exchanges
        
    except requests.RequestException as e:
        logger.error(f"Error fetching data: {e}")
        return []
    except Exception as e:
        logger.error(f"Unexpected error: {e}")
        return []


def save_to_json(exchanges: List[Dict], filename: str = "exchanges.json") -> bool:
    """
    Save exchanges data to JSON file
    
    Args:
        exchanges: List of exchange dictionaries
        filename: Output filename
        
    Returns:
        True if successful, False otherwise
    """
    try:
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(exchanges, f, ensure_ascii=False, indent=2)
        logger.info(f"Saved {len(exchanges)} exchanges to {filename}")
        return True
    except IOError as e:
        logger.error(f"Error saving to {filename}: {e}")
        return False


def main():
    """Main function"""
    logger.info("Starting exchange scraper...")
    exchanges = scrape_exchanges()
    
    if exchanges:
        if save_to_json(exchanges):
            logger.info("Scraping completed successfully!")
        else:
            logger.error("Failed to save data")
    else:
        logger.warning("No exchanges found")


if __name__ == "__main__":
    main()

"""
Flask Backend API for Exchange Data
Provides REST API endpoints for accessing exchange information.
"""
from flask import Flask, jsonify, send_from_directory, request
from flask_cors import CORS
import json
import os
import logging
from typing import List, Dict, Optional
from datetime import datetime, timedelta

# Import configuration
try:
    from config import (
        JSON_FILE,
        CACHE_TTL,
        API_HOST,
        API_PORT,
        API_DEBUG,
        LOG_LEVEL,
        LOG_FORMAT
    )
except ImportError:
    JSON_FILE = 'exchanges.json'
    CACHE_TTL = 300
    API_HOST = '0.0.0.0'
    API_PORT = 5000
    API_DEBUG = True
    LOG_LEVEL = 'INFO'
    LOG_FORMAT = '%(asctime)s - %(name)s - %(levelname)s - %(message)s'

# Configure logging
logging.basicConfig(
    level=getattr(logging, LOG_LEVEL, logging.INFO),
    format=LOG_FORMAT
)
logger = logging.getLogger(__name__)

app = Flask(__name__)
CORS(app)  # Enable CORS for frontend

# Try to import config, fallback to defaults
try:
    from config import JSON_FILE, CACHE_TTL, API_HOST, API_PORT, API_DEBUG
except ImportError:
    JSON_FILE = 'exchanges.json'
    CACHE_TTL = 300  # Cache for 5 minutes
    API_HOST = '0.0.0.0'
    API_PORT = 5000
    API_DEBUG = True
_cache_time = None
_cached_data = None


def load_exchanges() -> List[Dict]:
    """
    Load exchanges data from JSON file with caching
    
    Returns:
        List of exchange dictionaries
    """
    global _cache_time, _cached_data
    
    # Check if cache is still valid
    if _cached_data and _cache_time:
        if datetime.now() - _cache_time < timedelta(seconds=CACHE_TTL):
            logger.debug("Returning cached data")
            return _cached_data
    
    # Load from file
    try:
        if not os.path.exists(JSON_FILE):
            logger.warning(f"{JSON_FILE} not found")
            return []
        
        with open(JSON_FILE, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        # Validate data structure
        if not isinstance(data, list):
            logger.error(f"Invalid data format in {JSON_FILE}")
            return []
        
        # Update cache
        _cached_data = data
        _cache_time = datetime.now()
        
        logger.info(f"Loaded {len(data)} exchanges from {JSON_FILE}")
        return data
        
    except json.JSONDecodeError as e:
        logger.error(f"Error parsing JSON file: {e}")
        return []
    except IOError as e:
        logger.error(f"Error reading file: {e}")
        return []


def clear_cache():
    """Clear the cache"""
    global _cache_time, _cached_data
    _cache_time = None
    _cached_data = None
    logger.info("Cache cleared")


@app.route('/api/exchanges', methods=['GET'])
def get_exchanges():
    """
    Get all exchanges
    
    Query parameters:
        sort: Sort by field (rank, volume, etc.)
        limit: Limit number of results
        
    Returns:
        JSON response with exchanges data
    """
    try:
        exchanges = load_exchanges()
        
        # Sorting
        sort_by = request.args.get('sort', 'rank')
        if sort_by in ['rank', 'persian_name', 'english_name']:
            reverse = request.args.get('order', 'asc') == 'desc'
            exchanges.sort(key=lambda x: x.get(sort_by, ''), reverse=reverse)
        
        # Limiting
        limit = request.args.get('limit', type=int)
        if limit and limit > 0:
            exchanges = exchanges[:limit]
        
        return jsonify({
            'success': True,
            'count': len(exchanges),
            'data': exchanges,
            'timestamp': datetime.now().isoformat()
        })
        
    except Exception as e:
        logger.error(f"Error in get_exchanges: {e}")
        return jsonify({
            'success': False,
            'message': 'Internal server error',
            'error': str(e)
        }), 500


@app.route('/api/exchanges/<int:rank>', methods=['GET'])
def get_exchange_by_rank(rank: int):
    """
    Get exchange by rank
    
    Args:
        rank: Exchange rank number
        
    Returns:
        JSON response with exchange data
    """
    try:
        exchanges = load_exchanges()
        exchange = next((e for e in exchanges if e.get('rank') == rank), None)
        
        if exchange:
            return jsonify({
                'success': True,
                'data': exchange,
                'timestamp': datetime.now().isoformat()
            })
        
        return jsonify({
            'success': False,
            'message': f'Exchange with rank {rank} not found'
        }), 404
        
    except Exception as e:
        logger.error(f"Error in get_exchange_by_rank: {e}")
        return jsonify({
            'success': False,
            'message': 'Internal server error',
            'error': str(e)
        }), 500


@app.route('/api/stats', methods=['GET'])
def get_stats():
    """
    Get statistics about exchanges
    
    Returns:
        JSON response with statistics
    """
    try:
        exchanges = load_exchanges()
        
        if not exchanges:
            return jsonify({
                'success': False,
                'message': 'No data available'
            }), 404
        
        # Calculate statistics
        total_exchanges = len(exchanges)
        exchanges_with_volume = sum(1 for e in exchanges if e.get('daily_volume') and e.get('daily_volume') != 'نامشخص')
        exchanges_with_growth = sum(1 for e in exchanges if e.get('growth_percentage'))
        
        return jsonify({
            'success': True,
            'data': {
                'total_exchanges': total_exchanges,
                'exchanges_with_volume': exchanges_with_volume,
                'exchanges_with_growth': exchanges_with_growth,
                'last_updated': datetime.now().isoformat()
            }
        })
        
    except Exception as e:
        logger.error(f"Error in get_stats: {e}")
        return jsonify({
            'success': False,
            'message': 'Internal server error',
            'error': str(e)
        }), 500


@app.route('/api/cache/clear', methods=['POST'])
def clear_cache_endpoint():
    """Clear the cache (admin endpoint)"""
    clear_cache()
    return jsonify({
        'success': True,
        'message': 'Cache cleared'
    })


@app.route('/')
def index():
    """Serve the frontend"""
    try:
        return send_from_directory('.', 'index.html')
    except Exception as e:
        logger.error(f"Error serving index: {e}")
        return jsonify({
            'success': False,
            'message': 'Frontend not found'
        }), 404


@app.errorhandler(404)
def not_found(error):
    """Handle 404 errors"""
    return jsonify({
        'success': False,
        'message': 'Endpoint not found'
    }), 404


@app.errorhandler(500)
def internal_error(error):
    """Handle 500 errors"""
    logger.error(f"Internal server error: {error}")
    return jsonify({
        'success': False,
        'message': 'Internal server error'
    }), 500


if __name__ == '__main__':
    logger.info(f"Starting Flask server on {API_HOST}:{API_PORT}...")
    app.run(debug=API_DEBUG, port=API_PORT, host=API_HOST)

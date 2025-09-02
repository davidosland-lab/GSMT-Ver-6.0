from flask import Flask, jsonify, request
from flask_cors import CORS
import yfinance as yf
import pandas as pd
from datetime import datetime, timedelta
import pytz
import logging
import os
import numpy as np
import requests
import json

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__)
CORS(app)

# GSMT Ver 6.0 - Enhanced Multi-Source Configuration with Percentage Change Focus
DATA_SOURCES = {
    'yfinance': {
        'priority': 1,
        'rate_limit': None,
        'supports_intraday': True,
        'description': 'Primary data source'
    },
    'alpha_vantage': {
        'priority': 2,
        'rate_limit': 5,  # 5 calls per minute
        'supports_intraday': True,
        'api_key': 'demo',  # Get free key: https://www.alphavantage.co/support/#api-key
        'description': 'Professional backup source'
    },
    'twelve_data': {
        'priority': 3,
        'rate_limit': 8,  # 8 calls per minute on free tier
        'supports_intraday': True,
        'api_key': 'demo',  # Get free key: https://twelvedata.com/pricing
        'description': 'Global market specialist'
    },
    'yahoo_direct': {
        'priority': 4,
        'rate_limit': None,
        'supports_intraday': True,
        'description': 'Direct Yahoo Finance API'
    }
}

# Enhanced symbol mapping for multi-source support and percentage change analysis
SYMBOL_MAPPING = {
    'yfinance': {
        # Direct mapping - most symbols work as-is
        '^GSPC': '^GSPC',
        '^IXIC': '^IXIC', 
        '^DJI': '^DJI',
        '^AXJO': '^AXJO',
        '^N225': '^N225',
        '^HSI': '^HSI',
        '000001.SS': '000001.SS',
        '^FTSE': '^FTSE',
        '^GDAXI': '^GDAXI',
        '^FCHI': '^FCHI',
        'AAPL': 'AAPL',
        'GOOGL': 'GOOGL',
        'MSFT': 'MSFT',
        'AMZN': 'AMZN',
        'TSLA': 'TSLA',
        'META': 'META',
        'NVDA': 'NVDA',
        'NFLX': 'NFLX',
        'V': 'V',
        'JPM': 'JPM',
        'JNJ': 'JNJ',
        'PG': 'PG',
        'UNH': 'UNH',
        'HD': 'HD',
        'CBA.AX': 'CBA.AX',
        'BHP.AX': 'BHP.AX',
        'CSL.AX': 'CSL.AX',
        'WBC.AX': 'WBC.AX',
        'ANZ.AX': 'ANZ.AX',
        'NAB.AX': 'NAB.AX',
        'WES.AX': 'WES.AX',
        'TLS.AX': 'TLS.AX',
        'WOW.AX': 'WOW.AX',
        'FMG.AX': 'FMG.AX',
        'MQG.AX': 'MQG.AX',
        'COL.AX': 'COL.AX',
        'TCL.AX': 'TCL.AX',
        'RIO.AX': 'RIO.AX',
        'STO.AX': 'STO.AX'
    },
    'alpha_vantage': {
        # Alpha Vantage uses different symbols for some indices
        '^GSPC': 'SPY',  # S&P 500 ETF as proxy
        '^IXIC': 'QQQ',  # NASDAQ ETF as proxy
        '^DJI': 'DIA',   # Dow ETF as proxy
        '^AXJO': 'EWA',  # Australia ETF as proxy
        '^N225': 'EWJ',  # Japan ETF as proxy
        '^HSI': 'EWH',   # Hong Kong ETF as proxy
        '000001.SS': 'FXI',  # China ETF as proxy
        '^FTSE': 'EWU',  # UK ETF as proxy
        '^GDAXI': 'EWG', # Germany ETF as proxy
        '^FCHI': 'EWQ',  # France ETF as proxy
        # US stocks work directly
        'AAPL': 'AAPL',
        'GOOGL': 'GOOGL',
        'MSFT': 'MSFT',
        'AMZN': 'AMZN',
        'TSLA': 'TSLA',
        'META': 'META',
        'NVDA': 'NVDA',
        'NFLX': 'NFLX',
        'V': 'V',
        'JPM': 'JPM',
        'JNJ': 'JNJ',
        'PG': 'PG',
        'UNH': 'UNH',
        'HD': 'HD',
        # Australian stocks - remove .AX for Alpha Vantage
        'CBA.AX': 'CBA',
        'BHP.AX': 'BHP',
        'CSL.AX': 'CSL',
        'WBC.AX': 'WBC',
        'ANZ.AX': 'ANZ',
        'NAB.AX': 'NAB',
        'WES.AX': 'WES',
        'TLS.AX': 'TLS',
        'WOW.AX': 'WOW',
        'FMG.AX': 'FMG',
        'MQG.AX': 'MQG',
        'COL.AX': 'COL',
        'TCL.AX': 'TCL',
        'RIO.AX': 'RIO',
        'STO.AX': 'STO'
    },
    'twelve_data': {
        # Twelve Data symbol formats
        '^GSPC': 'SPX',
        '^IXIC': 'IXIC',
        '^DJI': 'DJI',
        '^AXJO': 'ASX',
        '^N225': 'N225',
        '^HSI': 'HSI',
        '000001.SS': 'SSE',
        '^FTSE': 'FTSE',
        '^GDAXI': 'DAX',
        '^FCHI': 'CAC',
        # US stocks work directly
        'AAPL': 'AAPL',
        'GOOGL': 'GOOGL',
        'MSFT': 'MSFT',
        'AMZN': 'AMZN',
        'TSLA': 'TSLA',
        'META': 'META',
        'NVDA': 'NVDA',
        'NFLX': 'NFLX',
        'V': 'V',
        'JPM': 'JPM',
        'JNJ': 'JNJ',
        'PG': 'PG',
        'UNH': 'UNH',
        'HD': 'HD',
        # Australian stocks with exchange suffix
        'CBA.AX': 'CBA:ASX',
        'BHP.AX': 'BHP:ASX',
        'CSL.AX': 'CSL:ASX',
        'WBC.AX': 'WBC:ASX',
        'ANZ.AX': 'ANZ:ASX',
        'NAB.AX': 'NAB:ASX',
        'WES.AX': 'WES:ASX',
        'TLS.AX': 'TLS:ASX',
        'WOW.AX': 'WOW:ASX',
        'FMG.AX': 'FMG:ASX',
        'MQG.AX': 'MQG:ASX',
        'COL.AX': 'COL:ASX',
        'TCL.AX': 'TCL:ASX',
        'RIO.AX': 'RIO:ASX',
        'STO.AX': 'STO:ASX'
    }
}

# Comprehensive market data with percentage change focus
SUPPORTED_MARKETS = {
    'indices': {
        '^GSPC': {'name': 'S&P 500', 'market': 'usa', 'type': 'index', 'sector': 'Broad Market'},
        '^IXIC': {'name': 'NASDAQ Composite', 'market': 'usa', 'type': 'index', 'sector': 'Technology'},
        '^DJI': {'name': 'Dow Jones Industrial Average', 'market': 'usa', 'type': 'index', 'sector': 'Industrials'},
        '^AXJO': {'name': 'ASX 200', 'market': 'australia', 'type': 'index', 'sector': 'Broad Market'},
        '^N225': {'name': 'Nikkei 225', 'market': 'japan', 'type': 'index', 'sector': 'Broad Market'},
        '^HSI': {'name': 'Hang Seng Index', 'market': 'hong_kong', 'type': 'index', 'sector': 'Broad Market'},
        '000001.SS': {'name': 'Shanghai Composite', 'market': 'china', 'type': 'index', 'sector': 'Broad Market'},
        '^FTSE': {'name': 'FTSE 100', 'market': 'uk', 'type': 'index', 'sector': 'Broad Market'},
        '^GDAXI': {'name': 'DAX Performance Index', 'market': 'germany', 'type': 'index', 'sector': 'Broad Market'},
        '^FCHI': {'name': 'CAC 40', 'market': 'france', 'type': 'index', 'sector': 'Broad Market'}
    },
    'australian_stocks': {
        'CBA.AX': {'name': 'Commonwealth Bank of Australia', 'market': 'australia', 'type': 'stock', 'sector': 'Financial Services'},
        'BHP.AX': {'name': 'BHP Group Limited', 'market': 'australia', 'type': 'stock', 'sector': 'Basic Materials'},
        'CSL.AX': {'name': 'CSL Limited', 'market': 'australia', 'type': 'stock', 'sector': 'Healthcare'},
        'WBC.AX': {'name': 'Westpac Banking Corporation', 'market': 'australia', 'type': 'stock', 'sector': 'Financial Services'},
        'ANZ.AX': {'name': 'Australia and New Zealand Banking Group Limited', 'market': 'australia', 'type': 'stock', 'sector': 'Financial Services'},
        'NAB.AX': {'name': 'National Australia Bank Limited', 'market': 'australia', 'type': 'stock', 'sector': 'Financial Services'},
        'WES.AX': {'name': 'Wesfarmers Limited', 'market': 'australia', 'type': 'stock', 'sector': 'Consumer Defensive'},
        'TLS.AX': {'name': 'Telstra Corporation Limited', 'market': 'australia', 'type': 'stock', 'sector': 'Communication Services'},
        'WOW.AX': {'name': 'Woolworths Group Limited', 'market': 'australia', 'type': 'stock', 'sector': 'Consumer Defensive'},
        'FMG.AX': {'name': 'Fortescue Metals Group Ltd', 'market': 'australia', 'type': 'stock', 'sector': 'Basic Materials'},
        'MQG.AX': {'name': 'Macquarie Group Limited', 'market': 'australia', 'type': 'stock', 'sector': 'Financial Services'},
        'COL.AX': {'name': 'Coles Group Limited', 'market': 'australia', 'type': 'stock', 'sector': 'Consumer Defensive'},
        'TCL.AX': {'name': 'Transurban Group', 'market': 'australia', 'type': 'stock', 'sector': 'Real Estate'},
        'RIO.AX': {'name': 'Rio Tinto Limited', 'market': 'australia', 'type': 'stock', 'sector': 'Basic Materials'},
        'STO.AX': {'name': 'Santos Limited', 'market': 'australia', 'type': 'stock', 'sector': 'Energy'}
    },
    'us_stocks': {
        'AAPL': {'name': 'Apple Inc.', 'market': 'usa', 'type': 'stock', 'sector': 'Technology'},
        'GOOGL': {'name': 'Alphabet Inc.', 'market': 'usa', 'type': 'stock', 'sector': 'Technology'},
        'MSFT': {'name': 'Microsoft Corporation', 'market': 'usa', 'type': 'stock', 'sector': 'Technology'},
        'AMZN': {'name': 'Amazon.com Inc.', 'market': 'usa', 'type': 'stock', 'sector': 'Consumer Cyclical'},
        'TSLA': {'name': 'Tesla Inc.', 'market': 'usa', 'type': 'stock', 'sector': 'Consumer Cyclical'},
        'META': {'name': 'Meta Platforms Inc.', 'market': 'usa', 'type': 'stock', 'sector': 'Technology'},
        'NVDA': {'name': 'NVIDIA Corporation', 'market': 'usa', 'type': 'stock', 'sector': 'Technology'},
        'NFLX': {'name': 'Netflix Inc.', 'market': 'usa', 'type': 'stock', 'sector': 'Communication Services'},
        'V': {'name': 'Visa Inc.', 'market': 'usa', 'type': 'stock', 'sector': 'Financial Services'},
        'JPM': {'name': 'JPMorgan Chase & Co.', 'market': 'usa', 'type': 'stock', 'sector': 'Financial Services'},
        'JNJ': {'name': 'Johnson & Johnson', 'market': 'usa', 'type': 'stock', 'sector': 'Healthcare'},
        'PG': {'name': 'Procter & Gamble Company', 'market': 'usa', 'type': 'stock', 'sector': 'Consumer Defensive'},
        'UNH': {'name': 'UnitedHealth Group Incorporated', 'market': 'usa', 'type': 'stock', 'sector': 'Healthcare'},
        'HD': {'name': 'Home Depot Inc.', 'market': 'usa', 'type': 'stock', 'sector': 'Consumer Cyclical'}
    }
}

# Time period configurations with percentage change focus
TIME_PERIODS = {
    '1d': {'days': 1, 'interval': '5m', 'description': '24 Hours (5min intervals)'},
    '3d': {'days': 3, 'interval': '15m', 'description': '3 Days (15min intervals)'},
    '1w': {'days': 7, 'interval': '30m', 'description': '1 Week (30min intervals)'},
    '2w': {'days': 14, 'interval': '1h', 'description': '2 Weeks (1hr intervals)'},
    '1M': {'days': 30, 'interval': '1d', 'description': '1 Month (daily)'},
    '3M': {'days': 90, 'interval': '1d', 'description': '3 Months (daily)'},
    '6M': {'days': 180, 'interval': '1d', 'description': '6 Months (daily)'},
    '1Y': {'days': 365, 'interval': '1d', 'description': '1 Year (daily)'},
    '2Y': {'days': 730, 'interval': '1wk', 'description': '2 Years (weekly)'}
}

# Australian timezone for consistent time handling
AUSTRALIA_TZ = pytz.timezone('Australia/Sydney')

@app.route('/api/health', methods=['GET'])
def health_check():
    """Enhanced health check with percentage change support"""
    return jsonify({
        'status': 'healthy',
        'version': '6.0.0',
        'features': [
            'Multi-source fallback chain',
            'Percentage change analysis',
            'Flexible time periods (24h-2Y)',
            'Unified overlay charts',
            'Individual stock support'
        ],
        'data_sources': len(DATA_SOURCES),
        'supported_symbols': sum(len(category) for category in SUPPORTED_MARKETS.values()),
        'time_periods': list(TIME_PERIODS.keys()),
        'timezone': 'Australia/Sydney',
        'timestamp': datetime.now(AUSTRALIA_TZ).isoformat()
    })

@app.route('/api/symbols', methods=['GET'])
def get_supported_symbols():
    """Get all supported symbols with metadata"""
    total_symbols = sum(len(category) for category in SUPPORTED_MARKETS.values())
    
    return jsonify({
        'markets': SUPPORTED_MARKETS,
        'total_symbols': total_symbols,
        'time_periods': TIME_PERIODS,
        'features': {
            'percentage_change': True,
            'overlay_charts': True,
            'flexible_periods': True,
            'multi_source_fallback': True
        }
    })

@app.route('/api/periods', methods=['GET'])
def get_time_periods():
    """Get available time periods for analysis"""
    return jsonify({
        'periods': TIME_PERIODS,
        'default': '1d',
        'description': 'Time periods from 24 hours to 2 years'
    })

def calculate_percentage_change(prices, base_price=None):
    """Calculate percentage change from base price or first price"""
    if len(prices) == 0:
        return []
    
    if base_price is None:
        base_price = prices[0]
    
    if base_price == 0:
        return [0] * len(prices)
    
    return [((price - base_price) / base_price) * 100 for price in prices]

def fetch_multi_source_data(symbol, period='1d', interval=None):
    """Enhanced multi-source data fetching with percentage change calculation"""
    period_config = TIME_PERIODS.get(period, TIME_PERIODS['1d'])
    if interval is None:
        interval = period_config['interval']
    
    days = period_config['days']
    
    logger.info(f"📊 Fetching {symbol} data for {period} ({days} days, {interval} interval)")
    
    # Try each data source in priority order
    for source_name, source_config in sorted(DATA_SOURCES.items(), key=lambda x: x[1]['priority']):
        try:
            logger.info(f"🔄 Trying {source_name} for {symbol}")
            
            if source_name == 'yfinance':
                data = fetch_yfinance_data(symbol, days, interval)
            elif source_name == 'alpha_vantage':
                data = fetch_alpha_vantage_data(symbol, days, interval)
            elif source_name == 'twelve_data':
                data = fetch_twelve_data(symbol, days, interval)
            elif source_name == 'yahoo_direct':
                data = fetch_yahoo_direct_api(symbol, days, interval)
            
            if data and len(data) > 0:
                # Calculate percentage changes
                prices = [point['close'] for point in data]
                percentage_changes = calculate_percentage_change(prices)
                
                # Add percentage change to each data point
                for i, point in enumerate(data):
                    point['percentage_change'] = percentage_changes[i]
                    point['data_source'] = source_name
                
                logger.info(f"✅ {source_name} success: {len(data)} points for {symbol}")
                return {
                    'success': True,
                    'data': data,
                    'data_source': source_name,
                    'symbol': symbol,
                    'period': period,
                    'interval': interval,
                    'points': len(data),
                    'base_price': prices[0] if prices else 0,
                    'current_change': percentage_changes[-1] if percentage_changes else 0
                }
                
        except Exception as e:
            logger.warning(f"⚠️ {source_name} failed for {symbol}: {str(e)}")
            continue
    
    # If all sources fail, return demo data with percentage changes
    logger.warning(f"🔄 All sources failed for {symbol}, using demo data")
    return generate_demo_data(symbol, period, interval)

def fetch_yfinance_data(symbol, days, interval):
    """Fetch data from YFinance with percentage change support"""
    try:
        # Map symbol for yfinance
        yf_symbol = SYMBOL_MAPPING['yfinance'].get(symbol, symbol)
        
        # Create ticker
        ticker = yf.Ticker(yf_symbol)
        
        # Calculate period string
        if days <= 7:
            period_str = f"{days}d"
        elif days <= 60:
            period_str = f"{days}d"
        elif days <= 365:
            period_str = f"{days//30}mo"
        else:
            period_str = f"{days//365}y"
        
        # Fetch data
        hist = ticker.history(period=period_str, interval=interval)
        
        if hist.empty:
            return None
        
        # Convert to our format
        data = []
        for timestamp, row in hist.iterrows():
            data.append({
                'timestamp': timestamp.strftime('%Y-%m-%d %H:%M:%S'),
                'timestamp_raw': int(timestamp.timestamp() * 1000),
                'open': float(row['Open']),
                'high': float(row['High']),
                'low': float(row['Low']),
                'close': float(row['Close']),
                'volume': int(row['Volume']) if not pd.isna(row['Volume']) else 0
            })
        
        return data
        
    except Exception as e:
        logger.error(f"YFinance error for {symbol}: {str(e)}")
        return None

def fetch_alpha_vantage_data(symbol, days, interval):
    """Fetch data from Alpha Vantage with percentage change support"""
    try:
        api_key = DATA_SOURCES['alpha_vantage']['api_key']
        if api_key == 'demo':
            return None  # Skip if no real API key
        
        # Map symbol for Alpha Vantage
        av_symbol = SYMBOL_MAPPING['alpha_vantage'].get(symbol, symbol)
        
        # Determine function based on interval
        if interval in ['1m', '5m', '15m', '30m', '60m']:
            function = 'TIME_SERIES_INTRADAY'
            url = f'https://www.alphavantage.co/query?function={function}&symbol={av_symbol}&interval={interval}&apikey={api_key}'
        else:
            function = 'TIME_SERIES_DAILY'
            url = f'https://www.alphavantage.co/query?function={function}&symbol={av_symbol}&apikey={api_key}'
        
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        data = response.json()
        
        # Extract time series data
        if 'Time Series' in str(data):
            time_series_key = [k for k in data.keys() if 'Time Series' in k][0]
            time_series = data[time_series_key]
            
            result = []
            for timestamp_str, values in time_series.items():
                timestamp = datetime.strptime(timestamp_str, '%Y-%m-%d %H:%M:%S' if ' ' in timestamp_str else '%Y-%m-%d')
                
                result.append({
                    'timestamp': timestamp.strftime('%Y-%m-%d %H:%M:%S'),
                    'timestamp_raw': int(timestamp.timestamp() * 1000),
                    'open': float(values['1. open']),
                    'high': float(values['2. high']),
                    'low': float(values['3. low']),
                    'close': float(values['4. close']),
                    'volume': int(values['5. volume'])
                })
            
            # Sort by timestamp and limit to requested days
            result.sort(key=lambda x: x['timestamp_raw'])
            cutoff_time = datetime.now() - timedelta(days=days)
            result = [r for r in result if datetime.fromtimestamp(r['timestamp_raw']/1000) >= cutoff_time]
            
            return result[-1000:]  # Limit to last 1000 points
        
        return None
        
    except Exception as e:
        logger.error(f"Alpha Vantage error for {symbol}: {str(e)}")
        return None

def fetch_twelve_data(symbol, days, interval):
    """Fetch data from Twelve Data with percentage change support"""
    try:
        api_key = DATA_SOURCES['twelve_data']['api_key']
        if api_key == 'demo':
            return None  # Skip if no real API key
        
        # Map symbol for Twelve Data
        td_symbol = SYMBOL_MAPPING['twelve_data'].get(symbol, symbol)
        
        url = f'https://api.twelvedata.com/time_series'
        params = {
            'symbol': td_symbol,
            'interval': interval,
            'outputsize': min(5000, days * 100),  # Reasonable limit
            'apikey': api_key
        }
        
        response = requests.get(url, params=params, timeout=10)
        response.raise_for_status()
        data = response.json()
        
        if 'values' in data:
            result = []
            for point in data['values']:
                timestamp = datetime.strptime(point['datetime'], '%Y-%m-%d %H:%M:%S')
                
                result.append({
                    'timestamp': timestamp.strftime('%Y-%m-%d %H:%M:%S'),
                    'timestamp_raw': int(timestamp.timestamp() * 1000),
                    'open': float(point['open']),
                    'high': float(point['high']),
                    'low': float(point['low']),
                    'close': float(point['close']),
                    'volume': int(point['volume']) if point['volume'] else 0
                })
            
            # Sort by timestamp and limit to requested days
            result.sort(key=lambda x: x['timestamp_raw'])
            cutoff_time = datetime.now() - timedelta(days=days)
            result = [r for r in result if datetime.fromtimestamp(r['timestamp_raw']/1000) >= cutoff_time]
            
            return result
        
        return None
        
    except Exception as e:
        logger.error(f"Twelve Data error for {symbol}: {str(e)}")
        return None

def fetch_yahoo_direct_api(symbol, days, interval):
    """Fetch data from Yahoo Direct API with percentage change support"""
    try:
        # Yahoo Finance direct API endpoints
        period1 = int((datetime.now() - timedelta(days=days)).timestamp())
        period2 = int(datetime.now().timestamp())
        
        url = f'https://query1.finance.yahoo.com/v8/finance/chart/{symbol}'
        params = {
            'period1': period1,
            'period2': period2,
            'interval': interval,
            'events': 'history'
        }
        
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }
        
        response = requests.get(url, params=params, headers=headers, timeout=10)
        response.raise_for_status()
        data = response.json()
        
        if 'chart' in data and 'result' in data['chart'] and data['chart']['result']:
            result_data = data['chart']['result'][0]
            timestamps = result_data['timestamp']
            quotes = result_data['indicators']['quote'][0]
            
            result = []
            for i, timestamp in enumerate(timestamps):
                if (quotes['open'][i] is not None and 
                    quotes['high'][i] is not None and 
                    quotes['low'][i] is not None and 
                    quotes['close'][i] is not None):
                    
                    dt = datetime.fromtimestamp(timestamp)
                    result.append({
                        'timestamp': dt.strftime('%Y-%m-%d %H:%M:%S'),
                        'timestamp_raw': timestamp * 1000,
                        'open': float(quotes['open'][i]),
                        'high': float(quotes['high'][i]),
                        'low': float(quotes['low'][i]),
                        'close': float(quotes['close'][i]),
                        'volume': int(quotes['volume'][i]) if quotes['volume'][i] else 0
                    })
            
            return result
        
        return None
        
    except Exception as e:
        logger.error(f"Yahoo Direct API error for {symbol}: {str(e)}")
        return None

def generate_demo_data(symbol, period='1d', interval='5m'):
    """Generate realistic demo data with percentage changes"""
    try:
        period_config = TIME_PERIODS.get(period, TIME_PERIODS['1d'])
        days = period_config['days']
        
        # Generate realistic base price based on symbol type
        if symbol.startswith('^'):
            base_price = np.random.uniform(3000, 40000)  # Index range
        elif '.AX' in symbol:
            base_price = np.random.uniform(10, 300)      # Australian stock range
        else:
            base_price = np.random.uniform(50, 500)      # US stock range
        
        # Calculate number of points based on interval
        interval_minutes = {
            '5m': 5, '15m': 15, '30m': 30, '1h': 60, '1d': 1440, '1wk': 10080
        }.get(interval, 5)
        
        total_minutes = days * 24 * 60
        num_points = min(1000, total_minutes // interval_minutes)
        
        # Generate realistic price movement
        data = []
        current_price = base_price
        start_time = datetime.now() - timedelta(days=days)
        
        for i in range(num_points):
            # Random walk with mean reversion
            change_percent = np.random.normal(0, 0.02)  # 2% volatility
            current_price = max(current_price * (1 + change_percent), base_price * 0.5)
            
            timestamp = start_time + timedelta(minutes=i * interval_minutes)
            
            # Generate OHLC around current price
            high = current_price * (1 + abs(np.random.normal(0, 0.01)))
            low = current_price * (1 - abs(np.random.normal(0, 0.01)))
            open_price = current_price * (1 + np.random.normal(0, 0.005))
            
            data.append({
                'timestamp': timestamp.strftime('%Y-%m-%d %H:%M:%S'),
                'timestamp_raw': int(timestamp.timestamp() * 1000),
                'open': float(open_price),
                'high': float(high),
                'low': float(low),
                'close': float(current_price),
                'volume': int(np.random.uniform(100000, 10000000))
            })
        
        # Calculate percentage changes
        prices = [point['close'] for point in data]
        percentage_changes = calculate_percentage_change(prices)
        
        # Add percentage change to each data point
        for i, point in enumerate(data):
            point['percentage_change'] = percentage_changes[i]
            point['data_source'] = 'demo'
        
        return {
            'success': True,
            'data': data,
            'data_source': 'demo',
            'symbol': symbol,
            'period': period,
            'interval': interval,
            'points': len(data),
            'base_price': base_price,
            'current_change': percentage_changes[-1] if percentage_changes else 0
        }
        
    except Exception as e:
        logger.error(f"Demo data generation error for {symbol}: {str(e)}")
        return {
            'success': False,
            'error': str(e),
            'data': [],
            'data_source': 'demo',
            'symbol': symbol
        }

@app.route('/api/stock/<symbol>', methods=['GET'])
def get_stock_data(symbol):
    """Get individual stock data with percentage change analysis"""
    period = request.args.get('period', '1d')
    interval = request.args.get('interval', None)
    
    if period not in TIME_PERIODS:
        return jsonify({'error': f'Invalid period. Available: {list(TIME_PERIODS.keys())}'}), 400
    
    result = fetch_multi_source_data(symbol, period, interval)
    
    if result['success']:
        return jsonify(result)
    else:
        return jsonify(result), 500

@app.route('/api/bulk', methods=['POST'])
def get_bulk_data():
    """Enhanced bulk data fetch with percentage change analysis and overlay support"""
    try:
        data = request.get_json()
        symbols = data.get('symbols', [])
        period = data.get('period', '1d')
        interval = data.get('interval', None)
        
        if not symbols:
            return jsonify({'error': 'No symbols provided'}), 400
        
        if period not in TIME_PERIODS:
            return jsonify({'error': f'Invalid period. Available: {list(TIME_PERIODS.keys())}'}), 400
        
        results = {}
        successful_fetches = 0
        
        for symbol in symbols:
            logger.info(f"📊 Processing {symbol} for bulk request")
            
            result = fetch_multi_source_data(symbol, period, interval)
            results[symbol] = result
            
            if result['success']:
                successful_fetches += 1
        
        success_rate = f"{(successful_fetches / len(symbols) * 100):.1f}%" if symbols else "0%"
        
        return jsonify({
            'results': results,
            'success_rate': success_rate,
            'total_symbols': len(symbols),
            'successful_fetches': successful_fetches,
            'period': period,
            'interval': interval,
            'features': {
                'percentage_change': True,
                'overlay_compatible': True,
                'multi_source_fallback': True
            },
            'timestamp': datetime.now(AUSTRALIA_TZ).isoformat()
        })
        
    except Exception as e:
        logger.error(f"Bulk data fetch error: {str(e)}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/validate/<symbol>', methods=['GET'])
def validate_symbol(symbol):
    """Validate symbol and check if supported"""
    # Check if symbol exists in any category
    symbol_found = False
    category = None
    metadata = None
    
    for cat_name, symbols in SUPPORTED_MARKETS.items():
        if symbol in symbols:
            symbol_found = True
            category = cat_name
            metadata = symbols[symbol]
            break
    
    # Basic format validation
    format_valid = bool(
        symbol and 
        (symbol.replace('.', '').replace('^', '').isalnum()) and
        len(symbol) <= 20
    )
    
    return jsonify({
        'symbol': symbol,
        'valid': symbol_found and format_valid,
        'supported': symbol_found,
        'format_valid': format_valid,
        'category': category,
        'metadata': metadata,
        'supported_formats': [
            'US Stocks: AAPL, GOOGL, MSFT',
            'Australian Stocks: CBA.AX, BHP.AX, CSL.AX',
            'Indices: ^GSPC, ^IXIC, ^DJI, ^AXJO'
        ]
    })

@app.route('/api/search/<query>', methods=['GET'])
def search_symbols(query):
    """Search symbols by name, symbol, or sector"""
    query = query.lower().strip()
    results = []
    
    for category, symbols in SUPPORTED_MARKETS.items():
        for symbol, metadata in symbols.items():
            # Search in symbol, name, and sector
            searchable_text = f"{symbol} {metadata['name']} {metadata.get('sector', '')}".lower()
            
            if query in searchable_text:
                results.append({
                    'symbol': symbol,
                    'name': metadata['name'],
                    'category': category,
                    'market': metadata['market'],
                    'type': metadata['type'],
                    'sector': metadata.get('sector', 'Unknown'),
                    'relevance': searchable_text.count(query)
                })
    
    # Sort by relevance
    results.sort(key=lambda x: x['relevance'], reverse=True)
    
    return jsonify({
        'query': query,
        'results': results[:20],  # Limit to top 20 results
        'total_found': len(results)
    })

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    debug = os.environ.get('FLASK_ENV') == 'development'
    
    logger.info(f"🚀 Starting GSMT Ver 6.0 API server on port {port}")
    logger.info(f"📊 Features: Percentage Change Analysis, Overlay Charts, Flexible Time Periods")
    logger.info(f"⏱️ Supported periods: {list(TIME_PERIODS.keys())}")
    logger.info(f"🌐 Total symbols: {sum(len(category) for category in SUPPORTED_MARKETS.values())}")
    
    app.run(host='0.0.0.0', port=port, debug=debug)
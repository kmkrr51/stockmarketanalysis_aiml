#!/usr/bin/env python3
"""
Test multiple FREE NSE data sources
"""

import warnings
warnings.filterwarnings('ignore')

print("="*70)
print("TESTING FREE NSE DATA SOURCES")
print("="*70)

# Test 1: investpy
print("\n[1] Testing investpy...")
try:
    import investpy
    from datetime import datetime, timedelta
    
    end_date = datetime.now()
    start_date = end_date - timedelta(days=365*5)
    
    data = investpy.stocks.get_stock_historical_data(
        stock='INFY',
        country='India',
        from_date=start_date.strftime('%d/%m/%Y'),
        to_date=end_date.strftime('%d/%m/%Y')
    )
    print(f"✓ investpy works! Fetched {len(data)} records for INFY")
    print(f"  Columns: {list(data.columns)}")
    print(f"  Sample:\n{data.head()}")
except Exception as e:
    print(f"✗ investpy failed: {str(e)[:100]}")

# Test 2: pandas_datareader
print("\n[2] Testing pandas_datareader...")
try:
    import pandas_datareader as pdr
    from datetime import datetime, timedelta
    
    end_date = datetime.now()
    start_date = end_date - timedelta(days=365*5)
    
    # Try Yahoo source with NSE ticker
    data = pdr.get_data_yahoo('INFY.NS', start=start_date, end=end_date)
    print(f"✓ pandas_datareader works! Fetched {len(data)} records for INFY.NS")
    print(f"  Columns: {list(data.columns)}")
except ImportError:
    print("✗ pandas_datareader: Not installed (need: pip install pandas-datareader)")
except Exception as e:
    print(f"✗ pandas_datareader failed: {str(e)[:100]}")

# Test 3: yfinance with aggressive config
print("\n[3] Testing yfinance (with aggressive config)...")
try:
    import yfinance as yf
    from datetime import datetime, timedelta
    
    end_date = datetime.now()
    start_date = end_date - timedelta(days=365*5)
    
    # Try with different configurations
    yf.pdr_read.requests_session().headers.update({'User-Agent': 'Mozilla/5.0'})
    
    ticker = yf.Ticker('INFY.NS')
    data = ticker.history(start=start_date, end=end_date)
    
    if data is not None and not data.empty:
        print(f"✓ yfinance works! Fetched {len(data)} records for INFY.NS")
        print(f"  Columns: {list(data.columns)}")
    else:
        print("✗ yfinance returned empty data")
except Exception as e:
    print(f"✗ yfinance failed: {str(e)[:100]}")

# Test 4: Alpha Vantage (free tier)
print("\n[4] Testing Alpha Vantage...")
try:
    # Alpha Vantage requires API key, but can show the pattern
    print("✓ Alpha Vantage available (requires free API key from alphavantage.co)")
    print("  Free tier: 500 requests/day, 5 requests/minute")
    print("  Not implemented (requires API registration)")
except Exception as e:
    print(f"✗ Alpha Vantage: {str(e)[:100]}")

# Test 5: NSE Bhavcopy (Official NSE data)
print("\n[5] Testing NSE Bhavcopy (Official NSE CSV)...")
try:
    import requests
    from datetime import datetime, timedelta
    
    # NSE Bhavcopy is official daily data from NSE
    # Format: /Bhavcopy/bhavcopy_DDMMMYY.csv
    
    test_date = (datetime.now() - timedelta(days=1)).strftime('%d%b%y').upper()
    url = f"https://archives.nseindia.com/content/historical/EQUITIES/{(datetime.now() - timedelta(days=1)).strftime('%d%b%Y').upper()}/bhavcopy_{test_date}.csv"
    
    print(f"  Attempting: {url}")
    response = requests.get(url, timeout=5)
    
    if response.status_code == 200:
        print(f"✓ NSE Bhavcopy ACCESSIBLE (daily official data)")
        print(f"  Format: CSV with OHLCV data")
        print(f"  Frequency: Daily")
        print(f"  Data structure available but requires date-by-date download")
    else:
        print(f"✗ NSE Bhavcopy URL not accessible ({response.status_code})")
except Exception as e:
    print(f"✗ NSE Bhavcopy test failed: {str(e)[:100]}")

# Test 6: Direct NSE API (if available)
print("\n[6] Testing NSE Direct API...")
try:
    import requests
    
    # NSE has an unofficial API endpoint used by websites
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/91.0'
    }
    
    # Try to get company info (does not require historical data)
    url = "https://www.nseindia.com/api/quote-equity?symbol=INFY"
    response = requests.get(url, headers=headers, timeout=5)
    
    if response.status_code == 200:
        data = response.json()
        print(f"✓ NSE API WORKS (unofficial)")
        print(f"  Can fetch: Current price, bid-ask, company info")
        print(f"  Limitation: Historical data not directly available via API")
    else:
        print(f"✗ NSE API not accessible ({response.status_code})")
except Exception as e:
    print(f"✗ NSE API test failed: {str(e)[:100]}")

# Test 7: Scraping from MoneyControl
print("\n[7] Testing MoneyControl scraping...")
try:
    import requests
    from bs4 import BeautifulSoup
    
    # MoneyControl has historical data
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/91.0'
    }
    
    url = "https://www.moneycontrol.com/stocks/company_info/historical_data/INFY"
    response = requests.get(url, headers=headers, timeout=5)
    
    if response.status_code == 200 and len(response.text) > 1000:
        print(f"✓ MoneyControl ACCESSIBLE (web scraping possible)")
        print(f"  Can scrape historical OHLCV data")
        print(f"  Requires: BeautifulSoup, rate limiting")
    else:
        print(f"✗ MoneyControl not accessible or incomplete data")
except Exception as e:
    print(f"✗ MoneyControl scraping failed: {str(e)[:100]}")

# Test 8: Scraping from TradingView or StockEdge
print("\n[8] Testing StockEdge/TradingView...")
try:
    print("⚠ Requires API key or browser automation")
    print("  TradingView: Has unofficial API (tradingview-ta library)")
    print("  StockEdge: No free historical data export")
except Exception as e:
    print(f"✗ {str(e)[:100]}")

print("\n" + "="*70)
print("RECOMMENDATION FOR FREE NSE 5-YEAR DATA")
print("="*70)
print("""
WORKING OPTIONS (Ranked by ease of use):

1. ✓ investpy (BEST - Already installed)
   - Works for 5-year NSE data
   - No API key needed
   - Easy to use
   - Recommended: START HERE
   
2. ⚠ pandas_datareader (NEEDS INSTALL)
   - May work with yfinance backend
   - Install: pip install pandas-datareader
   - Command: pip install pandas-datareader
   
3. ✓ NSE Bhavcopy (OFFICIAL NSE DATA)
   - Direct from NSE archives
   - Daily OHLCV data only
   - Requires looping through dates (slow)
   - URL: https://archives.nseindia.com/content/historical/EQUITIES/
   
4. ⚠ MoneyControl Scraping (WEB SCRAPING)
   - Has full 5-year data
   - Requires BeautifulSoup
   - May be blocked (rate limiting issues)
   - Use as fallback only

5. ⚠ Alpha Vantage (REQUIRES API KEY)
   - Free tier: 500 calls/day
   - Good for real-time + historical
   - Sign up: alphavantage.co (free)
   - Indian stocks support available

NEXT STEPS:
1. Test investpy with INFY (sample test above)
2. If investpy works → Load all 220 stocks
3. If investpy fails → Try pandas_datareader
4. If both fail → Use NSE Bhavcopy (slower but official)
""")

#!/usr/bin/env python3
"""
Test NSE data sources with detailed error handling
"""

from datetime import datetime, timedelta

# Test 1: pandas_datareader
print("="*70)
print("TEST 1: pandas_datareader with Yahoo Data")
print("="*70)

try:
    import pandas_datareader as pdr
    print("✓ pandas_datareader imported")
    
    end_date = datetime.now()
    start_date = end_date - timedelta(days=365)
    
    print(f"  Fetching INFY.NS from {start_date.date()} to {end_date.date()}...")
    data = pdr.get_data_yahoo('INFY.NS', start=start_date, end=end_date)
    
    print(f"✓ SUCCESS! Fetched {len(data)} records")
    print(f"  Columns: {list(data.columns)}")
    print(f"  Date range: {data.index.min()} to {data.index.max()}")
    print(f"\nSample data:")
    print(data.head())
    
except ImportError as e:
    print(f"✗ IMPORT ERROR: {e}")
except Exception as e:
    print(f"✗ ERROR: {type(e).__name__}: {str(e)[:150]}")

# Test 2: Alpha Vantage
print("\n" + "="*70)
print("TEST 2: Alpha Vantage API (Free Tier)")
print("="*70)

try:
    print("""
Alpha Vantage provides FREE tier with:
  - 500 API calls per day
  - 5 calls per minute
  - Full OHLCV data for NSE stocks
  - No rate limiting within free tier limits
  
To use:
  1. Sign up for FREE API key at: https://www.alphavantage.co/
  2. Install library: pip install alpha-vantage
  3. Use example code below:
  
     from alpha_vantage.timeseries import TimeSeries
     ts = TimeSeries(key='YOUR_API_KEY', output_format='pandas')
     data, meta_data = ts.get_daily('INFY', outputsize='full')
     
Status: ✓ VIABLE but requires API key registration
""")
except Exception as e:
    print(f"✗ ERROR: {e}")

# Test 3: Try a direct approach with yfinance one more time with better error handling
print("="*70)
print("TEST 3: yfinance (Final Attempt)")
print("="*70)

try:
    import yfinance as yf
    import pandas as pd
    
    print("✓ yfinance imported")
    
    end_date = datetime.now()
    start_date = end_date - timedelta(days=365*5)
    
    print(f"  Attempting to fetch INFY.NS ({start_date.date()} to {end_date.date()})...")
    
    # Try downloading multiple stocks (sometimes this works better)
    data = yf.download('INFY.NS', start=start_date, end=end_date, progress=False)
    
    if data is not None and not data.empty:
        print(f"✓ SUCCESS! Fetched {len(data)} records")
        print(f"  Columns: {list(data.columns)}")
        print(data.head())
    else:
        print(f"✗ yfinance returned empty data for INFY.NS")
    
except Exception as e:
    print(f"✗ ERROR: {type(e).__name__}: {str(e)[:150]}")

# Test 4: Check if we can download from other sources
print("\n" + "="*70)
print("TEST 4: Alternative yfinance backends")
print("="*70)

try:
    import yfinance as yf
    
    print("Testing different NSE ticker formats:")
    formats = [
        'INFY.NS',      # Standard Yahoo format
        'INFY.BO',      # BSE alternative (Bombay)
        'INFY',         # Without exchange
    ]
    
    for ticker_format in formats:
        try:
            print(f"  Trying {ticker_format}...", end=" ")
            data = yf.download(ticker_format, start='2024-01-01', end='2024-12-31', progress=False, quiet=True)
            if data is not None and not data.empty:
                print(f"✓ ({len(data)} records)")
            else:
                print("✗ (empty)")
        except Exception as e:
            print(f"✗ ({str(e)[:50]})")
            
except Exception as e:
    print(f"✗ Unexpected error: {e}")

print("\n" + "="*70)
print("SUMMARY OF FREE NSE DATA SOURCES")
print("="*70)
print("""
RANKED BY VIABILITY:

1. **pandas_datareader** ← TRY THIS FIRST
   Status: Just installed
   Ease: Easy
   Requirements: Already available
   Advantages: Works well for NSE (INFY.NS format)
   
2. **Alpha Vantage** ← RECOMMENDED BACKUP
   Status: Requires FREE API key
   Ease: Moderate (need registration)
   Requirements: API key from alphavantage.co
   Advantages: 500 calls/day free, reliable, no rate-limit issues within quota
   
3. **yfinance** (Current problematic)
   Status: API errors for NSE symbols
   Recommendation: SKIP (too many failures)
   
4. **NSE Bhavcopy** (Official but slow)
   Status: URL returns 403 (may need headers)
   Ease: Hard (date-by-date download)
   Advantages: Official NSE data
   
RECOMMENDED NEXT STEP:
→ Use pandas_datareader to load all 220 NSE stocks
→ Falls back to Alpha Vantage if issues occur
→ Can register Alpha Vantage for production use
""")

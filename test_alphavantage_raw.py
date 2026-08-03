#!/usr/bin/env python3
"""
Test Alpha Vantage API response for NSE stocks
"""

import requests
import json

API_KEY = "XU7BIF6M2RXAKDC5"
BASE_URL = "https://www.alphavantage.co/query"

# Test 1: Try with TIME_SERIES_DAILY
print("="*70)
print("TEST 1: TIME_SERIES_DAILY for INFY")
print("="*70)

params = {
    'function': 'TIME_SERIES_DAILY',
    'symbol': 'INFY',
    'outputsize': 'full',
    'apikey': API_KEY,
    'datatype': 'json'
}

response = requests.get(BASE_URL, params=params, timeout=10)
data = response.json()

print(f"Status Code: {response.status_code}")
print(f"Response Keys: {list(data.keys())}")
print(f"\nFull Response (first 500 chars):")
print(json.dumps(data, indent=2)[:500])

if 'Information' in data:
    print(f"\n⚠ Information: {data['Information']}")
if 'Note' in data:
    print(f"\n⚠ Note: {data['Note']}")
if 'Error Message' in data:
    print(f"\n⚠ Error: {data['Error Message']}")

if 'Time Series (Daily)' in data:
    ts = data['Time Series (Daily)']
    print(f"\n✓ SUCCESS! Found {len(ts)} daily records")
    # Show first entry
    first_date = list(ts.keys())[0]
    print(f"  First date: {first_date}")
    print(f"  Data: {ts[first_date]}")
else:
    print("\n✗ No Time Series (Daily) found")

# Test 2: Try with INFY.NS format
print("\n" + "="*70)
print("TEST 2: TIME_SERIES_DAILY for INFY.NS")
print("="*70)

params = {
    'function': 'TIME_SERIES_DAILY',
    'symbol': 'INFY.NS',
    'outputsize': 'full',
    'apikey': API_KEY,
    'datatype': 'json'
}

response = requests.get(BASE_URL, params=params, timeout=10)
data = response.json()

print(f"Status Code: {response.status_code}")
print(f"Response Keys: {list(data.keys())}")

if 'Time Series (Daily)' in data:
    ts = data['Time Series (Daily)']
    print(f"✓ SUCCESS! Found {len(ts)} daily records")
else:
    print(f"✗ No Time Series found")
    print(f"Response (first 300 chars): {json.dumps(data, indent=2)[:300]}")

# Test 3: Check GLOBAL_QUOTE (should be free)
print("\n" + "="*70)
print("TEST 3: GLOBAL_QUOTE for INFY")
print("="*70)

params = {
    'function': 'GLOBAL_QUOTE',
    'symbol': 'INFY',
    'apikey': API_KEY,
}

response = requests.get(BASE_URL, params=params, timeout=10)
data = response.json()

print(f"Status Code: {response.status_code}")
print(f"Response: {json.dumps(data, indent=2)}")

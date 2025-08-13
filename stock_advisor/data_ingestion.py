import requests
import time

import os
import json
import time
import asyncio
import aiohttp

class MarketDataIngestor:
    CACHE_DIR = "cache/market_data"

    def __init__(self, api_key):
        self.api_key = api_key
        self.base_url = "https://www.alphavantage.co/query"
        if not os.path.exists(self.CACHE_DIR):
            os.makedirs(self.CACHE_DIR)

    def _cache_path(self, symbol):
        return os.path.join(self.CACHE_DIR, f"{symbol}.json")

    def _is_cache_valid(self, symbol, max_age_seconds=86400):
        path = self._cache_path(symbol)
        if not os.path.exists(path):
            return False
        age = time.time() - os.path.getmtime(path)
        return age < max_age_seconds

    def _load_cache(self, symbol):
        path = self._cache_path(symbol)
        with open(path, "r") as f:
            return json.load(f)

    def _save_cache(self, symbol, data):
        path = self._cache_path(symbol)
        with open(path, "w") as f:
            json.dump(data, f)

    async def fetch_stock_data(self, session, symbol):
        if self._is_cache_valid(symbol):
            return self._load_cache(symbol)

        params = {
            "function": "TIME_SERIES_DAILY_ADJUSTED",
            "symbol": symbol,
            "apikey": self.api_key,
            "outputsize": "compact"
        }
        async with session.get(self.base_url, params=params) as response:
            if response.status == 200:
                data = await response.json()
                if "Time Series (Daily)" in data:
                    self._save_cache(symbol, data["Time Series (Daily)"])
                    return data["Time Series (Daily)"]
                else:
                    raise ValueError(f"Error fetching data for {symbol}: {data.get('Error Message', 'Unknown error')}")
            else:
                response.raise_for_status()

    async def fetch_multiple_stocks(self, symbols, delay=12):
        # Alpha Vantage free tier allows 5 API calls per minute, so delay between calls
        all_data = {}
        async with aiohttp.ClientSession() as session:
            for symbol in symbols:
                try:
                    data = await self.fetch_stock_data(session, symbol)
                    all_data[symbol] = data
                    await asyncio.sleep(delay)
                except Exception as e:
                    print(f"Failed to fetch data for {symbol}: {e}")
        return all_data

if __name__ == "__main__":
    import os
    api_key = os.getenv("ALPHAVANTAGE_API_KEY")
    if not api_key:
        print("Please set the ALPHAVANTAGE_API_KEY environment variable.")
    else:
        symbols = ["AAPL", "MSFT", "SPY"]  # Example symbols: Apple, Microsoft, S&P 500 ETF
        ingestor = MarketDataIngestor(api_key)
        data = ingestor.fetch_multiple_stocks(symbols)
        for symbol, daily_data in data.items():
            print(f"Data for {symbol}: {list(daily_data.items())[:2]}")  # Print first 2 days of data
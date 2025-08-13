import requests

import os
import json
import time
import asyncio
import aiohttp

class FinancialNewsRetriever:
    CACHE_DIR = "cache/news"

    def __init__(self, api_key):
        self.api_key = api_key
        self.base_url = "https://newsapi.org/v2/everything"
        if not os.path.exists(self.CACHE_DIR):
            os.makedirs(self.CACHE_DIR)

    def _cache_path(self, query):
        safe_query = query.replace(" ", "_").replace("OR", "_or_").replace("AND", "_and_")
        return os.path.join(self.CACHE_DIR, f"{safe_query}.json")

    def _is_cache_valid(self, query, max_age_seconds=3600):
        path = self._cache_path(query)
        if not os.path.exists(path):
            return False
        age = time.time() - os.path.getmtime(path)
        return age < max_age_seconds

    def _load_cache(self, query):
        path = self._cache_path(query)
        with open(path, "r") as f:
            return json.load(f)

    def _save_cache(self, query, data):
        path = self._cache_path(query)
        with open(path, "w") as f:
            json.dump(data, f)

    async def fetch_news(self, query, from_date=None, to_date=None, language="en", page_size=10):
        if self._is_cache_valid(query):
            return self._load_cache(query)

        params = {
            "q": query,
            "apiKey": self.api_key,
            "language": language,
            "pageSize": page_size,
            "sortBy": "relevance"
        }
        if from_date:
            params["from"] = from_date
        if to_date:
            params["to"] = to_date

        async with aiohttp.ClientSession() as session:
            async with session.get(self.base_url, params=params) as response:
                if response.status == 200:
                    data = await response.json()
                    articles = data.get("articles", [])
                    self._save_cache(query, articles)
                    return articles
                else:
                    response.raise_for_status()

if __name__ == "__main__":
    import os
    api_key = os.getenv("NEWSAPI_API_KEY")
    if not api_key:
        print("Please set the NEWSAPI_API_KEY environment variable.")
    else:
        retriever = FinancialNewsRetriever(api_key)
        articles = retriever.fetch_news("stocks OR ETFs", page_size=5)
        for article in articles:
            print(f"Title: {article['title']}")
            print(f"Description: {article['description']}")
            print()
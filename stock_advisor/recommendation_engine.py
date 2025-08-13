from data_ingestion import MarketDataIngestor
from news_retrieval import FinancialNewsRetriever
from generative_ai import GenerativeAI
import datetime
import logging
import torch

# Configure logging
logging.basicConfig(filename='stock_advisor.log', level=logging.INFO,
                    format='%(asctime)s - %(levelname)s - %(message)s')

class RecommendationEngine:
    def __init__(self, market_api_key, news_api_key):
        logging.info("Initializing RecommendationEngine")
        self.data_ingestor = MarketDataIngestor(market_api_key)
        self.news_retriever = FinancialNewsRetriever(news_api_key)
        self.gen_ai = GenerativeAI()
        self.device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')

    async def generate_investment_advice(self, symbols):
        logging.info(f"Generating investment advice for symbols: {symbols}")
        # Limit the number of symbols to 3 to stay within free API call limits
        limited_symbols = symbols[:3]
        logging.info(f"Limited symbols to: {limited_symbols}")

        # Fetch market data with delay to respect API rate limits
        logging.info("Fetching market data")
        market_data = await self.data_ingestor.fetch_multiple_stocks(limited_symbols, delay=12)
        logging.info("Market data fetched")

        # Summarize market data for input to generative AI
        market_summary = self._summarize_market_data(market_data)
        logging.info(f"Market summary: {market_summary}")

        # Fetch and summarize news with limited page size to reduce API calls
        today = datetime.date.today()
        from_date = today - datetime.timedelta(days=7)
        logging.info("Fetching news articles")
        from_date_str = str(from_date) if from_date is not None else None
        to_date_str = str(today) if today is not None else None
        news_articles = await self.news_retriever.fetch_news(" OR ".join(limited_symbols), from_date=from_date_str, to_date=to_date_str, page_size=5)
        news_text = " ".join([article['description'] or "" for article in news_articles])
        logging.info("News articles fetched")
        news_summary = self.gen_ai.summarize_news(news_text)
        logging.info(f"News summary: {news_summary}")

        # Generate recommendation
        logging.info("Generating recommendation")
        recommendation = self.gen_ai.generate_recommendation(market_summary, news_summary)
        logging.info("Recommendation generated")
        print("Recommendation:", recommendation)
        return recommendation

    def _summarize_market_data(self, market_data):
        summaries = []
        for symbol, daily_data in market_data.items():
            # Get latest day data
            latest_date = max(daily_data.keys())
            latest_info = daily_data[latest_date]
            close_price = latest_info["4. close"]
            summaries.append(f"{symbol} closed at ${close_price} on {latest_date}.")
        return " ".join(summaries)

if __name__ == "__main__":
    import os
    market_api_key = os.getenv("ALPHAVANTAGE_API_KEY")
    news_api_key = os.getenv("NEWSAPI_API_KEY")
    if not market_api_key or not news_api_key:
        print("Please set ALPHAVANTAGE_API_KEY and NEWSAPI_API_KEY environment variables.")
    else:
        engine = RecommendationEngine(market_api_key, news_api_key)
        symbols = ["AAPL", "MSFT", "SPY"]
        advice = engine.generate_investment_advice(symbols)
        print("Investment Advice:")
        print(advice)
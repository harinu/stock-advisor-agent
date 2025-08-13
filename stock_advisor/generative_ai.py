import torch
from transformers import pipeline

class GenerativeAI:
    def __init__(self):
        # Lazy load models on first use
        self.summarizer = None
        self.generator = None
        self.device = 0 if torch.cuda.is_available() else -1

    def _load_summarizer(self):
        if self.summarizer is None:
            self.summarizer = pipeline("summarization", model="facebook/bart-large-cnn", device=self.device)

    def _load_generator(self):
        if self.generator is None:
            self.generator = pipeline("text-generation", model="EleutherAI/gpt-j-6B", device=self.device)

    def summarize_news(self, news_text):
        # Summarize the news text using the summarization pipeline
        self._load_summarizer()
        summary_list = self.summarizer(news_text, max_length=150, min_length=40, do_sample=False)
        summary = summary_list[0]['summary_text']
        return summary

    def generate_recommendation(self, market_data_summary, news_summary):
        # Generate a buy/sell recommendation based on market data and news summary
        self._load_generator()
        prompt = (
            f"Based on the following market data summary and financial news summary, "
            f"generate a clear buy or sell recommendation for stocks or ETFs, "
            f"including reasoning and suggested action:\n\n"
            f"Market Data Summary:\n{market_data_summary}\n\n"
            f"News Summary:\n{news_summary}\n\n"
            f"Recommendation:"
        )
        generated = self.generator(prompt, max_length=200, num_return_sequences=1)
        recommendation = generated[0]['generated_text'][len(prompt):].strip()
        return recommendation

if __name__ == "__main__":
    gen_ai = GenerativeAI()
    sample_news = (
        "The stock market showed mixed results today with technology stocks rising and energy stocks falling."
    )
    summary = gen_ai.summarize_news(sample_news)
    print("Summary:", summary)

    market_data_summary = "AAPL stock price increased by 2% over the last week."
    recommendation = gen_ai.generate_recommendation(market_data_summary, summary)
    print("Recommendation:", recommendation)
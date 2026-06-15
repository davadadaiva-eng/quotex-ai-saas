import yfinance as yf
import pandas as pd
from newsapi import NewsApiClient
from config import NEWS_API_KEY

class DataFetcher:
    def __init__(self):
        self.newsapi = NewsApiClient(api_key=NEWS_API_KEY) if NEWS_API_KEY else None

    def get_market_data(self, symbol, period="5d", interval="1h"):
        """Fetches OHLCV data from Yahoo Finance."""
        ticker = yf.Ticker(symbol)
        df = ticker.history(period=period, interval=interval)
        return df

    def get_latest_news(self, query, language='en'):
        """Fetches latest news related to the symbol/market."""
        if not self.newsapi:
            return []
        
        try:
            top_headlines = self.newsapi.get_everything(q=query, 
                                                        language=language, 
                                                        sort_by='publishedAt',
                                                        page_size=5)
            return top_headlines.get('articles', [])
        except Exception as e:
            print(f"Error fetching news: {e}")
            return []

if __name__ == "__main__":
    fetcher = DataFetcher()
    data = fetcher.get_market_data("EURUSD=X")
    print(data.tail())

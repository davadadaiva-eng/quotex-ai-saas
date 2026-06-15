import google.generativeai as genai
from config import GEMINI_API_KEY

class AIEngine:
    def __init__(self):
        if GEMINI_API_KEY:
            genai.configure(api_key=GEMINI_API_KEY)
            self.model = genai.GenerativeModel('gemini-1.5-flash')
        else:
            self.model = None

    def get_trading_decision(self, market_summary, news_summary):
        """Sends data to Gemini to get a trading recommendation."""
        if not self.model:
            return "Error: Gemini API Key not configured."

        prompt = f"""
        You are an expert financial analyst and algorithmic trader. 
        Analyze the following market data and sentiment to provide a trading recommendation.
        
        MARKET DATA SUMMARY:
        {market_summary}
        
        RECENT NEWS SENTIMENT:
        {news_summary}
        
        Based on the Market Structure (Support/Resistance, Trend, Momentum), provide:
        1. Current Market Condition (Bullish, Bearish, Sideways)
        2. Key Levels to watch (Support/Resistance).
        3. ADVISORY: (e.g., "Consider LOOKING FOR BUY entries", "Avoid trading", "Watch for SELL setup")
        4. Confidence Level (0-100%).
        5. Reasoning and alignment with user strategies.

        IMPORTANT: This is an advisory tool for the user. Do not include execution commands.
        Be concise and professional.
        """
        
        response = self.model.generate_content(prompt)
        return response.text

if __name__ == "__main__":
    # Test (requires API key)
    ai = AIEngine()
    # print(ai.get_trading_decision({"price": 1.08}, "No major news"))

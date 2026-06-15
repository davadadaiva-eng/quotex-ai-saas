from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from PIL import Image
import io
import os
import yfinance as yf
import pandas as pd
from ta.trend import SMAIndicator, EMAIndicator, MACD
from ta.momentum import RSIIndicator, StochRSIIndicator
from ta.volatility import BollingerBands
from newsapi import NewsApiClient
import google.generativeai as genai

app = FastAPI()

# Enable CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- MASTER CONFIG ---
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
NEWS_API_KEY = os.getenv("NEWS_API_KEY")

if GEMINI_API_KEY:
    genai.configure(api_key=GEMINI_API_KEY)
    model = genai.GenerativeModel('gemini-1.5-flash')
else:
    model = None

# --- MASTER STRATEGY GUIDE ---
MASTER_STRATEGY_GUIDE = """
### MASTER BINARY OPTIONS STRATEGY (1M/5M)
1. SMC STRUCTURE: Identify Liquidity Sweeps and Market Structure Shifts (MSS).
2. S/R FLIPS: Prioritize 'Break and Retest' at institutional levels.
3. MOMENTUM: RSI(7) Divergence + 200 EMA trend alignment.
4. CANDLESTICK: Rejection wicks (Pin bars) and Engulfing patterns are mandatory for entry.
5. OTC MODE: Filter for trend traps; prioritize 50% FVG fill.
"""

# --- HELPERS ---
class MarketAnalyzer:
    @staticmethod
    def add_indicators(df):
        df = df.copy()
        df['sma_20'] = SMAIndicator(close=df['Close'], window=20).sma_indicator()
        df['ema_200'] = EMAIndicator(close=df['Close'], window=200).ema_indicator()
        df['rsi'] = RSIIndicator(close=df['Close'], window=14).rsi()
        bb = BollingerBands(close=df['Close'])
        df['bb_high'] = bb.bollinger_hband()
        df['bb_low'] = bb.bollinger_lband()
        return df

    @staticmethod
    def get_market_summary(df):
        last_row = df.iloc[-1]
        return {
            "current_price": float(last_row['Close']),
            "rsi": float(last_row['rsi']),
            "ema_200": float(last_row['ema_200']),
            "trend_200": "Bullish" if last_row['Close'] > last_row['ema_200'] else "Bearish",
            "price_change": float((last_row['Close'] - df.iloc[-2]['Close']) / df.iloc[-2]['Close'] * 100)
        }

# --- ROUTES ---

@app.post("/api/analyze-image")
async def analyze_image(file: UploadFile = File(...)):
    if not model:
        return JSONResponse(status_code=500, content={"error": "GEMINI_API_KEY not configured in Vercel"})
    
    try:
        image_bytes = await file.read()
        image = Image.open(io.BytesIO(image_bytes))
        
        prompt = f"""
        YOU ARE THE MASTER BINARY TRADER. Analyze this chart image for a high-probability move on Quotex.
        
        MASTER STRATEGY:
        {MASTER_STRATEGY_GUIDE}
        
        TASK:
        1. Identify Market Structure and SMC patterns.
        2. Detect Price Action triggers.
        3. State BEST MOVE (CALL/PUT/WAIT).
        4. Provide detailed reasoning.
        """
        
        response = model.generate_content([prompt, image])
        return {"analysis": response.text}
    except Exception as e:
        return JSONResponse(status_code=500, content={"error": str(e)})

@app.get("/api/analyze")
async def analyze(symbol: str = "EURUSD=X", timeframe: str = "1h", period: str = "5d"):
    if not model:
        return JSONResponse(status_code=500, content={"error": "GEMINI_API_KEY not configured"})

    try:
        # Market Data
        ticker = yf.Ticker(symbol)
        df = ticker.history(period=period, interval=timeframe)
        if df.empty:
            return JSONResponse(status_code=400, content={"error": "No data found for symbol"})
        
        analyzer = MarketAnalyzer()
        df_indicators = analyzer.add_indicators(df)
        summary = analyzer.get_market_summary(df_indicators)
        
        # News
        news_text = "No News API Key"
        if NEWS_API_KEY:
            try:
                newsapi = NewsApiClient(api_key=NEWS_API_KEY)
                news = newsapi.get_everything(q=symbol, language='en', page_size=3)
                news_text = "\n".join([f"- {a['title']}" for a in news.get('articles', [])])
            except:
                news_text = "Error fetching news."

        prompt = f"""
        Analyze the following for an expert BINARY TRADING advice:
        
        STRATEGY: {MASTER_STRATEGY_GUIDE}
        DATA: {summary}
        NEWS: {news_text}
        
        Provide: Condition, Advisory (Call/Put), and Detailed Reasoning.
        """
        
        response = model.generate_content(prompt)
        return {
            "summary": summary,
            "analysis": response.text
        }
    except Exception as e:
        return JSONResponse(status_code=500, content={"error": str(e)})

@app.get("/api/health")
def health():
    return {"status": "ok", "keys_configured": bool(GEMINI_API_KEY)}

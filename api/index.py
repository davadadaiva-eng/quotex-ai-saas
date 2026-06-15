from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from data_fetcher import DataFetcher
from analysis import MarketAnalyzer
from ai_engine import AIEngine
from obsidian_integrated_bot import ObsidianKnowledgeBase, OBSIDIAN_VAULT_PATH
import os

app = FastAPI()

# Fetcher instances
fetcher = DataFetcher()
analyzer = MarketAnalyzer()
ai = AIEngine()
kb = ObsidianKnowledgeBase(OBSIDIAN_VAULT_PATH)

import json

# Master Binary Options Training Manual (Integrated Knowledge)
MASTER_TRAINING_KNOWLEDGE = """
### 1. Smart Money Concepts (SMC): The "Institutional Flow"
- Liquidity Sweep: Price takes out major Swing High/Low.
- Market Structure Shift (MSS): Aggressive break in opposite direction.
- FVG/Order Block: Entry when price returns to the gap (FVG) or the last candle before move (OB).
- Expiry: 1m TF -> 2-3m expiry; 5m TF -> 10-15m expiry.

### 2. High-Probability "Break and Retest" (S/R Flip)
- Clean Break: Price closes decisively beyond major S/R.
- Retest: Price returns to the level with lower momentum.
- Confirmation: Pin Bar, Hammer, or Engulfing at the level.
- Expiry: 5m TF -> 5m expiry; 1m TF -> 1m expiry.

### 3. RSI Momentum Divergence
- Bearish: Price Higher High + RSI Lower High.
- Bullish: Price Lower Low + RSI Higher Low.
- Entry: RSI crosses back inside 70/30 at a major Supply/Demand zone.
- Expiry: 1m TF -> 3-5m; 5m TF -> 15m.

### 4. Double Top/Bottom Patterns
- Trigger: Engulfing or Railway Track at the 2nd peak/trough.
- OTC Rule: On Quotex OTC, wait for candle to close back inside the pattern to avoid fake-outs.

### 5. Global Filters
- 200 EMA: Calls above, Puts below (Trend Alignment).
- News: No trades 15m before/after 3-Bull news.
- OTC: Focus on strong trends, avoid reversals in high-momentum zones.
"""

from fastapi import FastAPI, Request, UploadFile, File
from fastapi.responses import JSONResponse
from PIL import Image
import io
import base64

@app.post("/api/analyze-image")
async def analyze_image(file: UploadFile = File(...)):
    try:
        # 1. Read the image
        image_bytes = await file.read()
        image = Image.open(io.BytesIO(image_bytes))
        
        # 2. Prepare the prompt for Gemini Vision
        prompt = f"""
        YOU ARE THE MASTER BINARY TRADER. Analyze this chart image for a high-probability move on Quotex (1m-5m expiry).
        
        USE YOUR MASTER TRAINING RULES:
        {MASTER_TRAINING_KNOWLEDGE}
        
        TASK:
        1. Identify the Current Market Structure (HH/HL or LH/LL).
        2. Detect any SMC patterns (Liquidity Sweeps, FVGs, Order Blocks).
        3. Identify Price Action patterns (Pin Bars, Engulfing, S/R Flips).
        4. State the BEST MOVE (CALL/PUT/WAIT).
        5. Provide a detailed reasoning of WHAT you saw and WHY it leads to this decision.
        
        FORMAT:
        - VISION ANALYSIS: (Describe the chart structure and patterns seen)
        - BEST MOVE: (CALL/PUT/WAIT)
        - EXPIRY: (e.g. 1m, 2m, 5m)
        - REASONING: (Step-by-step logic)
        """
        
        if ai.model:
            # For Gemini 1.5 Flash/Pro, we pass the image directly
            response = ai.model.generate_content([prompt, image])
            return {
                "analysis": response.text
            }
        else:
            return {"error": "AI Engine not configured"}
            
    except Exception as e:
        return JSONResponse(status_code=500, content={"error": str(e)})


@app.get("/api/analyze")
async def analyze(symbol: str = "EURUSD=X", timeframe: str = "1h", period: str = "5d"):
    try:
        # 1. Market Data
        df = fetcher.get_market_data(symbol, period=period, interval=timeframe)
        if df.empty:
            return JSONResponse(status_code=400, content={"error": "Could not fetch data"})
        
        df_with_indicators = analyzer.add_indicators(df)
        summary = analyzer.get_market_summary(df_with_indicators)
        
        # 2. News
        news = fetcher.get_latest_news(symbol)
        news_text = "\n".join([f"- {a['title']}" for a in news]) if news else "No recent news."

        # 3. AI Prompt - Focused on Professional Strategy
        prompt = f"""
        You are a Master Binary Options Strategist specializing in Quotex. 
        Your goal is to provide high-probability ADVISORY for 1m-5m trades.
        
        MASTER STRATEGY RULES:
        {BINARY_STRATEGY_GUIDE}
        
        CURRENT MARKET DATA:
        {summary}
        
        RECENT NEWS:
        {news_text}
        
        Based on the data and the Master Strategy:
        1. Market Condition: (Bullish/Bearish/Ranging)
        2. advisory: (e.g., "Wait for price to hit 1.0850 then look for a PUT", "High probability CALL setup at current level")
        3. Confidence Score: (0-100%)
        4. Detailed Reasoning: (Connect indicators, price action, and news).
        
        DISCLAIMER: For analytical purposes only.
        """
        
        if ai.model:
            response = ai.model.generate_content(prompt)
            return {
                "summary": summary,
                "analysis": response.text,
                "news": news[:3]
            }
        else:
            return {"error": "AI Engine not configured"}
            
    except Exception as e:
        return JSONResponse(status_code=500, content={"error": str(e)})

@app.get("/api/health")
async def health():
    return {"status": "ok"}

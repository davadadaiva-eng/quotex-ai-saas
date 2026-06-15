import pandas as pd
from ta.trend import SMAIndicator, EMAIndicator, MACD
from ta.momentum import RSIIndicator, StochRSIIndicator
from ta.volatility import BollingerBands

class MarketAnalyzer:
    @staticmethod
    def add_indicators(df):
        """Adds technical indicators to the dataframe."""
        df = df.copy()
        
        # Trend Indicators
        df['sma_20'] = SMAIndicator(close=df['Close'], window=20).sma_indicator()
        df['ema_50'] = EMAIndicator(close=df['Close'], window=50).ema_indicator()
        df['ema_200'] = EMAIndicator(close=df['Close'], window=200).ema_indicator()
        
        # Momentum Indicators
        df['rsi'] = RSIIndicator(close=df['Close'], window=14).rsi()
        stoch = StochRSIIndicator(close=df['Close'])
        df['stoch_k'] = stoch.stochrsi_k()
        df['stoch_d'] = stoch.stochrsi_d()
        
        # MACD
        macd = MACD(close=df['Close'])
        df['macd'] = macd.macd()
        df['macd_signal'] = macd.macd_signal()
        
        # Volatility Indicators
        bb = BollingerBands(close=df['Close'])
        df['bb_high'] = bb.bollinger_hband()
        df['bb_low'] = bb.bollinger_lband()
        
        return df

    @staticmethod
    def get_market_summary(df):
        """Extracts key values for AI prompt."""
        last_row = df.iloc[-1]
        prev_row = df.iloc[-2]
        
        # Simple Structure Detection
        recent_high = df['High'].tail(20).max()
        recent_low = df['Low'].tail(20).min()
        
        summary = {
            "current_price": last_row['Close'],
            "rsi": last_row['rsi'],
            "stoch_k": last_row['stoch_k'],
            "stoch_d": last_row['stoch_d'],
            "ema_200": last_row['ema_200'],
            "bb_high": last_row['bb_high'],
            "bb_low": last_row['bb_low'],
            "trend_200": "Bullish" if last_row['Close'] > last_row['ema_200'] else "Bearish",
            "recent_high": recent_high,
            "recent_low": recent_low,
            "price_change": (last_row['Close'] - prev_row['Close']) / prev_row['Close'] * 100
        }
        return summary

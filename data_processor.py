import pandas as pd
import numpy as np
import pandas_ta as ta
import logging
from typing import Optional, List
from datetime import datetime

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger("DataProcessor")

class BinaryDataPipeline:
    def __init__(self, symbol: str, timeframe: str = "M1"):
        self.symbol = symbol
        self.timeframe = timeframe
        self.raw_df: Optional[pd.DataFrame] = None
        self.processed_df: Optional[pd.DataFrame] = None
        logger.info(f"Initialized BinaryDataPipeline for {self.symbol} ({self.timeframe})")

    def load_data_from_csv(self, file_path: str) -> None:
        try:
            self.raw_df = pd.read_csv(file_path, parse_dates=['timestamp'], index_col='timestamp')
            logger.info(f"Successfully loaded {len(self.raw_df)} rows.")
        except Exception as e:
            logger.error(f"Critical failure during data ingestion: {str(e)}")
            raise

    def filter_otc_data(self) -> None:
        if self.raw_df is None: return
        self.raw_df = self.raw_df[self.raw_df.index.dayofweek < 5]
        logger.info("OTC Filter: Removed weekend data.")

    def engineer_features(self) -> None:
        if self.raw_df is None: return
        df = self.raw_df.copy()
        df['RSI_14'] = ta.rsi(df['close'], length=14)
        macd = ta.macd(df['close'])
        df['MACD'] = macd['MACD_12_26_9']
        bbands = ta.bbands(df['close'], length=20)
        df['BB_Upper'] = bbands['BBU_20_2.0']
        df['BB_Lower'] = bbands['BBL_20_2.0']
        df['EMA_200'] = ta.ema(df['close'], length=200)
        df.dropna(inplace=True)
        self.processed_df = df

    def generate_labels(self, expiry_candles: int = 1) -> None:
        if self.processed_df is None: return
        self.processed_df['Target'] = (self.processed_df['close'].shift(-expiry_candles) > self.processed_df['close']).astype(int)
        self.processed_df = self.processed_df.iloc[:-expiry_candles].copy()

    def get_processed_data(self) -> pd.DataFrame:
        return self.processed_df

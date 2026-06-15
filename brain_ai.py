import xgboost as xgb
import pandas as pd
import numpy as np
import logging
from typing import Tuple, Optional

logger = logging.getLogger("BrainAI")

class BinaryBrain:
    def __init__(self, probability_threshold: float = 0.72):
        self.model: Optional[xgb.XGBClassifier] = None
        self.threshold = probability_threshold
        self.params = {'n_estimators': 500, 'max_depth': 6, 'learning_rate': 0.05, 'objective': 'binary:logistic'}

    def train(self, df: pd.DataFrame):
        X = df.drop(columns=['Target', 'open', 'high', 'low', 'close', 'volume'], errors='ignore')
        y = df['Target']
        self.model = xgb.XGBClassifier(**self.params)
        self.model.fit(X, y)
        logger.info("Brain training complete.")

    def predict_signal(self, current_features: pd.DataFrame) -> Tuple[Optional[int], float]:
        if self.model is None: return None, 0.0
        X_live = current_features.drop(columns=['open', 'high', 'low', 'close', 'volume'], errors='ignore')
        probs = self.model.predict_proba(X_live)[0]
        if probs[1] >= self.threshold: return 1, probs[1]
        if probs[0] >= self.threshold: return 0, probs[0]
        return None, max(probs)

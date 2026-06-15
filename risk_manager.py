import logging
logger = logging.getLogger("RiskManager")

class RiskGuardian:
    def __init__(self, initial_balance: float, risk_per_trade_percent: float = 1.5, daily_loss_limit: float = 15.00):
        self.balance = initial_balance
        self.risk_per_trade = risk_per_trade_percent / 100
        self.daily_loss_limit = daily_loss_limit
        self.daily_pl = 0.0

    def calculate_trade_amount(self) -> float:
        return max(self.balance * self.risk_per_trade, 1.0)

    def check_permission(self) -> bool:
        return self.daily_pl > -self.daily_loss_limit

    def update(self, pl: float):
        self.balance += pl
        self.daily_pl += pl

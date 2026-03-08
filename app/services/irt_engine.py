from __future__ import annotations
import math
import logging
from app.config import get_settings

logger = logging.getLogger(__name__)

class IRTEngine:
    def __init__(self) -> None:
        settings = get_settings()
        self.alpha: float = settings.irt_learning_rate
        self.theta_min: float = settings.irt_theta_min
        self.theta_max: float = settings.irt_theta_max

    def probability_correct(self, theta: float, difficulty: float) -> float:
        b = (difficulty - 0.5) * 4.0
        exponent = max(-500.0, min(500.0, -(theta - b)))
        return 1.0 / (1.0 + math.exp(exponent))

    def update_theta(self, theta: float, difficulty: float, is_correct: bool) -> float:
        p = self.probability_correct(theta, difficulty)
        x = 1.0 if is_correct else 0.0
        theta_new = theta + self.alpha * (x - p)
        return max(self.theta_min, min(self.theta_max, theta_new))

    def select_difficulty(self, theta: float) -> float:
        target = theta / 4.0 + 0.5
        return max(0.1, min(1.0, target))

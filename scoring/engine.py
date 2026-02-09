import pandas as pd
import numpy as np

class CredibilityScoringEngine:
    def __init__(self):
        pass

    def calculate_direction_score(self, predicted, actual_open, actual_close):
        actual_trend = "Bullish" if actual_close > actual_open else "Bearish"
        if abs(actual_close - actual_open) / actual_open < 0.001: # 0.1% change is Neutral
            actual_trend = "Neutral"
            
        if predicted == actual_trend:
            return 1.0
        elif predicted == "Neutral" or actual_trend == "Neutral":
            return 0.5
        else:
            return 0.0

    def calculate_level_accuracy(self, level, target_level, tolerance=0.01):
        """
        level: predicted S or R
        target_level: actual Low (for S) or High (for R)
        """
        error = abs(level - target_level) / target_level
        score = max(0, 1 - (error / tolerance))
        return score

    def score_prediction(self, prediction, actual_data):
        """
        prediction: dict with support_levels, resistance_levels, predicted_direction
        actual_data: dict with Open, High, Low, Close
        """
        # 1. Directional Accuracy
        dir_score = self.calculate_direction_score(
            prediction['predicted_direction'], 
            actual_data['Open'], 
            actual_data['Close']
        )
        
        # 2. Support Accuracy
        s_scores = []
        actual_low = actual_data['Low']
        for s in prediction['support_levels']:
            # We want the support to be slightly above or at the actual low
            s_scores.append(self.calculate_level_accuracy(s, actual_low))
        support_score = np.mean(s_scores) if s_scores else 0.5 # Default if no levels provided
        
        # 3. Resistance Accuracy
        r_scores = []
        actual_high = actual_data['High']
        for r in prediction['resistance_levels']:
            r_scores.append(self.calculate_level_accuracy(r, actual_high))
        resistance_score = np.mean(r_scores) if r_scores else 0.5
        
        # Weighted Final Score
        final_score = (dir_score * 0.4) + (support_score * 0.3) + (resistance_score * 0.3)
        
        return {
            "overall_score": round(final_score, 4),
            "direction_score": dir_score,
            "support_score": round(support_score, 4),
            "resistance_score": round(resistance_score, 4),
            "details": {
                "avg_s_score": np.mean(s_scores) if s_scores else None,
                "avg_r_score": np.mean(r_scores) if r_scores else None
            }
        }

    def generate_ranking(self, scores_df):
        """
        scores_df: DataFrame with 'publisher', 'overall_score', etc.
        """
        ranking = scores_df.groupby('publisher').agg({
            'overall_score': 'mean',
            'direction_score': 'mean',
            'support_score': 'mean',
            'resistance_score': 'mean',
            'publisher': 'count'
        }).rename(columns={'publisher': 'count'}).sort_values(by='overall_score', ascending=False)
        return ranking

if __name__ == "__main__":
    engine = CredibilityScoringEngine()
    pred = {
        "predicted_direction": "Bullish",
        "support_levels": [25500, 25400],
        "resistance_levels": [25800, 26000]
    }
    actual = {
        "Open": 25600,
        "High": 25850,
        "Low": 25480,
        "Close": 25750
    }
    score = engine.score_prediction(pred, actual)
    print(score)

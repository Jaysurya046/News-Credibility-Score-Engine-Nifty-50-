import re
import spacy

# Load spaCy model for NLP tasks
try:
    nlp = spacy.load("en_core_web_sm")
except:
    import os
    os.system("python -m spacy download en_core_web_sm")
    nlp = spacy.load("en_core_web_sm")

class NiftyPredictionParser:
    def __init__(self):
        # Regex patterns for support and resistance
        self.support_patterns = [
            r"support\s+(?:level|at|zone|near|range|is)\s+(?:of\s+)?([\d,]{5,6})",
            r"S1[:\s]+([\d,]{5,6})",
            r"S2[:\s]+([\d,]{5,6})",
            r"S3[:\s]+([\d,]{5,6})",
            r"immediate\s+support\s+at\s+([\d,]{5,6})",
            r"([\d,]{5,6})\s+(?:will|could|may)\s+act\s+as\s+support"
        ]
        self.resistance_patterns = [
            r"resistance\s+(?:level|at|zone|near|range|is)\s+(?:of\s+)?([\d,]{5,6})",
            r"R1[:\s]+([\d,]{5,6})",
            r"R2[:\s]+([\d,]{5,6})",
            r"R3[:\s]+([\d,]{5,6})",
            r"immediate\s+resistance\s+at\s+([\d,]{5,6})",
            r"([\d,]{5,6})\s+(?:will|could|may)\s+act\s+as\s+resistance"
        ]
        self.direction_bullish = [r"bullish", r"positive", r"buy on dips", r"upside", r"rally", r"breakout", r"higher highs"]
        self.direction_bearish = [r"bearish", r"negative", r"sell on rallies", r"downside", r"correction", r"breakdown", r"lower lows"]

    def clean_number(self, text):
        return float(text.replace(",", ""))

    def extract_levels(self, text):
        supports = []
        resistances = []
        
        for p in self.support_patterns:
            matches = re.finditer(p, text, re.IGNORECASE)
            for m in matches:
                supports.append(self.clean_number(m.group(1)))
                
        for p in self.resistance_patterns:
            matches = re.finditer(p, text, re.IGNORECASE)
            for m in matches:
                resistances.append(self.clean_number(m.group(1)))
        
        # Unique and sorted
        return sorted(list(set(supports))), sorted(list(set(resistances)))

    def extract_bias(self, text):
        text = text.lower()
        bull_score = sum(1 for p in self.direction_bullish if re.search(p, text))
        bear_score = sum(1 for p in self.direction_bearish if re.search(p, text))
        
        if bull_score > bear_score:
            return "Bullish"
        elif bear_score > bull_score:
            return "Bearish"
        else:
            return "Neutral"

    def parse_article(self, article_data):
        """
        article_data: dict with 'title', 'content', 'publisher', 'date'
        """
        content = article_data.get('content', '')
        title = article_data.get('title', '')
        full_text = title + ". " + content
        
        supports, resistances = self.extract_levels(full_text)
        bias = self.extract_bias(full_text)
        
        return {
            "date": article_data.get('date'),
            "publisher": article_data.get('publisher'),
            "analyst": article_data.get('analyst', 'Unknown'),
            "predicted_direction": bias,
            "support_levels": supports,
            "resistance_levels": resistances,
            "raw_text_length": len(content)
        }

if __name__ == "__main__":
    parser = NiftyPredictionParser()
    sample_text = "Nifty is showing a bullish bias. Support at 25,500 and 25,200. Resistance is near 25,800 and 26,000. R1 at 25,850."
    result = parser.parse_article({"title": "Daily Outlook", "content": sample_text, "publisher": "Test", "date": "2026-02-10"})
    print(result)

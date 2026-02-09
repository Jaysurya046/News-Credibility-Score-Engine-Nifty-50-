# Nifty 50 News Credibility Score Engine

An automated system that evaluates the credibility of pre-market NIFTY50 predictions published by financial news sources.

## Features
- **Data Ingestion**: Playwright-based scraping for dynamic news sites.
- **NLP Parsing**: Extraction of Support/Resistance levels and directional bias using Regex and spaCy.
- **Market Benchmarking**: Fetches actual Nifty 50 intraday data to verify predictions.
- **Scoring Engine**: Weighted metric combining directional accuracy and level proximity.
- **Analytics**: Rankings and performance trends for various publishers/analysts.

## Project Structure
- `scrapers/`: Scripts for fetching news articles (Moneycontrol, etc.).
- `parsers/`: Logic to structure raw text into predictable variables.
- `utils/`: Market data fetching and shared utilities.
- `scoring/`: Core credibility scoring logic.
- `analysis/`: Performance evaluation and reporting.
- `data/`: Raw and processed datasets.

## Setup
1. Install dependencies:
   ```bash
   pip install -r requirements.txt
   python -m playwright install chromium
   python -m spacy download en_core_web_sm
   ```

2. Run the engine:
   ```bash
   # Live scraping (requires internet and stable connection)
   python main.py
   
   # Mock demonstration
   python main.py --mock
   ```

3. View analysis:
   ```bash
   python analysis/performance_report.py
   ```

## Scoring Methodology
- **Directional Accuracy (40%)**: Matches the predicted bias with the actual day's movement (Close vs Open).
- **Support Accuracy (30%)**: Proximity of predicted support levels to the day's actual Low.
- **Resistance Accuracy (30%)**: Proximity of predicted resistance levels to the day's actual High.
- **Tolerance**: 1.0% error band allowed for level accuracy calculations.

## Publisher Rankings
The system generates automated rankings based on historical performance, helping users identify the most reliable news sources for market levels.

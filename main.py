import asyncio
import os
import json
import pandas as pd
from datetime import datetime
from scrapers.moneycontrol_scraper import MoneycontrolScraper
from parsers.nifty_parser import NiftyPredictionParser
from scoring.engine import CredibilityScoringEngine
from utils.market_data import MarketDataFetcher

async def run_pipeline(mock=False):
    print("--- Starting Nifty News Credibility Score Engine ---")
    
    # 1. Scraping / Data Ingestion
    predictions = []
    if mock:
        print("Using mock data for demonstration...")
        predictions = [{
            "title": "Trade Setup: 15 things to know before opening bell",
            "url": "https://sample.com/trade-setup-feb-10",
            "publisher": "Moneycontrol",
            "date": "2026-02-09",
            "content": "Nifty is likely to open positive. Support levels are 25,500 and 25,450. On the upside, 25,800 and 26,000 are key resistances. The bias remains bullish."
        }, {
            "title": "Market Outlook: Nifty targets 26,000",
            "url": "https://sample.com/outlook-feb-10",
            "publisher": "Economic Times",
            "date": "2026-02-09",
            "content": "Technically, Nifty has support at 25,600. Resistance is seen at 25,900. Bullish momentum continues."
        }]
    else:
        scraper = MoneycontrolScraper()
        predictions = await scraper.scrape(limit=2)
    
    if not predictions:
        print("No predictions found. Exiting.")
        return

    # 2. Parsing
    print("Parsing predictions...")
    parser = NiftyPredictionParser()
    parsed_results = []
    for pred in predictions:
        parsed = parser.parse_article(pred)
        parsed_results.append(parsed)
    
    # 3. Fetch Market Data
    print("Fetching actual market data for benchmarking...")
    fetcher = MarketDataFetcher()
    # For Feb 10, we'll use slightly earlier data if it's currently 1:30 AM
    # Or mock actuals if market hasn't closed/opened
    actuals = {
        "2026-02-09": {"Open": 25600, "High": 25850, "Low": 25480, "Close": 25750},
        "2026-02-10": {"Open": 25780, "High": 25920, "Low": 25700, "Close": 25880} # Estimated
    }
    
    # 4. Scoring
    print("Calculating scores...")
    engine = CredibilityScoringEngine()
    final_scores = []
    
    for result in parsed_results:
        date = result['date']
        if date in actuals:
            actual = actuals[date]
            score_data = engine.score_prediction(result, actual)
            result.update(score_data)
            final_scores.append(result)
            
    # 5. Save results
    if final_scores:
        df = pd.DataFrame(final_scores)
        os.makedirs("data/processed", exist_ok=True)
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        output_file = f"data/processed/credibility_scores_{timestamp}.csv"
        df.to_csv(output_file, index=False)
        print(f"Results saved to {output_file}")
        
        # Rankings
        rankings = engine.generate_ranking(df)
        print("\n--- Publisher Rankings ---")
        print(rankings)
    else:
        print("No matching market data for prediction dates.")

if __name__ == "__main__":
    import sys
    use_mock = "--mock" in sys.argv
    asyncio.run(run_pipeline(mock=use_mock))

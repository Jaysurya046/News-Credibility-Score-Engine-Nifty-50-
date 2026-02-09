import nsepython
import pandas as pd
from datetime import datetime, timedelta
import json
import os

class MarketDataFetcher:
    def __init__(self):
        pass

    def get_nifty50_live(self):
        """Fetch current live data for Nifty 50"""
        try:
            # Using nse_get_index_quote from the confirmed list
            data = nsepython.nse_get_index_quote("NIFTY 50")
            return data
        except Exception as e:
            print(f"Error fetching live Nifty 50: {e}")
            return None

    def get_historical_data(self, symbol="NIFTY 50", days=30):
        """
        Fetch historical day-wise data.
        """
        try:
            # index_history(symbol, start_date, end_date)
            end_date = datetime.now().strftime("%d-%m-%Y")
            start_date = (datetime.now() - timedelta(days=days)).strftime("%d-%m-%Y")
            print(f"Fetching historical data for {symbol} from {start_date} to {end_date}...")
            data = nsepython.index_history(symbol, start_date, end_date)
            return data
        except Exception as e:
            print(f"Error fetching historical data: {e}")
            return None

    def save_market_data(self, data, filename):
        path = os.path.join("data", "raw", "market", filename)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, 'w', encoding='utf-8') as f:
            if isinstance(data, pd.DataFrame):
                data.to_json(path, orient="records", indent=4)
            else:
                json.dump(data, f, indent=4)
        print(f"Saved market data to {path}")

if __name__ == "__main__":
    fetcher = MarketDataFetcher()
    live = fetcher.get_nifty50_live()
    if live:
        # Check standard keys based on typical nse_get_index_quote output
        # It typically returns a dict with 'lastPrice' or similar
        print(f"Nifty 50 Live Data Received")
        fetcher.save_market_data(live, f"nifty_live_{datetime.now().strftime('%Y%mk%d')}.json")
    
    # Try historical
    hist = fetcher.get_historical_data(days=5)
    if hist is not None:
        print("Historical data fetched.")
        fetcher.save_market_data(hist, "nifty_hist_recent.json")

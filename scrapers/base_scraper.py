import asyncio
from playwright.async_api import async_playwright
import pandas as pd
import json
import os
from datetime import datetime

class BaseScraper:
    def __init__(self, base_url):
        self.base_url = base_url
        self.browser = None
        self.context = None
        self.page = None

    async def start_browser(self):
        self.playwright = await async_playwright().start()
        self.browser = await self.playwright.chromium.launch(headless=True)
        self.context = await self.browser.new_context(
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36"
        )
        self.page = await self.context.new_page()

    async def stop_browser(self):
        if self.browser:
            await self.browser.close()
        if self.playwright:
            await self.playwright.stop()

    def save_raw_data(self, data, filename):
        path = os.path.join("data", "raw", filename)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, 'w', encoding='utf-8') as f:
            if isinstance(data, (dict, list)):
                json.dump(data, f, indent=4)
            else:
                f.write(data)
        print(f"Saved raw data to {path}")

    async def scrape(self):
        raise NotImplementedError("Subclasses must implement scrape()")

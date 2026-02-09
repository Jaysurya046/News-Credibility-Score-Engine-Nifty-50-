import asyncio
from playwright.async_api import async_playwright
import bs4
import json
import os
from datetime import datetime
from scrapers.base_scraper import BaseScraper

class MoneycontrolScraper(BaseScraper):
    def __init__(self):
        super().__init__("https://www.moneycontrol.com/news/tags/trade-setup.html")

    async def get_article_links(self):
        print(f"Fetching article links from {self.base_url}...")
        await self.page.goto(self.base_url, wait_until="domcontentloaded")
        # Simulate some scrolling to trigger any lazy loading
        for _ in range(3):
            await self.page.mouse.wheel(0, 500)
            await asyncio.sleep(1)
            
        content = await self.page.content()
        soup = bs4.BeautifulSoup(content, 'lxml')
        
        # Look for headlines containing 'trade setup'
        links = []
        # Pattern: links with 'trade-setup' and 'things-to-know'
        tags = soup.find_all('a', href=lambda x: x and 'trade-setup' in x and 'things-to-know' in x)
        
        for tag in tags:
            href = tag.get('href')
            if not href.startswith('http'):
                href = "https://www.moneycontrol.com" + href
            
            title = tag.get_text(strip=True)
            if title and href not in [l['url'] for l in links]:
                links.append({
                    "title": title,
                    "url": href,
                    "publisher": "Moneycontrol"
                })
        
        return links

    async def scrape_article(self, article_info):
        url = article_info['url']
        print(f"Scraping article: {url}")
        try:
            await self.page.goto(url, wait_until="domcontentloaded")
            # Wait for article content
            # MC articles are usually in div with id 'contentdata' or class 'content_wrapper'
            await self.page.wait_for_selector(".content_wrapper, #contentdata", timeout=10000)
            
            content = await self.page.content()
            soup = bs4.BeautifulSoup(content, 'lxml')
            
            # Extract main text
            content_div = soup.select_one(".content_wrapper, #contentdata")
            paragraphs = content_div.find_all('p') if content_div else []
            full_text = "\n".join([p.get_text(strip=True) for p in paragraphs])
            
            # Extract date
            date_str = soup.select_one(".article_schedule, .date-time")
            date_val = date_str.get_text(strip=True) if date_str else datetime.now().strftime("%Y-%m-%d")

            article_info['content'] = full_text
            article_info['date_string'] = date_val
            article_info['scraped_at'] = datetime.now().isoformat()
            
            return article_info
        except Exception as e:
            print(f"Error scraping {url}: {e}")
            return None

    async def scrape(self, limit=5):
        await self.start_browser()
        links = await self.get_article_links()
        
        results = []
        for link in links[:limit]:
            data = await self.scrape_article(link)
            if data:
                results.append(data)
                self.save_raw_data(data, f"mc_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json")
            await asyncio.sleep(2) # rate limiting
            
        await self.stop_browser()
        return results

if __name__ == "__main__":
    scraper = MoneycontrolScraper()
    # To run: asyncio.run(scraper.scrape(limit=1))
    print("Scraper ready. Use asyncio.run() to execute.")

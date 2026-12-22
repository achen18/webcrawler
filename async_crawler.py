import aiohttp
import asyncio
from crawl import normalize_url, extract_page_data

from urllib.parse import urlparse


class AsyncCrawler:

    def __init__(self, base_url, base_domain, page_data, visited, lock, max_concurrency, max_pages, session = None) -> None:
        self.base_url = base_url
        self.base_domain = base_domain
        self.page_data = page_data
        self.visited = visited
        self.lock = lock
        self.max_concurrency = max_concurrency
        self.semaphore = asyncio.Semaphore(self.max_concurrency)
        self.session = session
        self.max_pages = max_pages

        self.should_stop = False
        self.all_tasks = set()

    async def __aenter__(self):
        self.session = aiohttp.ClientSession()
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        await self.session.close()

    async def add_page_visit(self, normalized_url):

        async with self.lock:
            if self.should_stop:
                return False

            if normalized_url in self.visited:
                return False

            if len(self.visited) >= self.max_pages:
                self.should_stop = True
                print("Reached maximum number of pages to crawl.")

                # let alreadly scheduled fetches finish
                # they will naturally finish, anything already scheduled
                # already passed checks and cannot be stopped anymore
                return False

            self.visited.add(normalized_url)
            return True

    async def fetch(self, client, url):
        async with client.get(url) as resp:
            assert resp.status == 200
            content_type = resp.headers.get("content-type", "")
            if "text/html" not in content_type:
                raise Exception(f"Not text/html: {content_type}")
            return await resp.text()

    async def get_html_async(self, url):
        return await self.fetch(self.session, url)

    async def crawl_page_async(self, current_url: str | None = None):
        if self.should_stop:
            return

        if not current_url:
            current_url = self.base_url

        if not (urlparse(current_url).netloc != self.base_url):
            return

        normal_url: str = normalize_url(current_url)
        is_new = await self.add_page_visit(normal_url)
        if not is_new:
            return

        async with self.semaphore:
            print(f"crawling {normal_url}")
            html = await self.get_html_async(current_url)
            if not html:
                return

            # remember Mr. Sea, do as much processing outside of lock
            page_info = extract_page_data(html, current_url)

            async with self.lock:
                self.page_data[normal_url] = page_info

            next_urls = page_info["outgoing_links"]

        tasks = [asyncio.create_task(self.crawl_page_async(next_url)) for next_url in next_urls]

        self.all_tasks.update(tasks)

        try:
            await asyncio.gather(*tasks)
        finally:
            for task in tasks:
                self.all_tasks.discard(task)

    async def crawl(self):
        await self.crawl_page_async(self.base_url)
        return self.page_data

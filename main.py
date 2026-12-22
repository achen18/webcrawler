import sys
import requests
import asyncio

from urllib3 import response
from crawl import normalize_url, extract_page_data, PageData
from async_crawler import AsyncCrawler
from json_report import write_json_report

from urllib.parse import urljoin, urlparse
from time import perf_counter

async def crawl_site_async(base_url:str,
                            max_concurrency: int,
                            max_pages: int,
                            current_url: str | None = None,
                            page_data: dict[str, PageData] | None = None,
                            visited: set[str] | None = None):
    if not page_data:
        page_data = {}
    if not visited:
        visited = set()
    crawler = AsyncCrawler(base_url,
                            get_domain_from_base(base_url),
                            page_data,
                            visited,
                            asyncio.Lock(),
                            max_concurrency,
                            max_pages)
    async with crawler:
        page_data = await crawler.crawl()
    return page_data

def get_domain_from_base(base_url):
    parsed = urlparse(base_url)
    domain_with_port = parsed.netloc
    domain_no_port = domain_with_port.split(":")[0]
    root = '.'.join(domain_no_port.split('.')[-2:])
    return root

def get_html(url):
    r = requests.get(url, headers={"User-Agent": "BootCrawler/1.0"})
    r.raise_for_status()

    if not (r.headers.get("content-type").startswith("text/html")):
        raise Exception("not text/html")
    try:
        return r.text
    except Exception as e:
        print(f"Error: {e}")

def crawl_page(base_url:str, current_url: str | None = None, page_data: dict[str, PageData] | None = None) -> dict[str, PageData]:
    # only on first run
    if not current_url:
        current_url = base_url
    if not page_data:
        page_data = {}

    # make sure current starts with base, we only want to search within original website
    if not (current_url.startswith(base_url)):
        return page_data

    # skip websites already checked
    normal_url: str = normalize_url(current_url)
    if normal_url in page_data:
        return page_data

    print(f"crawling: {normal_url}")
    html = safe_get_html(current_url)
    if html is None:
        return page_data

    # you have to give it current, not normal. extract_page_data expects full url
    page_data[normal_url] = extract_page_data(html, current_url)

    for link in page_data[normal_url]["outgoing_links"]:
        page_data = crawl_page(base_url, urljoin(base_url, link), page_data)

    return page_data

def safe_get_html(url: str) -> str | None:
    try:
        return get_html(url)
    except Exception as e:
        print(f"{e}")
        return None

async def main():
    if (len(sys.argv) != 4):
        print("wrong number of arguments provided")
        sys.exit(1)
    else:
        print(f"starting crawl of: {sys.argv[1]}")

    start = perf_counter()
    output: dict = await crawl_site_async(sys.argv[1], int(sys.argv[2]), int(sys.argv[3]))
    end = perf_counter()

    print("\nAll Done!")
    print(f"Took {round(end - start, 2)} seconds")
    # print(f"\nNum pages found: {len(output)}")
    # for key in output:
    #     print(output[key]['heading'])

    write_json_report(output)


if __name__ == "__main__":
    asyncio.run(main())

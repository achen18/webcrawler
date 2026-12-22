from urllib.parse import urljoin, urlsplit

from bs4 import BeautifulSoup, Tag

from typing import TypedDict

class PageData(TypedDict):
    url: str
    heading: str
    first_paragraph: str
    outgoing_links: list[str]
    image_urls: list[str]

def normalize_url(url: str) -> str:
    parts: tuple = urlsplit(url)

    if parts[2]!="/":
        return f"{parts[1].lower().strip("/")}/{parts[2].lower().strip("/")}"
    else:
        return f"{parts[1].lower().strip("/")}"

def get_heading_from_html(html: str) -> str:
    """gets first h1 or h2"""
    soup = BeautifulSoup(html, "html.parser")
    if (not soup.find("h1")) and (not soup.find("h2")):
        return ""
    heading: str = soup.find("h1").get_text() if soup.find("h1") else soup.find("h2").get_text()
    return heading

def get_first_paragraph_from_html(html: str) -> str:
    soup = BeautifulSoup(html, "html.parser")

    main = soup.find("main")
    p_tag = main.find("p") if isinstance(main, Tag) else None

    if not isinstance(p_tag, Tag):
        p_tag = soup.find("p")

    return p_tag.get_text(strip=True) if isinstance(p_tag, Tag) else ""

def get_urls_from_html(html: str, base_url: str) -> list[str]:
    soup = BeautifulSoup(html, "html.parser")
    urls = []
    for item in soup.find_all("a"):
        if href := item.get("href"):
            urls.append(urljoin(base_url, href))
    return urls

def get_images_from_html(html: str, base_url: str) -> list[str]:
    soup = BeautifulSoup(html, "html.parser")
    urls = []
    for image in soup.find_all("img"):
        if src := image.get("src"):
            urls.append(urljoin(base_url, src))
    return urls

def extract_page_data(html: str, page_url: str) -> PageData:
    output: PageData = {"url": page_url,
                        "heading": get_heading_from_html(html),
                        "first_paragraph": get_first_paragraph_from_html(html),
                        "outgoing_links": get_urls_from_html(html, page_url),
                        "image_urls": get_images_from_html(html, page_url),
                        }
    return output

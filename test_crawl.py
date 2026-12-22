import unittest
from crawl import normalize_url, get_heading_from_html, get_first_paragraph_from_html, get_urls_from_html, get_images_from_html, extract_page_data


class TestCrawl(unittest.TestCase):
    def test_normalize_url_strip_protocol_https(self):
        input_url = "https://www.boot.dev/blog/path"
        actual = normalize_url(input_url)
        expected = "www.boot.dev/blog/path"
        self.assertEqual(actual, expected)

    def test_normalize_url_strip_protocol_http(self):
        input_url = "http://www.boot.dev/blog/path"
        actual = normalize_url(input_url)
        expected = "www.boot.dev/blog/path"
        self.assertEqual(actual, expected)

    def test_normalize_url_strip_trailing_slash(self):
        input_url = "https://www.boot.dev/blog/path/"
        actual = normalize_url(input_url)
        expected = "www.boot.dev/blog/path"
        self.assertEqual(actual, expected)

    def test_normalize_url_lowercase_host(self):
        input_url = "HTTPS://WWW.BOOT.DEV/blog/path"
        actual = normalize_url(input_url)
        expected = "www.boot.dev/blog/path"
        self.assertEqual(actual, expected)

    def test_normalize_url_root_path(self):
        input_url = "https://www.boot.dev/"
        actual = normalize_url(input_url)
        expected = "www.boot.dev"
        self.assertEqual(actual, expected)

    def test_get_heading_from_html_basic(self):
        input_body = "<html><body><h1>Test Title</h1></body></html>"
        actual = get_heading_from_html(input_body)
        expected = "Test Title"
        self.assertEqual(actual, expected)


    def test_get_first_paragraph_from_html_main_priority(self):
        input_body = """<html><body>
            <p>Outside paragraph.</p>
            <main>
                <p>Main paragraph.</p>
            </main>
        </body></html>"""
        actual = get_first_paragraph_from_html(input_body)
        expected = "Main paragraph."
        self.assertEqual(actual, expected)

    def test_get_heading_from_html_basic(self):
            input_body = "<html><body><h1>Test Title</h1></body></html>"
            actual = get_heading_from_html(input_body)
            expected = "Test Title"
            self.assertEqual(actual, expected)

    def test_get_heading_from_html_fallback_to_h2(self):
        input_body = "<html><body><h2>Sub Heading</h2></body></html>"
        actual = get_heading_from_html(input_body)
        expected = "Sub Heading"
        self.assertEqual(actual, expected)

    def test_get_heading_from_html_h1_over_h2(self):
        input_body = "<html><body><h2>Sub Heading</h2><h1>Main Title</h1></body></html>"
        actual = get_heading_from_html(input_body)
        expected = "Main Title"
        self.assertEqual(actual, expected)

    def test_get_heading_from_html_empty(self):
        input_body = "<html><body><p>No headings here</p></body></html>"
        actual = get_heading_from_html(input_body)
        expected = ""
        self.assertEqual(actual, expected)

    def test_get_first_paragraph_from_html_no_main(self):
            input_body = "<html><body><p>First outside paragraph.</p><p>Second paragraph.</p></body></html>"
            actual = get_first_paragraph_from_html(input_body)
            expected = "First outside paragraph."
            self.assertEqual(actual, expected)

    def test_get_first_paragraph_from_html_empty_main(self):
        input_body = "<html><body><main></main><p>Fallback paragraph.</p></body></html>"
        actual = get_first_paragraph_from_html(input_body)
        expected = "Fallback paragraph."
        self.assertEqual(actual, expected)

    def test_get_first_paragraph_from_html_no_paragraph(self):
        input_body = "<html><body><h1>Only Heading</h1></body></html>"
        actual = get_first_paragraph_from_html(input_body)
        expected = ""
        self.assertEqual(actual, expected)

    def test_get_urls_from_html_absolute(self):
            input_url = "https://crawler-test.com"
            input_body = '<html><body><a href="https://crawler-test.com"><span>Boot.dev</span></a></body></html>'
            actual = get_urls_from_html(input_body, input_url)
            expected = ["https://crawler-test.com"]
            self.assertEqual(actual, expected)

    def test_get_urls_from_html_relative(self):
        input_url = "https://crawler-test.com"
        input_body = '<html><body><a href="/path/one"><span>Boot.dev</span></a></body></html>'
        actual = get_urls_from_html(input_body, input_url)
        expected = ["https://crawler-test.com/path/one"]
        self.assertEqual(actual, expected)

    def test_get_urls_from_html_both(self):
        input_url = "https://crawler-test.com"
        input_body = (
            '<html><body>'
            '<a href="/path/one">Relative</a>'
            '<a href="https://other.com/path/one">Absolute</a>'
            '</body></html>'
        )
        actual = get_urls_from_html(input_body, input_url)
        expected = [
            "https://crawler-test.com/path/one",
            "https://other.com/path/one",
        ]
        self.assertEqual(actual, expected)

    def test_get_urls_from_html_missing_href(self):
        input_url = "https://crawler-test.com"
        input_body = '<html><body><a>No href here</a><a href="/valid">Valid</a></body></html>'
        actual = get_urls_from_html(input_body, input_url)
        expected = ["https://crawler-test.com/valid"]
        self.assertEqual(actual, expected)

    def test_get_images_from_html_relative(self):
            input_url = "https://crawler-test.com"
            input_body = '<html><body><img src="/logo.png" alt="Logo"></body></html>'
            actual = get_images_from_html(input_body, input_url)
            expected = ["https://crawler-test.com/logo.png"]
            self.assertEqual(actual, expected)

    def test_get_images_from_html_absolute(self):
        input_url = "https://crawler-test.com"
        input_body = '<html><body><img src="https://crawler-test.com/logo.png" alt="Logo"></body></html>'
        actual = get_images_from_html(input_body, input_url)
        expected = ["https://crawler-test.com/logo.png"]
        self.assertEqual(actual, expected)

    def test_get_images_from_html_multiple(self):
        input_url = "https://crawler-test.com"
        input_body = (
            '<html><body>'
            '<img src="/logo.png" alt="Logo">'
            '<img src="https://cdn.example.com/banner.jpg" alt="Banner">'
            '</body></html>'
        )
        actual = get_images_from_html(input_body, input_url)
        expected = [
            "https://crawler-test.com/logo.png",
            "https://cdn.example.com/banner.jpg",
        ]
        self.assertEqual(actual, expected)

    def test_get_images_from_html_missing_src(self):
        input_url = "https://crawler-test.com"
        input_body = '<html><body><img alt="Missing src"><img src="/logo.png" alt="Logo"></body></html>'
        actual = get_images_from_html(input_body, input_url)
        expected = ["https://crawler-test.com/logo.png"]
        self.assertEqual(actual, expected)

    def test_extract_page_data_basic(self):
        input_url = "https://crawler-test.com"
        input_body = """<html><body>
            <h1>Test Title</h1>
            <p>This is the first paragraph.</p>
            <a href="/link1">Link 1</a>
            <img src="/image1.jpg" alt="Image 1">
        </body></html>"""
        actual = extract_page_data(input_body, input_url)
        expected = {
            "url": "https://crawler-test.com",
            "heading": "Test Title",
            "first_paragraph": "This is the first paragraph.",
            "outgoing_links": ["https://crawler-test.com/link1"],
            "image_urls": ["https://crawler-test.com/image1.jpg"],
        }
        self.assertEqual(actual, expected)

    def test_extract_page_data_multiple_resources(self):
            input_url = "https://crawler-test.com/blog"
            input_body = """<html><body>
                <h1>Blog Post</h1>
                <p>Intro paragraph.</p>
                <p>Second paragraph.</p>
                <a href="/about">About</a>
                <a href="https://example.com/external">External</a>
                <img src="/img/pic1.png" alt="Pic 1">
                <img src="https://cdn.example.com/pic2.jpg" alt="Pic 2">
            </body></html>"""
            actual = extract_page_data(input_body, input_url)
            expected = {
                "url": "https://crawler-test.com/blog",
                "heading": "Blog Post",
                "first_paragraph": "Intro paragraph.",
                "outgoing_links": [
                    "https://crawler-test.com/about",
                    "https://example.com/external",
                ],
                "image_urls": [
                    "https://crawler-test.com/img/pic1.png",
                    "https://cdn.example.com/pic2.jpg",
                ],
            }
            self.assertEqual(actual, expected)

    def test_extract_page_data_missing_elements(self):
        input_url = "https://crawler-test.com"
        input_body = "<html><body><div>Just a div with no heading, paragraph, links, or images.</div></body></html>"
        actual = extract_page_data(input_body, input_url)
        expected = {
            "url": "https://crawler-test.com",
            "heading": "",
            "first_paragraph": "",
            "outgoing_links": [],
            "image_urls": [],
        }
        self.assertEqual(actual, expected)

    def test_extract_page_data_main_section(self):
        input_url = "https://crawler-test.com"
        input_body = """<html><body>
            <header><p>Header text</p></header>
            <main>
                <h1>Main Heading</h1>
                <p>Main paragraph.</p>
                <a href="/docs">Docs</a>
            </main>
        </body></html>"""
        actual = extract_page_data(input_body, input_url)
        expected = {
            "url": "https://crawler-test.com",
            "heading": "Main Heading",
            "first_paragraph": "Main paragraph.",
            "outgoing_links": ["https://crawler-test.com/docs"],
            "image_urls": [],
        }
        self.assertEqual(actual, expected)

if __name__ == "__main__":
    unittest.main()

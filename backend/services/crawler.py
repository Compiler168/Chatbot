"""
Async web crawler for the University of Layyah website (ul.edu.pk).
Discovers all internal pages via BFS, extracts clean text, downloads PDFs,
and categorises content automatically.
"""
import asyncio
import logging
import os
import re
import time
from urllib.parse import urljoin, urlparse, urldefrag

import aiohttp
from bs4 import BeautifulSoup

from config import (
    UNIVERSITY_BASE_URL,
    CRAWL_MAX_PAGES,
    CRAWL_DELAY_SECONDS,
    CRAWL_TIMEOUT_SECONDS,
    PDF_DOWNLOAD_DIR,
)
from services.pdf_parser import extract_text_from_pdf, tables_to_text

logger = logging.getLogger(__name__)

# ── Category classification rules ──────────────────────────────────
_CATEGORY_RULES: list[tuple[list[str], str]] = [
    (["admission", "apply", "merit", "eligibility"], "Admissions"),
    (["fee", "challan", "dues", "payment"], "Fees"),
    (["scholarship", "financial-aid", "ehsaas"], "Scholarships"),
    (["faculty", "department", "computing", "engineering", "science",
      "management", "agriculture", "veterinary", "humanities"], "Departments"),
    (["program", "degree", "bs-", "bsc", "msc", "ms-", "phd",
      "bachelor", "master"], "Programs"),
    (["teacher", "professor", "lecturer", "staff", "dr-", "faculty-member"], "Faculty"),
    (["hostel", "accommodation", "residence"], "Facilities"),
    (["transport", "bus", "route"], "Facilities"),
    (["library", "opac", "book"], "Facilities"),
    (["medical", "health", "clinic"], "Facilities"),
    (["calendar", "schedule", "academic-calendar", "datesheet"], "Academic Calendar"),
    (["contact", "phone", "email", "address"], "Contact"),
    (["news", "announcement", "event", "notice", "tender"], "News"),
    (["policy", "regulation", "statute", "rule", "ordinance"], "Policies"),
    (["student", "alumni", "career", "placement", "service"], "Student Services"),
    (["research", "journal", "publication", "oric"], "Research"),
    (["examination", "result", "exam", "transcript"], "Examinations"),
    (["qec", "quality", "accreditation"], "Quality Assurance"),
]


def _classify_url(url: str, text: str = "") -> str:
    """Classify a page into a category based on URL path and content."""
    combined = (url + " " + text[:500]).lower()
    for keywords, category in _CATEGORY_RULES:
        if any(kw in combined for kw in keywords):
            return category
    return "General"


def _clean_html(soup: BeautifulSoup) -> str:
    """Extract clean text from a BeautifulSoup object."""
    # Remove scripts, styles, nav, footer, etc.
    for tag in soup.find_all(["script", "style", "nav", "footer", "header",
                              "noscript", "iframe", "svg"]):
        tag.decompose()

    # Try to find the main content area
    main = (
        soup.find("main")
        or soup.find("article")
        or soup.find("div", {"id": re.compile(r"content|main", re.I)})
        or soup.find("div", {"class": re.compile(r"content|main|entry|post", re.I)})
        or soup.find("body")
    )

    if not main:
        return ""

    text = main.get_text(separator="\n", strip=True)
    # Collapse blank lines
    text = re.sub(r"\n{3,}", "\n\n", text)
    text = re.sub(r" {2,}", " ", text)
    return text.strip()


def _extract_title(soup: BeautifulSoup, url: str) -> str:
    """Extract a meaningful page title."""
    # <h1> is best
    h1 = soup.find("h1")
    if h1 and h1.get_text(strip=True):
        return h1.get_text(strip=True)[:200]
    # <title> tag
    title_tag = soup.find("title")
    if title_tag and title_tag.get_text(strip=True):
        raw = title_tag.get_text(strip=True)
        # Remove common suffixes like " - University of Layyah"
        raw = re.split(r"\s*[\|\-–—]\s*University", raw, flags=re.I)[0]
        return raw.strip()[:200]
    # Fall back to URL path
    path = urlparse(url).path.strip("/").replace("-", " ").replace("/", " — ")
    return path.title()[:200] if path else "University of Layyah"


class WebCrawler:
    """Async BFS crawler for ul.edu.pk."""

    def __init__(self):
        self.visited: set[str] = set()
        self.results: list[dict] = []
        self.pdf_results: list[dict] = []
        self.base_domain = urlparse(UNIVERSITY_BASE_URL).netloc
        self._pdf_dir = PDF_DOWNLOAD_DIR

    async def crawl(self, progress_callback=None) -> dict:
        """
        Crawl the entire university website.

        Returns dict with:
          - pages: list of {url, title, content, category, source_type}
          - pdf_pages: list of same shape extracted from PDFs
          - stats: {pages_crawled, pdfs_found, errors}
        """
        os.makedirs(self._pdf_dir, exist_ok=True)
        self.visited.clear()
        self.results.clear()
        self.pdf_results.clear()

        queue: list[str] = [UNIVERSITY_BASE_URL, UNIVERSITY_BASE_URL + "/"]
        # Try to discover sitemap URLs
        sitemap_urls = await self._parse_sitemap(UNIVERSITY_BASE_URL + "/sitemap.xml")
        queue.extend(sitemap_urls)

        errors = 0
        pdfs_found = 0
        connector = aiohttp.TCPConnector(limit=5, ssl=False)
        timeout = aiohttp.ClientTimeout(total=CRAWL_TIMEOUT_SECONDS)

        async with aiohttp.ClientSession(connector=connector, timeout=timeout) as session:
            while queue and len(self.visited) < CRAWL_MAX_PAGES:
                url = queue.pop(0)
                url = urldefrag(url)[0]  # remove fragment

                if url in self.visited:
                    continue
                if not self._is_valid_url(url):
                    continue

                self.visited.add(url)

                try:
                    # Rate limiting
                    await asyncio.sleep(CRAWL_DELAY_SECONDS)

                    # Check if it's a PDF
                    if url.lower().endswith(".pdf"):
                        pdf_result = await self._download_and_parse_pdf(session, url)
                        if pdf_result:
                            self.pdf_results.append(pdf_result)
                            pdfs_found += 1
                        continue

                    # Fetch HTML page
                    async with session.get(url, allow_redirects=True) as resp:
                        if resp.status != 200:
                            logger.debug(f"HTTP {resp.status}: {url}")
                            errors += 1
                            continue

                        content_type = resp.headers.get("Content-Type", "")
                        if "text/html" not in content_type:
                            continue

                        html = await resp.text(errors="replace")

                    soup = BeautifulSoup(html, "lxml")
                    text = _clean_html(soup)
                    title = _extract_title(soup, url)

                    if len(text) < 50:
                        # Skip near-empty pages
                        continue

                    category = _classify_url(url, text)

                    self.results.append({
                        "url": url,
                        "title": title,
                        "content": text,
                        "category": category,
                        "source_type": "html",
                    })

                    # Discover new links
                    new_links = self._extract_links(soup, url)
                    for link in new_links:
                        if link not in self.visited:
                            queue.append(link)

                    if progress_callback:
                        progress_callback(len(self.visited), len(queue))

                    logger.info(
                        f"[{len(self.visited)}/{CRAWL_MAX_PAGES}] "
                        f"Crawled: {title[:60]} ({category})"
                    )

                except asyncio.TimeoutError:
                    logger.warning(f"Timeout: {url}")
                    errors += 1
                except Exception as e:
                    logger.warning(f"Error crawling {url}: {e}")
                    errors += 1

        stats = {
            "pages_crawled": len(self.results),
            "pdfs_found": pdfs_found,
            "total_visited": len(self.visited),
            "errors": errors,
        }
        logger.info(f"Crawl complete: {stats}")

        return {
            "pages": self.results,
            "pdf_pages": self.pdf_results,
            "stats": stats,
        }

    async def _parse_sitemap(self, sitemap_url: str) -> list[str]:
        """Try to parse sitemap.xml for additional URLs."""
        urls = []
        try:
            connector = aiohttp.TCPConnector(ssl=False)
            timeout = aiohttp.ClientTimeout(total=15)
            async with aiohttp.ClientSession(connector=connector, timeout=timeout) as session:
                async with session.get(sitemap_url, allow_redirects=True) as resp:
                    if resp.status == 200:
                        text = await resp.text(errors="replace")
                        soup = BeautifulSoup(text, "lxml")
                        for loc in soup.find_all("loc"):
                            u = loc.get_text(strip=True)
                            if u and self._is_valid_url(u):
                                urls.append(u)
                        logger.info(f"Sitemap: found {len(urls)} URLs")
        except Exception as e:
            logger.debug(f"No sitemap: {e}")
        return urls

    async def _download_and_parse_pdf(
        self, session: aiohttp.ClientSession, url: str
    ) -> dict | None:
        """Download a PDF and extract text from it."""
        try:
            async with session.get(url, allow_redirects=True) as resp:
                if resp.status != 200:
                    return None
                pdf_bytes = await resp.read()

            # Save to disk
            filename = re.sub(r'[^\w\-.]', '_', urlparse(url).path.split("/")[-1])
            if not filename.endswith(".pdf"):
                filename += ".pdf"
            filepath = os.path.join(self._pdf_dir, filename)
            with open(filepath, "wb") as f:
                f.write(pdf_bytes)

            # Parse
            result = extract_text_from_pdf(filepath)
            if not result["text"] or len(result["text"]) < 30:
                return None

            title = result["title"] or filename.replace("_", " ").replace(".pdf", "")
            content = result["text"]
            # Append table data if any
            if result["tables"]:
                content += "\n\n" + tables_to_text(result["tables"])

            category = _classify_url(url, content)

            logger.info(f"PDF parsed: {title[:60]} ({result['pages']} pages)")

            return {
                "url": url,
                "title": title,
                "content": content,
                "category": category,
                "source_type": "pdf",
            }

        except Exception as e:
            logger.warning(f"PDF download/parse error {url}: {e}")
            return None

    def _extract_links(self, soup: BeautifulSoup, base_url: str) -> list[str]:
        """Extract all valid internal links from a page."""
        links = []
        for tag in soup.find_all("a", href=True):
            href = tag["href"].strip()
            if not href or href.startswith(("#", "mailto:", "tel:", "javascript:")):
                continue
            absolute = urljoin(base_url, href)
            absolute = urldefrag(absolute)[0]
            if self._is_valid_url(absolute):
                links.append(absolute)
        return links

    def _is_valid_url(self, url: str) -> bool:
        """Check if URL belongs to the university domain."""
        parsed = urlparse(url)
        if parsed.scheme not in ("http", "https"):
            return False
        # Must be same domain or subdomain
        if not (parsed.netloc == self.base_domain or
                parsed.netloc.endswith("." + self.base_domain)):
            return False
        # Skip binary/media files (except PDFs)
        skip_ext = (".jpg", ".jpeg", ".png", ".gif", ".svg", ".webp",
                     ".mp4", ".mp3", ".zip", ".rar", ".docx", ".xlsx",
                     ".pptx", ".css", ".js", ".ico", ".woff", ".woff2",
                     ".ttf", ".eot")
        path_lower = parsed.path.lower()
        if any(path_lower.endswith(ext) for ext in skip_ext):
            return False
        return True

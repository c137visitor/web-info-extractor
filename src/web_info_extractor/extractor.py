"""网页下载与信息提取。"""

from dataclasses import dataclass
from urllib.parse import urljoin, urlsplit

import requests
from bs4 import BeautifulSoup


@dataclass
class PageInfo:
    """网页标题和按首次出现顺序排列的链接。"""

    title: str
    links: list[str]

    @property
    def link_count(self) -> int:
        return len(self.links)


def _resolve_link(base_url: str, href: str) -> str | None:
    """补全相对地址，忽略空值、页内跳转和无效的网络地址。"""
    href = href.strip()
    if not href or href.startswith("#"):
        return None

    try:
        target = urlsplit(href)
        if (target.scheme or href.startswith("//")) and not target.netloc:
            return None
        url = urljoin(base_url, href)
        parts = urlsplit(url)
        if parts.scheme not in ("http", "https") or not parts.hostname:
            return None
        if any(char.isspace() for char in parts.netloc):
            return None
        # 读取 port 时，非法端口号会引发 ValueError。
        _ = parts.port
    except ValueError:
        return None
    return url


def parse_html(html: str | bytes, base_url: str) -> PageInfo:
    """只解析传入的 HTML，无须访问网络。"""
    soup = BeautifulSoup(html, "html.parser")
    title = soup.title.get_text(strip=True) if soup.title else ""
    base = soup.find("base", href=True)
    if base:
        base_url = _resolve_link(base_url, str(base["href"])) or base_url

    # 先补全地址再去重，让相对和绝对写法相同的链接只保留一次。
    links: dict[str, None] = {}
    for anchor in soup.find_all("a", href=True):
        url = _resolve_link(base_url, str(anchor["href"]))
        if url:
            links[url] = None
    return PageInfo(title, list(links))


class WebInfoExtractor:
    """获取网页并提取信息。超时或 HTTP 错误由调用方处理。"""

    def __init__(self, timeout: float = 10.0) -> None:
        self.timeout = timeout

    def extract(self, url: str) -> PageInfo:
        """使用重定向后的实际网址作为相对链接的解析基准。"""
        response = requests.get(url, timeout=self.timeout)
        response.raise_for_status()
        # 未明确指定字符集时，保留原始字节，让解析器读取 HTML 的编码声明。
        content_type = response.headers.get("Content-Type", "").lower()
        html = response.text if "charset=" in content_type else response.content
        return parse_html(html, response.url)

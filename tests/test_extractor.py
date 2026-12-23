"""使用本地 HTML 样例验证网页信息提取功能。"""

from web_info_extractor.extractor import parse_html


def test_example_page() -> None:
    """相对链接应补全，重复链接只保留首次出现的位置。"""
    html = """
    <html>
      <head><title>Example Page</title></head>
      <body>
        <a href="/docs">Documentation</a>
        <a href="https://example.com/about">About</a>
        <a href="/docs">Documentation</a>
      </body>
    </html>
    """
    page = parse_html(html, "https://example.com/")

    assert page.title == "Example Page"
    assert page.links == [
        "https://example.com/docs",
        "https://example.com/about",
    ]
    assert page.link_count == 2


def test_missing_title_and_no_valid_links() -> None:
    """没有标题且只有无效链接时，应返回空结果。"""
    html = """
    <a>没有 href</a>
    <a href="  ">空地址</a>
    <a href="#intro">页内跳转</a>
    <a href="mailto:info@example.com">邮件</a>
    <a href="ftp://example.com/file">文件下载</a>
    """
    page = parse_html(html, "https://example.com/")

    assert page.title == ""
    assert page.links == []
    assert page.link_count == 0


def test_invalid_links_do_not_hide_valid_links() -> None:
    """错误的域名、端口和括号不应中断后续链接的解析。"""
    html = """
    <a href="https://bad host/path">域名含空格</a>
    <a href="https://example.com:99999/">端口越界</a>
    <a href="https://[broken/">括号不匹配</a>
    <a href="http://example.com/ok">有效链接</a>
    """
    page = parse_html(html, "https://example.com/")
    assert page.links == ["http://example.com/ok"]


def test_base_url_and_duplicate_absolute_link() -> None:
    """优先使用页面声明的基准地址，并在补全网址后去重。"""
    html = """
    <base href="/course/">
    <a href="lesson">课程</a>
    <a href="//cdn.example.com/logo">图标</a>
    <a href="https://example.com/course/lesson">同一课程</a>
    """
    page = parse_html(html, "https://example.com/home/")
    assert page.links == [
        "https://example.com/course/lesson",
        "https://cdn.example.com/logo",
    ]

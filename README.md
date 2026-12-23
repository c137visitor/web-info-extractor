# web-info-extractor

输入网页地址，提取 HTML 标题和 HTTP、HTTPS 链接。程序先补全相对地址，再按首次出现的顺序去重。没有标题时返回空字符串，没有有效链接时数量为 0。程序只解析服务器返回的 HTML，不执行 JavaScript。

## 从源码运行

在仓库根目录使用 uv 和 Python 3.13 或更高版本执行以下命令。

```console
uv sync --locked
uv run web-info-extractor https://www.iana.org/help/example-domains
```

省略网址时程序会提示输入。请求失败时，程序将错误信息写入标准错误流，并以状态码 1 退出。

## 在 Python 中离线解析

安装软件包后，可以直接向 `parse_html` 传入 HTML 和基准网址。以下示例不访问网络。

```python
from web_info_extractor.extractor import parse_html

html = """
<title>Example Page</title>
<a href="/docs">文档</a>
<a href="https://example.com/about">关于</a>
<a href="/docs">同一篇文档</a>
"""
page = parse_html(html, "https://example.com/")
print(page.title, page.link_count)
print(page.links)
```

预期输出如下。

```text
Example Page 2
['https://example.com/docs', 'https://example.com/about']
```

## 测试与构建

在仓库根目录运行离线测试、代码检查和打包命令。构建生成的 Wheel 和源码包位于 `dist/`。

```console
uv run pytest -q
uv run ruff check .
uv run ruff format --check .
uv build
```

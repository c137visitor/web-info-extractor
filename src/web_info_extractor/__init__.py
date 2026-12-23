"""网页信息提取工具的命令行入口。"""

import argparse
import sys

import requests

from .extractor import WebInfoExtractor


def main() -> int:
    """从命令行参数或交互输入读取网址，返回程序退出码。"""
    parser = argparse.ArgumentParser(description="提取网页标题和去重后的 HTTP(S) 链接")
    parser.add_argument("url", nargs="?", help="网页地址，例如 https://example.com/")
    args = parser.parse_args()
    url = (args.url or input("请输入网页 URL：")).strip()

    try:
        page = WebInfoExtractor().extract(url)
    except requests.RequestException as exc:
        print(f"网页请求失败：{exc}", file=sys.stderr)
        return 1

    print(f"Title: {page.title}")
    print(f"Links: {page.link_count}")
    for link in page.links:
        print(f"- {link}")
    return 0

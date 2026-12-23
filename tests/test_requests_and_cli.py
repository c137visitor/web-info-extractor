"""模拟网络请求，检查提取流程和命令行行为。"""

import sys
from unittest.mock import Mock

import pytest
import requests

from web_info_extractor import main
from web_info_extractor.extractor import WebInfoExtractor

URL = "https://example.com/"


@pytest.fixture
def mock_get(monkeypatch: pytest.MonkeyPatch) -> Mock:
    """替换 requests.get，测试结束后由 pytest 自动恢复。"""
    get = Mock()
    monkeypatch.setattr(requests, "get", get)
    return get


def test_redirect_and_timeout_setting(mock_get: Mock) -> None:
    """相对地址应基于跳转后的 URL，并传入指定的超时时间。"""
    response = mock_get.return_value
    response.url = "https://example.org/news/index.html"
    response.headers = {"Content-Type": "text/html; charset=utf-8"}
    response.text = '<title>新闻</title><a href="today">今日</a>'

    page = WebInfoExtractor(timeout=2.5).extract(URL)

    mock_get.assert_called_once_with(URL, timeout=2.5)
    assert page.title == "新闻"
    assert page.links == ["https://example.org/news/today"]


def test_http_error(mock_get: Mock) -> None:
    """服务器返回 404 时，不把错误页当成正常网页。"""
    response = requests.Response()
    response.status_code = 404
    response.url = URL
    mock_get.return_value = response

    with pytest.raises(requests.HTTPError, match="404"):
        WebInfoExtractor().extract(URL)


def test_cli_output(
    mock_get: Mock, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    """检查命令行参数、默认超时及终端输出。"""
    monkeypatch.setattr(sys, "argv", ["web-info-extractor", URL])
    response = mock_get.return_value
    response.url = URL
    response.headers = {}
    response.content = b'<title>Docs</title><a href="/guide">Guide</a>'

    assert main() == 0
    mock_get.assert_called_once_with(URL, timeout=10.0)
    output = capsys.readouterr()
    assert output.out == "Title: Docs\nLinks: 1\n- https://example.com/guide\n"
    assert output.err == ""


def test_interactive_timeout(
    mock_get: Mock, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    """交互输入时模拟请求超时，验证错误信息和退出码。"""
    monkeypatch.setattr(sys, "argv", ["web-info-extractor"])
    monkeypatch.setattr("builtins.input", lambda prompt: f" {URL} ")
    mock_get.side_effect = requests.Timeout("连接超时")

    assert main() == 1
    mock_get.assert_called_once_with(URL, timeout=10.0)
    output = capsys.readouterr()
    assert output.out == ""
    assert output.err == "网页请求失败：连接超时\n"

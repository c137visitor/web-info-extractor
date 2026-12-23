# AGENTS.md

## 1. 项目目标

本项目是一个基于 Python 的网页信息提取工具。

用户输入网页 URL，程序获取网页内容并提取相关信息。

主要功能包括：

- 获取网页标题。
- 提取网页中的 HTTP 和 HTTPS 超链接。
- 将相对链接转换为绝对链接。
- 按首次出现的顺序对链接去重。
- 统计有效链接数量。
- 处理网络请求失败和超时等异常情况。

## 2. 开发工具

- Python 3.13 及以上版本。
- 使用 uv 管理项目环境和依赖。
- 使用 requests 发送 HTTP 请求。
- 使用 beautifulsoup4 解析 HTML。
- 使用 Git 进行版本管理。
- 使用 Codex 辅助开发。

## 3. 项目结构与编码规范

| 文件 | 职责 |
|---|---|
| `src/web_info_extractor/__init__.py` | `main()` 处理命令行参数、交互输入、输出和退出码。 |
| `src/web_info_extractor/extractor.py` | `WebInfoExtractor.extract()` 请求网页，`parse_html()` 解析 HTML，`PageInfo` 保存结果。 |
| `tests/test_extractor.py` | 使用本地 HTML 片段测试标题、链接补全、过滤与去重。 |
| `tests/test_requests_and_cli.py` | 模拟 HTTP 响应和异常，检查超时参数、命令行输出和退出码。 |
| `pyproject.toml`、`uv.lock` | 声明依赖、命令行入口及 Ruff 规则，锁定依赖版本。 |
| `.pre-commit-config.yaml` | 定义提交前执行的 Ruff 检查。 |

- 保持网络请求与解析分离。`parse_html()` 只处理传入的 HTML 和基准网址，不访问网络。
- 先将相对链接补全，再按绝对 URL 首次出现的顺序去重。
- 遵循 PEP 8 编码规范。
- 使用清晰的变量名、函数名和类名。
- 为主要函数添加类型注解和必要的文档字符串。
- 核心业务代码尽量控制在 100 行左右，原则上不超过 150 行。

## 4. Coding Agent 开发要求

- 开发前阅读本文件并理解项目需求。
- 使用 uv 管理依赖，避免直接使用 pip 安装项目依赖。
- 不随意引入与项目功能无关的第三方库。
- 不修改与当前任务无关的文件。
- 网络请求必须设置合理的超时时间。
- 优先选择简单、清晰、易于维护的实现方式。
- 修改代码后进行必要的功能验证。
- 未经开发者明确要求，不自动执行 Git 提交和推送。

## 5. 恢复环境与运行程序

以下命令均在仓库根目录执行。首次使用时按锁文件恢复环境，并为当前克隆安装 Git 钩子。

```powershell
uv sync --locked
uv run pre-commit install
```

运行示例需要联网。省略网址时，程序会提示输入。

```powershell
uv run web-info-extractor https://www.iana.org/help/example-domains
```

## 6. 离线测试与覆盖率

修改功能后，用 pytest 检查行为，再用 pytest-cov 找出遗漏的语句和分支。

```powershell
uv run pytest -v
uv run pytest --cov=web_info_extractor --cov-branch --cov-report=term-missing
```

- 用本地 HTML 片段测试解析逻辑。涉及网络请求时用 pytest 的 `monkeypatch` 和 Mock 替换 `requests.get`，不得依赖真实网站。
- 正常场景断言标题、链接顺序和数量。异常场景检查异常类型、错误输出或退出码。
- 所有用例应通过，业务代码的语句覆盖率须达到 100%，分支覆盖率至少为 50%。
- `Cover` 列合并统计语句与分支。如需分别核对，执行 `uv run coverage json -o coverage.json`，查看 `totals` 下的 `covered_lines`、`num_statements`、`covered_branches` 和 `num_branches`。
- 对未覆盖分支记录文件、行号和原因。不得通过排除业务代码或添加无效断言提高覆盖率。

## 7. 提交前检查

Ruff 的目标行长度为 88，启用 `E4`、`E7`、`E9` 和 `F` 规则。提交前执行以下检查。

```powershell
uv run ruff check .
uv run ruff format --check .
uv run pre-commit run --all-files
```

提交时两个钩子只检查暂存的 Python 文件。仅修改文档时可能显示 `Skipped`，仍应确认全量检查通过。若检查失败，修复问题后复查差异并重新运行检查，不要绕过钩子。

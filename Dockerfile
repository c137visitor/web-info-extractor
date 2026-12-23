FROM python:3.13-slim

WORKDIR /app
ENV UV_PYTHON_DOWNLOADS=never \
    UV_NO_CACHE=1

RUN python -m pip install --no-cache-dir uv==0.14.0
COPY pyproject.toml uv.lock ./
RUN uv sync --locked --group dev --no-install-project

COPY README.md ./
COPY src/ src/
COPY tests/ tests/
RUN uv sync --locked --group dev --no-editable

CMD ["uv", "run", "--no-sync", "pytest", "-q"]

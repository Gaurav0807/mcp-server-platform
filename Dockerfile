FROM python:3.12-slim

WORKDIR /app

RUN pip install --no-cache-dir uv

COPY pyproject.toml uv.lock README.md ./
RUN uv sync --frozen --no-dev --no-install-project

COPY src ./src
RUN uv sync --frozen --no-dev

RUN useradd --create-home appuser
USER appuser

ENV DATAUTILITY_MCP_HOST=0.0.0.0
EXPOSE 8001

CMD ["/app/.venv/bin/python", "-m", "datautility.mcp"]

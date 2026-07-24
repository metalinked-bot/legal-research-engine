# Build the MCP server image from the monorepo root.
#   docker build -f apps/mcp-server/Dockerfile -t legal-mcp .
FROM python:3.12-slim

COPY --from=ghcr.io/astral-sh/uv:latest /uv /uvx /bin/

ENV UV_COMPILE_BYTECODE=1 \
    UV_LINK_MODE=copy \
    PYTHONUNBUFFERED=1

WORKDIR /app

COPY pyproject.toml README.md ./
COPY packages ./packages
COPY connectors ./connectors
COPY pipelines ./pipelines
COPY apps/api ./apps/api
COPY apps/mcp-server ./apps/mcp-server

RUN uv sync --all-packages --no-dev

EXPOSE 8010

CMD ["uv", "run", "python", "-m", "legal_mcp.server"]

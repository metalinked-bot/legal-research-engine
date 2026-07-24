# Build the API (and worker) image from the monorepo root.
#   docker build -f apps/api/Dockerfile -t legal-api .
FROM python:3.12-slim

# uv for fast, workspace-aware installs.
COPY --from=ghcr.io/astral-sh/uv:latest /uv /uvx /bin/

ENV UV_COMPILE_BYTECODE=1 \
    UV_LINK_MODE=copy \
    PYTHONUNBUFFERED=1

WORKDIR /app

# Copy the whole workspace (needed because packages are path/workspace deps).
COPY pyproject.toml README.md ./
COPY packages ./packages
COPY connectors ./connectors
COPY pipelines ./pipelines
COPY apps/api ./apps/api
COPY apps/mcp-server ./apps/mcp-server

# Install all workspace members.
RUN uv sync --all-packages --no-dev

EXPOSE 8000

CMD ["uv", "run", "uvicorn", "legal_api.main:app", "--host", "0.0.0.0", "--port", "8000"]

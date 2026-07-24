"""MCP server configuration."""

from __future__ import annotations

from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class McpSettings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    mcp_transport: str = "stdio"  # stdio | sse
    mcp_max_results: int = 25
    mcp_internal_api_url: str = "http://localhost:8000"
    # PACER retrieval is never performed without explicit approval (spec section 10).
    pacer_enabled: bool = False
    legal_disclaimer: str = (
        "This is a research tool, not legal advice. Verify all authorities independently."
    )


@lru_cache(maxsize=1)
def get_settings() -> McpSettings:
    return McpSettings()

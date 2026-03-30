from __future__ import annotations

import os
from pathlib import Path
from typing import Any, Literal

import yaml
from dotenv import load_dotenv
from pydantic import BaseModel, Field
from pydantic_settings import BaseSettings, SettingsConfigDict

from agentdesk.exceptions import ConfigurationError

load_dotenv()


def _deep_merge(base: dict[str, Any], override: dict[str, Any]) -> dict[str, Any]:
    result = dict(base)
    for key, value in override.items():
        if key in result and isinstance(result[key], dict) and isinstance(value, dict):
            result[key] = _deep_merge(result[key], value)
        else:
            result[key] = value
    return result


def _load_yaml(path: Path) -> dict[str, Any]:
    if not path.is_file():
        raise ConfigurationError(f"Config file not found: {path}")
    data = yaml.safe_load(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise ConfigurationError(f"Invalid yaml mapping: {path}")
    return data


class LLMConfig(BaseModel):
    provider: Literal["openai", "anthropic", "ollama"] = "openai"
    model: str = "gpt-4o-mini"
    temperature: float = 0.0
    max_tokens: int = 1200
    timeout_seconds: float = 120.0
    base_url: str | None = None


class RedisConfig(BaseModel):
    url: str = "redis://localhost:6379/0"


class APIConfig(BaseModel):
    host: str = "0.0.0.0"
    port: int = 8000
    cors_origins: list[str] = Field(default_factory=lambda: ["http://localhost:8501"])
    rate_limit_per_minute: int = 120


class HITLConfig(BaseModel):
    payment_threshold: float = 500.0
    complaint_always_approval: bool = True


class ToolsConfig(BaseModel):
    calendar_backend: Literal["memory"] = "memory"
    tavily_max_results: int = 5
    stripe_currency: str = "usd"


class ObservabilityConfig(BaseModel):
    provider: Literal["langfuse", "langsmith"] = "langfuse"
    enabled: bool = False
    host: str = "http://localhost:3000"
    project_name: str = "agentdesk"


class AgentDeskSettings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="AGENTDESK_", env_nested_delimiter="__", env_file=".env", extra="ignore")

    profile: str = "default"
    llm: LLMConfig = Field(default_factory=LLMConfig)
    redis: RedisConfig = Field(default_factory=RedisConfig)
    api: APIConfig = Field(default_factory=APIConfig)
    hitl: HITLConfig = Field(default_factory=HITLConfig)
    tools: ToolsConfig = Field(default_factory=ToolsConfig)
    observability: ObservabilityConfig = Field(default_factory=ObservabilityConfig)


def _project_root() -> Path:
    return Path(__file__).resolve().parents[2]


def load_settings(profile: str | None = None, config_dir: Path | None = None) -> AgentDeskSettings:
    root = _project_root()
    cfg_dir = config_dir or root / "configs"
    prof = profile or os.environ.get("AGENTDESK_CONFIG_PROFILE", "default")
    merged = _load_yaml(cfg_dir / "default.yaml")
    if prof != "default":
        overlay = cfg_dir / f"{prof}.yaml"
        if overlay.is_file():
            merged = _deep_merge(merged, _load_yaml(overlay))
    merged["profile"] = prof
    try:
        # construct then overlay env vars through BaseSettings
        return AgentDeskSettings(**merged)
    except Exception as exc:
        raise ConfigurationError(f"Invalid settings: {exc}") from exc


_settings: AgentDeskSettings | None = None


def get_settings() -> AgentDeskSettings:
    global _settings
    if _settings is None:
        _settings = load_settings()
    return _settings


def reset_settings_cache() -> None:
    global _settings
    _settings = None

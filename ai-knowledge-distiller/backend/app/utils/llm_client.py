"""OpenAI-compatible LLM client with config-driven provider selection."""
import os
import re
from pathlib import Path

import yaml
from openai import OpenAI


def _load_config() -> dict:
    config_path = Path(__file__).parent.parent.parent / "config" / "models.yaml"
    with open(config_path, "r", encoding="utf-8") as f:
        raw = f.read()

    # Expand env vars: ${VAR_NAME} → os.environ value
    def _expand(m: re.Match) -> str:
        var = m.group(1)
        return os.environ.get(var, "")

    expanded = re.sub(r"\$\{(\w+)\}", _expand, raw)
    return yaml.safe_load(expanded)


_config = _load_config()


def get_providers() -> dict:
    """Return all configured providers."""
    return _config.get("providers", {})


def get_default() -> dict:
    """Return default provider/model pair."""
    return _config.get("default", {"provider": "deepseek", "model": "deepseek-chat"})


def get_chunking_config() -> dict:
    """Return chunking configuration."""
    return _config.get("chunking", {"chunk_size": 2000, "chunk_overlap": 200, "max_chunks": 500})


def get_client(provider_name: str | None = None, model_name: str | None = None) -> tuple[OpenAI, str]:
    """Get an OpenAI-compatible client for the given provider and model.

    Returns (client, model_id).
    If not specified, uses defaults from config.
    """
    providers = get_providers()

    if not provider_name:
        provider_name = get_default()["provider"]
    if not model_name:
        model_name = get_default()["model"]

    if provider_name not in providers:
        available = list(providers.keys())
        raise ValueError(f"Unknown provider '{provider_name}'. Available: {available}")

    provider = providers[provider_name]
    base_url = provider["base_url"]
    api_key = provider["api_key"]

    client = OpenAI(base_url=base_url, api_key=api_key)
    return client, model_name

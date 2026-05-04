"""Application settings loaded from environment and optional `.env` file."""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv


DEFAULT_MODEL = "gpt-4o-mini"
DEFAULT_TEMPERATURE = 0.7
DEFAULT_MAX_TOKENS = 4096

DEFAULT_SYSTEM_PROMPT = (
    "You are a helpful assistant. Answer clearly and concisely unless the user asks for detail."
)


@dataclass(frozen=True)
class Settings:
    openai_api_key: str
    model: str
    temperature: float
    max_tokens: int
    system_prompt: str


def load_settings(env_file: Path | None = None) -> Settings:
    """Load `.env` from cwd or given path, then build settings from the environment."""

    load_dotenv(dotenv_path=env_file if env_file is not None else ".env")

    api_key = (os.getenv("OPENAI_API_KEY") or "").strip()
    if not api_key:
        raise ValueError(
            "OPENAI_API_KEY is missing. Set it in `.env` or in the environment (see `.env.example`).",
        )

    model = (os.getenv("MODEL") or DEFAULT_MODEL).strip()
    temperature_raw = os.getenv("TEMPERATURE")
    temperature = DEFAULT_TEMPERATURE if temperature_raw is None else float(temperature_raw)
    max_tokens_raw = os.getenv("MAX_TOKENS")
    max_tokens = DEFAULT_MAX_TOKENS if max_tokens_raw is None else int(max_tokens_raw)
    system_prompt = (os.getenv("SYSTEM_PROMPT") or DEFAULT_SYSTEM_PROMPT).strip()

    return Settings(
        openai_api_key=api_key,
        model=model,
        temperature=temperature,
        max_tokens=max_tokens,
        system_prompt=system_prompt,
    )

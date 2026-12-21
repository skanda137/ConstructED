"""Shared, public model configuration. No credential is stored in these settings."""
import json
import os
from dataclasses import asdict, dataclass
from pathlib import Path

PROFILE_PATH = Path(__file__).resolve().parent.parent / "config/model_profiles.json"


@dataclass(frozen=True)
class ModelSettings:
    profile: str
    service: str
    provider: str
    base_url: str | None
    model: str
    temperature: float
    top_p: float
    max_output_tokens: int
    timeout_seconds: int
    max_retries: int = 0
    enable_thinking: bool | None = None

    def public_metadata(self):
        return asdict(self)


def profiles():
    return json.loads(PROFILE_PATH.read_text(encoding="utf-8"))


def runtime_settings() -> ModelSettings:
    config = profiles()
    name = os.environ.get("LLM_PROFILE")
    if not name:
        endpoint = os.environ.get("LLM_BASE_URL", "").rstrip("/")
        name = next((key for key, value in config["profiles"].items()
                     if value["base_url"] == endpoint), None)
        if not name:
            name = "custom" if any(os.environ.get(key) for key in
                    ("LLM_PROVIDER", "LLM_MODEL", "LLM_BASE_URL")) else config["shipping_profile"]
    if name == "custom":
        provider = os.environ.get("LLM_PROVIDER", "anthropic")
        return ModelSettings(
            profile="custom", service="Custom provider", provider=provider,
            base_url=os.environ.get("LLM_BASE_URL"),
            model=os.environ.get("LLM_MODEL", "claude-sonnet-4-5" if provider == "anthropic" else "gpt-4o-mini"),
            temperature=0.2, top_p=1.0, max_output_tokens=4096,
            timeout_seconds=90, max_retries=0,
        )
    if name not in config["profiles"]:
        raise ValueError("Unknown model profile. Choose a profile from config/model_profiles.json.")
    value = config["profiles"][name]
    for environment_key, setting in (("LLM_PROVIDER", "provider"), ("LLM_MODEL", "model"), ("LLM_BASE_URL", "base_url")):
        override = os.environ.get(environment_key)
        if override and override.rstrip("/") != str(value[setting]).rstrip("/"):
            raise ValueError(f"{environment_key} conflicts with the locked {name} profile. Restart with run-local.ps1.")
    return ModelSettings(profile=name, **value)


def api_key(settings: ModelSettings) -> str:
    # Keep credentials separate from serializable settings and checkpoint manifests.
    key = os.environ.get("LLM_API_KEY")
    if not key and settings.profile in ("nvidia", "groq"):
        key = os.environ.get("NVIDIA_API_KEY" if settings.profile == "nvidia" else "GROQ_API_KEY")
    if not key:
        raise RuntimeError("Configure the selected provider's API key in the server environment.")
    return key

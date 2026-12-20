"""Configuration management for the service."""

import os
from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class Settings:
    """Immutable service configuration."""

    table_name: str


def load_settings() -> Settings:
    """Load settings from the environment Pulumi sets on the function."""
    return Settings(table_name=os.environ.get("TABLE_NAME", ""))

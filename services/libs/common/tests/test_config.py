import dataclasses

import pytest
from common.config import Settings, load_settings


def test_settings_is_immutable():
    settings = Settings(table_name="t")

    with pytest.raises(dataclasses.FrozenInstanceError):
        settings.table_name = "other"  # ty: ignore[invalid-assignment]  # pyright: ignore[reportAttributeAccessIssue]


def test_load_settings_reads_table_name(monkeypatch):
    monkeypatch.setenv("TABLE_NAME", "fairbuddy-dev-123")

    assert load_settings().table_name == "fairbuddy-dev-123"


def test_load_settings_defaults_to_empty_table_name(monkeypatch):
    monkeypatch.delenv("TABLE_NAME", raising=False)

    assert load_settings().table_name == ""

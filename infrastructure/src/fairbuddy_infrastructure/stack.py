"""Wires the parts of a FairBuddy stack together."""

import pulumi

from .api import create_api
from .auth import create_auth
from .config import Settings
from .database import create_table


def build(settings: Settings) -> dict[str, pulumi.Input[str]]:
    """Create all resources and return the stack outputs (non-secret; the frontend build needs them)."""
    table = create_table(f"fairbuddy-{settings.stack}", protect=settings.protect)
    auth = create_auth(settings)
    api = create_api(settings, table, auth)
    return {
        "table_name": table.name,
        "api_url": api.stage.invoke_url,
        "user_pool_id": auth.pool.id,
        "user_pool_client_id": auth.client.id,
        "login_url": auth.login_url,
    }

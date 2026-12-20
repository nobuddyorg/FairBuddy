"""The pulumi entrypoint. All infrastructure components are imported and used here."""

import pulumi
from api import api_url
from cognito import client, login_url, pool
from dynamodb import table_name

pulumi.export("table_name", table_name)
pulumi.export("api_url", api_url)
pulumi.export("user_pool_id", pool.id)
pulumi.export("user_pool_client_id", client.id)
pulumi.export("login_url", login_url)

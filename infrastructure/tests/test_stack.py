import asyncio
import json

import pulumi
import pytest
from fairbuddy_infrastructure.api import table_policy
from fairbuddy_infrastructure.auth import create_auth
from fairbuddy_infrastructure.config import LOCAL_ORIGIN, Settings
from fairbuddy_infrastructure.database import create_table
from fairbuddy_infrastructure.stack import build

REGION = "eu-central-1"
POOL_ID = f"{REGION}_TEST"
GET_CALLER_IDENTITY = "aws:index/getCallerIdentity:getCallerIdentity"


class Mocks(pulumi.runtime.Mocks):
    def new_resource(self, args: pulumi.runtime.MockResourceArgs):
        outputs = dict(args.inputs)
        arn = f"arn:aws:mock:{REGION}:123456789012:{args.name}"
        outputs.setdefault("arn", arn)
        outputs.setdefault("name", args.name)
        if args.typ == "aws:cognito/userPool:UserPool":
            outputs["endpoint"] = f"cognito-idp.{REGION}.amazonaws.com/{POOL_ID}"
        if args.typ == "aws:apigatewayv2/api:Api":
            outputs["executionArn"] = f"arn:aws:execute-api:{REGION}:123456789012:abc123"
        if args.typ == "aws:apigatewayv2/stage:Stage":
            outputs["invokeUrl"] = f"https://abc123.execute-api.{REGION}.amazonaws.com/"
        return [f"{args.name}-id", outputs]

    def call(self, args: pulumi.runtime.MockCallArgs):
        if args.token == GET_CALLER_IDENTITY:
            return {"accountId": "123456789012", "arn": "arn:aws:iam::123456789012:user/test", "userId": "test"}
        return {}


@pytest.fixture(autouse=True, scope="module")
def mocks():
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    pulumi.runtime.set_mocks(Mocks(), preview=False)
    yield
    asyncio.set_event_loop(None)
    loop.close()


DEV = Settings(stack="dev")
PROD = Settings(stack="prod", protect=True, local_dev=False)


def test_settings_derive_origin_and_app_urls():
    assert DEV.origin == "https://nobuddy.org"
    assert DEV.allowed_origins == ["https://nobuddy.org", LOCAL_ORIGIN]
    assert DEV.app_urls == ["https://nobuddy.org/FairBuddy", LOCAL_ORIGIN]
    assert PROD.allowed_origins == ["https://nobuddy.org"]


@pulumi.runtime.test
def test_table_has_generic_keys_gsi_and_pitr():

    table = create_table("fairbuddy-test", protect=False)

    def check(args):
        hash_key, range_key, indexes, pitr, deletion_protection = args
        assert (hash_key, range_key) == ("pk", "sk")
        assert indexes == [
            {
                "name": "gsi1",
                "projection_type": "ALL",
                "key_schemas": [
                    {"attribute_name": "gsi1pk", "key_type": "HASH"},
                    {"attribute_name": "gsi1sk", "key_type": "RANGE"},
                ],
            },
        ]
        assert pitr == {"enabled": True}
        assert deletion_protection is False

    return pulumi.Output.all(
        table.hash_key,
        table.range_key,
        table.global_secondary_indexes,
        table.point_in_time_recovery,
        table.deletion_protection_enabled,
    ).apply(check)


@pulumi.runtime.test
def test_web_client_is_public_code_flow_with_site_callbacks():

    auth = create_auth(DEV)

    def check(args):
        generate_secret, flows, callbacks, domain = args
        assert generate_secret is False
        assert flows == ["code"]
        assert callbacks == ["https://nobuddy.org/FairBuddy/auth/callback", f"{LOCAL_ORIGIN}/auth/callback"]
        assert domain.startswith("fairbuddy-dev-")

    return pulumi.Output.all(
        auth.client.generate_secret,
        auth.client.allowed_oauth_flows,
        auth.client.callback_urls,
        auth.domain.domain,
    ).apply(check)


@pulumi.runtime.test
def test_protected_stack_enables_user_pool_deletion_protection():

    auth = create_auth(PROD)

    def check(args):
        deletion_protection, callbacks = args
        assert deletion_protection == "ACTIVE"
        assert callbacks == ["https://nobuddy.org/FairBuddy/auth/callback"]

    return pulumi.Output.all(auth.pool.deletion_protection, auth.client.callback_urls).apply(check)


@pulumi.runtime.test
def test_login_url_and_issuer_point_at_the_pool_region():

    auth = create_auth(DEV)

    def check(args):
        issuer, login_url = args
        assert issuer == f"https://cognito-idp.{REGION}.amazonaws.com/{POOL_ID}"
        assert login_url.startswith("https://fairbuddy-dev-")
        assert login_url.endswith(f".auth.{REGION}.amazoncognito.com")

    return pulumi.Output.all(auth.issuer, auth.login_url).apply(check)


def test_table_policy_is_scoped_to_table_and_indexes():

    statement = json.loads(table_policy("arn:aws:dynamodb:x:1:table/t"))["Statement"][0]

    assert statement["Resource"] == ["arn:aws:dynamodb:x:1:table/t", "arn:aws:dynamodb:x:1:table/t/index/*"]
    assert "dynamodb:Scan" not in statement["Action"]
    assert not any(action.endswith("*") for action in statement["Action"])


@pulumi.runtime.test
def test_build_returns_frontend_outputs():

    outputs = build(DEV)

    def check(values):
        assert values["api_url"].startswith("https://")
        assert values["login_url"].endswith(".amazoncognito.com")
        assert values["table_name"]

    return pulumi.Output.from_input(outputs).apply(check)

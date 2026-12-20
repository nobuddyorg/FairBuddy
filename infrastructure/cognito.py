"""Defines the Cognito user pool and the public web client (authorization code flow with PKCE)."""

import hashlib

import pulumi
import pulumi_aws as aws
from settings import app_urls, prefix, protect

CLASSIC_HOSTED_UI = 1

pool = aws.cognito.UserPool(
    prefix,
    username_attributes=["email"],
    auto_verified_attributes=["email"],
    password_policy=aws.cognito.UserPoolPasswordPolicyArgs(
        minimum_length=12,
        require_lowercase=True,
        require_uppercase=True,
        require_numbers=True,
        require_symbols=False,
    ),
    account_recovery_setting=aws.cognito.UserPoolAccountRecoverySettingArgs(
        recovery_mechanisms=[
            aws.cognito.UserPoolAccountRecoverySettingRecoveryMechanismArgs(name="verified_email", priority=1),
        ],
    ),
    deletion_protection="ACTIVE" if protect else "INACTIVE",
    opts=pulumi.ResourceOptions(protect=protect),
)

client = aws.cognito.UserPoolClient(
    f"{prefix}-web",
    user_pool_id=pool.id,
    generate_secret=False,
    allowed_oauth_flows_user_pool_client=True,
    allowed_oauth_flows=["code"],
    allowed_oauth_scopes=["openid", "email", "profile"],
    supported_identity_providers=["COGNITO"],
    callback_urls=[f"{url}/auth/callback" for url in app_urls],
    logout_urls=[f"{url}/" for url in app_urls],
    explicit_auth_flows=["ALLOW_REFRESH_TOKEN_AUTH"],
    prevent_user_existence_errors="ENABLED",
)

domain = aws.cognito.UserPoolDomain(
    prefix,
    domain=aws.get_caller_identity_output().account_id.apply(
        lambda account: f"{prefix}-{hashlib.sha256(account.encode()).hexdigest()[:8]}",
    ),
    user_pool_id=pool.id,
    managed_login_version=CLASSIC_HOSTED_UI,
)

issuer = pool.endpoint.apply(lambda endpoint: f"https://{endpoint}")
login_url = pulumi.Output.format(
    "https://{0}.auth.{1}.amazoncognito.com",
    domain.domain,
    aws.get_region_output().region,
)

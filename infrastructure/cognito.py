"""Defines the Cognito user pool and the public web client (authorization code flow with PKCE)."""

import hashlib

import pulumi
import pulumi_aws as aws

SITE_URL = "https://nobuddy.org/FairBuddy"
LOCAL_URL = "http://localhost:3000"
CLASSIC_HOSTED_UI = 1

stack = pulumi.get_stack()
protect = pulumi.Config("fairbuddy").get_bool("protect") or False
app_urls = [SITE_URL] if protect else [SITE_URL, LOCAL_URL]

pool = aws.cognito.UserPool(
    f"fairbuddy-{stack}",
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
    f"fairbuddy-{stack}-web",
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
    f"fairbuddy-{stack}",
    domain=aws.get_caller_identity_output().account_id.apply(
        lambda account: f"fairbuddy-{stack}-{hashlib.sha256(account.encode()).hexdigest()[:8]}",
    ),
    user_pool_id=pool.id,
    managed_login_version=CLASSIC_HOSTED_UI,
)

issuer = pool.endpoint.apply(lambda endpoint: f"https://{endpoint}")
login_url = pulumi.Output.all(domain.domain, pool.endpoint).apply(
    lambda args: f"https://{args[0]}.auth.{args[1].split('.')[1]}.amazoncognito.com",
)

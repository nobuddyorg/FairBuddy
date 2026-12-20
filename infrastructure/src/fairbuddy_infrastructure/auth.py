"""Cognito user pool with a public web client (authorization code + PKCE, classic hosted UI)."""

import hashlib
from dataclasses import dataclass

import pulumi
import pulumi_aws as aws

from .config import Settings

CALLBACK_PATH = "/auth/callback"
CLASSIC_HOSTED_UI = 1


@dataclass(frozen=True, slots=True)
class Auth:
    """The Cognito resources the API and the frontend need."""

    pool: aws.cognito.UserPool
    client: aws.cognito.UserPoolClient
    domain: aws.cognito.UserPoolDomain

    @property
    def issuer(self) -> pulumi.Output[str]:
        """Token issuer URL, as the JWT authorizer expects it."""
        return self.pool.endpoint.apply(lambda endpoint: f"https://{endpoint}")

    @property
    def login_url(self) -> pulumi.Output[str]:
        """Base URL of the hosted UI (`/oauth2/authorize`, `/oauth2/token`, `/logout` live below it)."""
        return pulumi.Output.all(self.domain.domain, self.pool.endpoint).apply(
            lambda args: f"https://{args[0]}.auth.{_region(args[1])}.amazoncognito.com",
        )


def _region(endpoint: str) -> str:
    """Extract the region from a pool endpoint like `cognito-idp.eu-central-1.amazonaws.com/<id>`."""
    return endpoint.split(".")[1]


def _domain_prefix(stack: str, account_id: str) -> str:
    """Domain prefixes are shared by all AWS accounts, so add a short account-specific suffix."""
    return f"fairbuddy-{stack}-{hashlib.sha256(account_id.encode()).hexdigest()[:8]}"


def create_auth(settings: Settings) -> Auth:
    """Create the user pool, the web app client and the hosted UI domain."""
    name = f"fairbuddy-{settings.stack}"
    pool = aws.cognito.UserPool(
        name,
        username_attributes=["email"],
        auto_verified_attributes=["email"],
        password_policy=aws.cognito.UserPoolPasswordPolicyArgs(
            minimum_length=12,
            require_lowercase=True,
            require_uppercase=True,
            require_numbers=True,
            require_symbols=False,
            temporary_password_validity_days=7,
        ),
        account_recovery_setting=aws.cognito.UserPoolAccountRecoverySettingArgs(
            recovery_mechanisms=[
                aws.cognito.UserPoolAccountRecoverySettingRecoveryMechanismArgs(name="verified_email", priority=1),
            ],
        ),
        admin_create_user_config=aws.cognito.UserPoolAdminCreateUserConfigArgs(allow_admin_create_user_only=False),
        deletion_protection="ACTIVE" if settings.protect else "INACTIVE",
        opts=pulumi.ResourceOptions(protect=settings.protect),
    )
    client = aws.cognito.UserPoolClient(
        f"{name}-web",
        user_pool_id=pool.id,
        generate_secret=False,
        allowed_oauth_flows_user_pool_client=True,
        allowed_oauth_flows=["code"],
        allowed_oauth_scopes=["openid", "email", "profile"],
        supported_identity_providers=["COGNITO"],
        callback_urls=[f"{url}{CALLBACK_PATH}" for url in settings.app_urls],
        logout_urls=[f"{url}/" for url in settings.app_urls],
        explicit_auth_flows=["ALLOW_REFRESH_TOKEN_AUTH"],
        prevent_user_existence_errors="ENABLED",
        enable_token_revocation=True,
        access_token_validity=60,
        id_token_validity=60,
        refresh_token_validity=30,
        token_validity_units={"access_token": "minutes", "id_token": "minutes", "refresh_token": "days"},
    )
    account_id = aws.get_caller_identity_output().account_id
    domain = aws.cognito.UserPoolDomain(
        name,
        domain=account_id.apply(lambda account: _domain_prefix(settings.stack, account)),
        user_pool_id=pool.id,
        managed_login_version=CLASSIC_HOSTED_UI,
    )
    return Auth(pool=pool, client=client, domain=domain)

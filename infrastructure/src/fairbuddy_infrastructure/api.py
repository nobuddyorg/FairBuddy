"""HTTP API (API Gateway v2) with a Cognito JWT authorizer in front of one Lambda."""

import json
from dataclasses import dataclass

import pulumi
import pulumi_aws as aws

from .auth import Auth
from .config import Settings

HANDLER = "add_item.main.lambda_handler"
RUNTIME = aws.lambda_.Runtime.PYTHON3D14
ARCHITECTURE = "arm64"
TABLE_ACTIONS = [
    "dynamodb:GetItem",
    "dynamodb:PutItem",
    "dynamodb:UpdateItem",
    "dynamodb:DeleteItem",
    "dynamodb:Query",
    "dynamodb:BatchGetItem",
    "dynamodb:BatchWriteItem",
    "dynamodb:ConditionCheckItem",
]


@dataclass(frozen=True, slots=True)
class Api:
    """The API resources other parts refer to."""

    function: aws.lambda_.Function
    api: aws.apigatewayv2.Api
    stage: aws.apigatewayv2.Stage


def table_policy(table_arn: str) -> str:
    """Least-privilege item access to the table and its indexes; no table management, no Scan."""
    return json.dumps(
        {
            "Version": "2012-10-17",
            "Statement": [
                {
                    "Effect": "Allow",
                    "Action": TABLE_ACTIONS,
                    "Resource": [table_arn, f"{table_arn}/index/*"],
                },
            ],
        },
    )


def _function(settings: Settings, table: aws.dynamodb.Table) -> aws.lambda_.Function:
    name = f"fairbuddy-{settings.stack}-api"
    role = aws.iam.Role(
        name,
        assume_role_policy=json.dumps(
            {
                "Version": "2012-10-17",
                "Statement": [
                    {
                        "Effect": "Allow",
                        "Principal": {"Service": "lambda.amazonaws.com"},
                        "Action": "sts:AssumeRole",
                    },
                ],
            },
        ),
    )
    aws.iam.RolePolicyAttachment(
        f"{name}-logs",
        role=role.name,
        policy_arn=aws.iam.ManagedPolicy.AWS_LAMBDA_BASIC_EXECUTION_ROLE,
    )
    aws.iam.RolePolicy(f"{name}-table", role=role.id, policy=table.arn.apply(table_policy))
    log_group = aws.cloudwatch.LogGroup(name, retention_in_days=30)
    return aws.lambda_.Function(
        name,
        runtime=RUNTIME,
        architectures=[ARCHITECTURE],
        handler=HANDLER,
        code=pulumi.FileArchive(settings.lambda_package),
        role=role.arn,
        memory_size=256,
        timeout=10,
        environment=aws.lambda_.FunctionEnvironmentArgs(
            variables={
                "TABLE_NAME": table.name,
                "POWERTOOLS_SERVICE_NAME": "fairbuddy-api",
                "POWERTOOLS_LOG_LEVEL": "INFO",
            },
        ),
        logging_config=aws.lambda_.FunctionLoggingConfigArgs(log_format="JSON", log_group=log_group.name),
    )


def create_api(settings: Settings, table: aws.dynamodb.Table, auth: Auth) -> Api:
    """Create the Lambda and the HTTP API that routes every authenticated request to it."""
    name = f"fairbuddy-{settings.stack}"
    function = _function(settings, table)
    api = aws.apigatewayv2.Api(
        name,
        protocol_type="HTTP",
        cors_configuration=aws.apigatewayv2.ApiCorsConfigurationArgs(
            allow_origins=settings.allowed_origins,
            allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
            allow_headers=["authorization", "content-type"],
            max_age=3600,
        ),
    )
    authorizer = aws.apigatewayv2.Authorizer(
        f"{name}-cognito",
        api_id=api.id,
        authorizer_type="JWT",
        identity_sources=["$request.header.Authorization"],
        jwt_configuration=aws.apigatewayv2.AuthorizerJwtConfigurationArgs(
            issuer=auth.issuer,
            audiences=[auth.client.id],
        ),
    )
    integration = aws.apigatewayv2.Integration(
        name,
        api_id=api.id,
        integration_type="AWS_PROXY",
        integration_uri=function.arn,
        payload_format_version="2.0",
    )
    target = integration.id.apply(lambda integration_id: f"integrations/{integration_id}")
    aws.apigatewayv2.Route(
        f"{name}-any",
        api_id=api.id,
        route_key="ANY /{proxy+}",
        target=target,
        authorization_type="JWT",
        authorizer_id=authorizer.id,
    )
    aws.apigatewayv2.Route(
        f"{name}-preflight",
        api_id=api.id,
        route_key="OPTIONS /{proxy+}",
        target=target,
        authorization_type="NONE",
    )
    stage = aws.apigatewayv2.Stage(
        name,
        api_id=api.id,
        name="$default",
        auto_deploy=True,
        default_route_settings=aws.apigatewayv2.StageDefaultRouteSettingsArgs(
            throttling_burst_limit=50,
            throttling_rate_limit=20,
        ),
    )
    aws.lambda_.Permission(
        f"{name}-invoke",
        action="lambda:InvokeFunction",
        function=function.name,
        principal="apigateway.amazonaws.com",
        source_arn=api.execution_arn.apply(lambda arn: f"{arn}/*/*"),
    )
    return Api(function=function, api=api, stage=stage)

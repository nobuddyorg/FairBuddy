"""Defines the HTTP API with a Cognito JWT authorizer in front of the Lambda."""

import json

import pulumi
import pulumi_aws as aws
from cognito import client, issuer
from dynamodb import table
from settings import app_origins, prefix

role = aws.iam.Role(
    f"{prefix}-lambda",
    assume_role_policy=json.dumps(
        {
            "Version": "2012-10-17",
            "Statement": [
                {"Effect": "Allow", "Principal": {"Service": "lambda.amazonaws.com"}, "Action": "sts:AssumeRole"},
            ],
        },
    ),
)
aws.iam.RolePolicyAttachment(
    f"{prefix}-lambda-logs",
    role=role.name,
    policy_arn=aws.iam.ManagedPolicy.AWS_LAMBDA_BASIC_EXECUTION_ROLE,
)
aws.iam.RolePolicy(
    f"{prefix}-lambda-table",
    role=role.id,
    policy=table.arn.apply(
        lambda arn: json.dumps(
            {
                "Version": "2012-10-17",
                "Statement": [
                    {
                        "Effect": "Allow",
                        "Action": [
                            "dynamodb:GetItem",
                            "dynamodb:PutItem",
                            "dynamodb:UpdateItem",
                            "dynamodb:DeleteItem",
                            "dynamodb:Query",
                            "dynamodb:BatchGetItem",
                            "dynamodb:BatchWriteItem",
                            "dynamodb:ConditionCheckItem",
                        ],
                        "Resource": [arn, f"{arn}/index/*"],
                    },
                ],
            },
        ),
    ),
)

log_group = aws.cloudwatch.LogGroup(f"{prefix}-lambda", name=f"/aws/lambda/{prefix}-api", retention_in_days=14)

function = aws.lambda_.Function(
    f"{prefix}-lambda",
    runtime=aws.lambda_.Runtime.PYTHON3D14,
    architectures=["arm64"],
    handler="fairbuddy_api.main.lambda_handler",
    code=pulumi.FileArchive("../build/lambda/api"),
    role=role.arn,
    memory_size=512,
    timeout=10,
    logging_config=aws.lambda_.FunctionLoggingConfigArgs(log_format="Text", log_group=log_group.name),
    environment=aws.lambda_.FunctionEnvironmentArgs(variables={"TABLE_NAME": table.name}),
)

api = aws.apigatewayv2.Api(
    prefix,
    protocol_type="HTTP",
    cors_configuration=aws.apigatewayv2.ApiCorsConfigurationArgs(
        allow_origins=app_origins,
        allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
        allow_headers=["authorization", "content-type"],
    ),
)

authorizer = aws.apigatewayv2.Authorizer(
    f"{prefix}-cognito",
    api_id=api.id,
    authorizer_type="JWT",
    identity_sources=["$request.header.Authorization"],
    jwt_configuration=aws.apigatewayv2.AuthorizerJwtConfigurationArgs(issuer=issuer, audiences=[client.id]),
)

integration = aws.apigatewayv2.Integration(
    prefix,
    api_id=api.id,
    integration_type="AWS_PROXY",
    integration_uri=function.arn,
    payload_format_version="2.0",
)
target = integration.id.apply(lambda integration_id: f"integrations/{integration_id}")

aws.apigatewayv2.Route(
    f"{prefix}-any",
    api_id=api.id,
    route_key="ANY /{proxy+}",
    target=target,
    authorization_type="JWT",
    authorizer_id=authorizer.id,
)
aws.apigatewayv2.Route(
    f"{prefix}-preflight",
    api_id=api.id,
    route_key="OPTIONS /{proxy+}",
    target=target,
    authorization_type="NONE",
)

stage = aws.apigatewayv2.Stage(
    prefix,
    api_id=api.id,
    name="$default",
    auto_deploy=True,
    default_route_settings=aws.apigatewayv2.StageDefaultRouteSettingsArgs(
        throttling_burst_limit=20,
        throttling_rate_limit=10,
    ),
)

aws.lambda_.Permission(
    f"{prefix}-invoke",
    action="lambda:InvokeFunction",
    function=function.name,
    principal="apigateway.amazonaws.com",
    source_arn=api.execution_arn.apply(lambda arn: f"{arn}/*/*"),
)

api_url = stage.invoke_url

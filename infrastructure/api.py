"""Defines the HTTP API with a Cognito JWT authorizer in front of the Lambda."""

import json
from urllib.parse import urlsplit

import pulumi
import pulumi_aws as aws
from cognito import LOCAL_URL, SITE_URL, client, issuer, protect
from dynamodb import table

stack = pulumi.get_stack()
name = f"fairbuddy-{stack}"
site_origin = "{0.scheme}://{0.netloc}".format(urlsplit(SITE_URL))

role = aws.iam.Role(
    f"{name}-api",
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
    f"{name}-api-logs",
    role=role.name,
    policy_arn=aws.iam.ManagedPolicy.AWS_LAMBDA_BASIC_EXECUTION_ROLE,
)
aws.iam.RolePolicy(
    f"{name}-api-table",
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

function = aws.lambda_.Function(
    f"{name}-api",
    runtime=aws.lambda_.Runtime.PYTHON3D14,
    architectures=["arm64"],
    handler="add_item.main.lambda_handler",
    code=pulumi.FileArchive("../build/lambda/api"),
    role=role.arn,
    environment=aws.lambda_.FunctionEnvironmentArgs(variables={"TABLE_NAME": table.name}),
)

api = aws.apigatewayv2.Api(
    name,
    protocol_type="HTTP",
    cors_configuration=aws.apigatewayv2.ApiCorsConfigurationArgs(
        allow_origins=[site_origin] if protect else [site_origin, LOCAL_URL],
        allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
        allow_headers=["authorization", "content-type"],
    ),
)

authorizer = aws.apigatewayv2.Authorizer(
    f"{name}-cognito",
    api_id=api.id,
    authorizer_type="JWT",
    identity_sources=["$request.header.Authorization"],
    jwt_configuration=aws.apigatewayv2.AuthorizerJwtConfigurationArgs(issuer=issuer, audiences=[client.id]),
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

stage = aws.apigatewayv2.Stage(name, api_id=api.id, name="$default", auto_deploy=True)

aws.lambda_.Permission(
    f"{name}-invoke",
    action="lambda:InvokeFunction",
    function=function.name,
    principal="apigateway.amazonaws.com",
    source_arn=api.execution_arn.apply(lambda arn: f"{arn}/*/*"),
)

api_url = stage.invoke_url

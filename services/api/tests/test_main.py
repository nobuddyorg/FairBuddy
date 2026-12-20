import json
from dataclasses import dataclass
from http import HTTPStatus
from typing import cast

from aws_lambda_powertools.utilities.typing import LambdaContext
from fairbuddy_api.main import lambda_handler, logger


@dataclass
class Context:
    function_name: str = "fairbuddy-api"
    memory_limit_in_mb: int = 512
    invoked_function_arn: str = "arn:aws:lambda:eu-central-1:123456789012:function:fairbuddy-api"
    aws_request_id: str = "request-id"


CONTEXT = cast("LambdaContext", Context())


def request(path: str) -> dict:
    return {
        "version": "2.0",
        "routeKey": "ANY /{proxy+}",
        "rawPath": path,
        "headers": {},
        "requestContext": {
            "http": {"method": "GET", "path": path},
            "requestId": "correlation-id",
            "stage": "$default",
            "authorizer": {"jwt": {"claims": {"sub": "user-1"}}},
        },
    }


def test_me_returns_the_signed_in_user():
    response = lambda_handler(request("/me"), CONTEXT)

    assert response["statusCode"] == HTTPStatus.OK
    assert json.loads(response["body"]) == {"id": "user-1"}


def test_unknown_route_is_not_found():
    response = lambda_handler(request("/unknown"), CONTEXT)

    assert response["statusCode"] == HTTPStatus.NOT_FOUND


def test_logs_carry_the_request_id():
    lambda_handler(request("/me"), CONTEXT)

    assert logger.get_correlation_id() == "correlation-id"

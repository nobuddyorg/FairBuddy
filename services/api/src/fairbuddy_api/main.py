"""The FairBuddy HTTP API, one Lambda routed with Powertools."""

from http import HTTPStatus
from typing import TYPE_CHECKING, Any

from aws_lambda_powertools import Logger
from aws_lambda_powertools.event_handler import APIGatewayHttpResolver, Response
from aws_lambda_powertools.logging import correlation_paths

if TYPE_CHECKING:  # pragma: no mutate
    from aws_lambda_powertools.utilities.typing import LambdaContext

logger = Logger()
app = APIGatewayHttpResolver()


@app.get("/me")
def me() -> dict[str, str]:
    """Return the ID of the signed-in user."""
    return {"id": app.current_event.request_context.authorizer.jwt_claim["sub"]}


@app.route(".+", method="OPTIONS")
def preflight() -> Response:
    """Answer browser preflights. API Gateway adds the CORS headers."""
    return Response(status_code=HTTPStatus.NO_CONTENT)


@logger.inject_lambda_context(correlation_id_path=correlation_paths.API_GATEWAY_HTTP)
def lambda_handler(event: dict[str, Any], context: LambdaContext) -> dict[str, Any]:
    """Route an API Gateway HTTP API request."""
    return app.resolve(event, context)

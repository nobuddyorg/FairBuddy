# ruff: noqa: PLC0415

import os
import uuid

import boto3
import pytest
from pulumi import automation as auto

PROJECT_NAME = "fairbuddy"
STACK_NAME = f"test-{uuid.uuid4().hex[:8]}"


@pytest.fixture(scope="module")
def aws_region():
    return os.getenv("AWS_DEFAULT_REGION") or os.getenv("AWS_REGION") or "eu-central-1"


@pytest.fixture(scope="module")
def dynamodb_client(aws_region):
    return boto3.client("dynamodb", region_name=aws_region)


@pytest.fixture(scope="module")
def table_name(aws_region):
    def pulumi_program():
        from fairbuddy_infrastructure.database import create_table
        from pulumi import export

        export("table_name", create_table(f"fairbuddy-{STACK_NAME}", protect=False).name)

    stack = auto.create_or_select_stack(stack_name=STACK_NAME, project_name=PROJECT_NAME, program=pulumi_program)
    try:
        stack.set_config("aws:region", auto.ConfigValue(value=aws_region))
        yield stack.up(on_output=print).outputs["table_name"].value
    finally:
        stack.destroy(on_output=print)
        stack.workspace.remove_stack(STACK_NAME)


@pytest.mark.integration
def test_table_round_trip_and_gsi(dynamodb_client, table_name):
    group = f"GROUP#{uuid.uuid4()}"
    user = f"USER#{uuid.uuid4()}"
    item = {"pk": {"S": group}, "sk": {"S": f"MEMBER#{user}"}, "gsi1pk": {"S": user}, "gsi1sk": {"S": group}}

    dynamodb_client.put_item(TableName=table_name, Item=item)

    response = dynamodb_client.get_item(TableName=table_name, Key={"pk": item["pk"], "sk": item["sk"]})
    assert response["Item"] == item

    by_user = dynamodb_client.query(
        TableName=table_name,
        IndexName="gsi1",
        KeyConditionExpression="gsi1pk = :user",
        ExpressionAttributeValues={":user": {"S": user}},
        ConsistentRead=False,
    )
    assert by_user["ResponseMetadata"]["HTTPStatusCode"] == 200  # noqa: PLR2004

    dynamodb_client.delete_item(TableName=table_name, Key={"pk": item["pk"], "sk": item["sk"]})

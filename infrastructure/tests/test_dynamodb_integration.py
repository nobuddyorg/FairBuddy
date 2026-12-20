# ruff: noqa: PLC0415

import os
import uuid

import boto3
import pulumi
import pytest
from pulumi import automation as auto

REGION = os.getenv("AWS_DEFAULT_REGION", "eu-central-1")


def program():
    from dynamodb import table

    pulumi.export("table_name", table.name)


@pytest.fixture(scope="module")
def table_name():
    stack = auto.create_or_select_stack(
        stack_name=f"test-{uuid.uuid4().hex[:8]}",
        project_name="fairbuddy",
        program=program,
    )
    stack.set_config("aws:region", auto.ConfigValue(value=REGION))
    try:
        yield stack.up(on_output=print).outputs["table_name"].value
    finally:
        stack.destroy(on_output=print)
        stack.workspace.remove_stack(stack.name)


@pytest.mark.integration
def test_item_round_trip(table_name):
    dynamodb = boto3.client("dynamodb", region_name=REGION)
    key = {"pk": {"S": str(uuid.uuid4())}, "sk": {"S": "META"}}

    dynamodb.put_item(TableName=table_name, Item={**key, "value": {"S": "hello"}})

    assert dynamodb.get_item(TableName=table_name, Key=key)["Item"]["value"]["S"] == "hello"

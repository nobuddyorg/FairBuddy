"""Defines a simple Amazon DynamoDB table.

Reference:
----------
https://www.pulumi.com/docs/reference/pkg/aws/dynamodb/table/

"""

import pulumi
import pulumi_aws as aws

stack = pulumi.get_stack()
protect = pulumi.Config("fairbuddy").get_bool("protect") or False

table = aws.dynamodb.Table(
    f"fairbuddy-{stack}",
    attributes=[aws.dynamodb.TableAttributeArgs(name=name, type="S") for name in ("pk", "sk", "gsi1pk", "gsi1sk")],
    hash_key="pk",
    range_key="sk",
    global_secondary_indexes=[
        aws.dynamodb.TableGlobalSecondaryIndexArgs(
            name="gsi1",
            key_schemas=[
                aws.dynamodb.TableGlobalSecondaryIndexKeySchemaArgs(attribute_name="gsi1pk", key_type="HASH"),
                aws.dynamodb.TableGlobalSecondaryIndexKeySchemaArgs(attribute_name="gsi1sk", key_type="RANGE"),
            ],
            projection_type="ALL",
        ),
    ],
    billing_mode="PAY_PER_REQUEST",
    point_in_time_recovery=aws.dynamodb.TablePointInTimeRecoveryArgs(enabled=True),
    deletion_protection_enabled=protect,
    opts=pulumi.ResourceOptions(protect=protect),
)

table_name = table.name

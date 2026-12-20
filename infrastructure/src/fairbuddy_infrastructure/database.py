"""The single DynamoDB table (see docs/decisions.md for the key design)."""

import pulumi
import pulumi_aws as aws

GSI1 = "gsi1"


def create_table(name: str, *, protect: bool) -> aws.dynamodb.Table:
    """Create the table: generic `pk`/`sk` keys plus `gsi1` (`gsi1pk`/`gsi1sk`) for inverted lookups."""
    return aws.dynamodb.Table(
        name,
        attributes=[aws.dynamodb.TableAttributeArgs(name=key, type="S") for key in ("pk", "sk", "gsi1pk", "gsi1sk")],
        hash_key="pk",
        range_key="sk",
        global_secondary_indexes=[
            aws.dynamodb.TableGlobalSecondaryIndexArgs(
                name=GSI1,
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

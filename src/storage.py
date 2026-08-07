"""DynamoDB access kept separate from request handling."""

import os


class DeploymentStore:
    def __init__(self, table_name=None, table=None):
        self.table_name = table_name or os.environ.get("TABLE_NAME")
        self._table = table

    @property
    def table(self):
        if self._table is None:
            if not self.table_name:
                raise RuntimeError("TABLE_NAME environment variable is not set.")
            import boto3

            self._table = boto3.resource("dynamodb").Table(self.table_name)
        return self._table

    def create(self, record):
        self.table.put_item(
            Item=record,
            ConditionExpression="attribute_not_exists(deployment_id)",
        )
        return record

    def get(self, deployment_id):
        result = self.table.get_item(
            Key={"deployment_id": deployment_id},
            ConsistentRead=True,
        )
        return result.get("Item")

    def recent(self, limit=20):
        from boto3.dynamodb.conditions import Key

        result = self.table.query(
            IndexName="record-type-created-at-index",
            KeyConditionExpression=Key("record_type").eq("DEPLOYMENT"),
            ScanIndexForward=False,
            Limit=limit,
        )
        return result.get("Items", [])

    def failures(self, limit=20):
        from boto3.dynamodb.conditions import Key

        result = self.table.query(
            IndexName="status-created-at-index",
            KeyConditionExpression=Key("status").eq("failed"),
            ScanIndexForward=False,
            Limit=limit,
        )
        return result.get("Items", [])

    def between(self, start_time, end_time):
        from boto3.dynamodb.conditions import Key

        items = []
        request = {
            "IndexName": "record-type-created-at-index",
            "KeyConditionExpression": (
                Key("record_type").eq("DEPLOYMENT")
                & Key("created_at").between(start_time, end_time)
            ),
        }

        while True:
            result = self.table.query(**request)
            items.extend(result.get("Items", []))
            last_key = result.get("LastEvaluatedKey")
            if not last_key:
                return items
            request["ExclusiveStartKey"] = last_key

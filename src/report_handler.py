"""Scheduled Lambda that writes the previous day's deployments to S3."""

import json
import logging
import os
from datetime import datetime, time, timedelta, timezone

from storage import DeploymentStore

LOGGER = logging.getLogger()
LOGGER.setLevel(logging.INFO)


def lambda_handler(event, context):
    now = datetime.now(timezone.utc)
    report_date = now.date() - timedelta(days=1)
    start = datetime.combine(report_date, time.min, tzinfo=timezone.utc).isoformat()
    end = datetime.combine(report_date, time.max, tzinfo=timezone.utc).isoformat()

    items = DeploymentStore().between(start, end)
    report = {
        "date": report_date.isoformat(),
        "generated_at": now.isoformat(),
        "count": len(items),
        "deployments": items,
    }

    bucket_name = os.environ["REPORT_BUCKET"]
    object_key = f"reports/{report_date.isoformat()}.json"

    import boto3

    boto3.client("s3").put_object(
        Bucket=bucket_name,
        Key=object_key,
        Body=json.dumps(report).encode("utf-8"),
        ContentType="application/json",
        ServerSideEncryption="AES256",
    )
    LOGGER.info("Wrote %s deployment records to s3://%s/%s", len(items), bucket_name, object_key)
    return {"bucket": bucket_name, "key": object_key, "count": len(items)}

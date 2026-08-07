import json
import sys
from types import SimpleNamespace

import report_handler


class FakeStore:
    def between(self, start_time, end_time):
        assert start_time < end_time
        return [{"deployment_id": "dep-1", "status": "succeeded"}]


class FakeS3Client:
    def __init__(self):
        self.request = None

    def put_object(self, **kwargs):
        self.request = kwargs


def test_daily_report_is_written_to_s3(monkeypatch):
    s3_client = FakeS3Client()
    fake_boto3 = SimpleNamespace(client=lambda service: s3_client)

    monkeypatch.setattr(report_handler, "DeploymentStore", FakeStore)
    monkeypatch.setitem(sys.modules, "boto3", fake_boto3)
    monkeypatch.setenv("REPORT_BUCKET", "release-watch-reports")

    result = report_handler.lambda_handler({}, None)
    saved_report = json.loads(s3_client.request["Body"])

    assert result["count"] == 1
    assert s3_client.request["Bucket"] == "release-watch-reports"
    assert s3_client.request["Key"].startswith("reports/")
    assert saved_report["deployments"][0]["deployment_id"] == "dep-1"

import json

import api_handler


class FakeStore:
    def __init__(self):
        self.items = []

    def create(self, record):
        self.items.append(record)
        return record

    def recent(self, limit):
        return list(reversed(self.items))[:limit]

    def failures(self, limit):
        failed = [item for item in self.items if item["status"] == "failed"]
        return list(reversed(failed))[:limit]

    def get(self, deployment_id):
        return next(
            (item for item in self.items if item["deployment_id"] == deployment_id),
            None,
        )


def call(route_key, body=None, path_parameters=None, query=None):
    event = {
        "routeKey": route_key,
        "pathParameters": path_parameters,
        "queryStringParameters": query,
    }
    if body is not None:
        event["body"] = json.dumps(body)
    return api_handler.lambda_handler(event, None)


def setup_function():
    api_handler._store = FakeStore()


def test_health_endpoint():
    response = call("GET /health")
    assert response["statusCode"] == 200
    assert json.loads(response["body"])["status"] == "ok"


def test_create_and_read_deployment():
    created = call(
        "POST /deployments",
        {
            "application": "payment-api",
            "version": "1.4.2",
            "environment": "test",
            "status": "failed",
            "message": "Package upload failed",
        },
    )
    assert created["statusCode"] == 201
    created_body = json.loads(created["body"])

    fetched = call(
        "GET /deployments/{id}",
        path_parameters={"id": created_body["deployment_id"]},
    )
    assert fetched["statusCode"] == 200
    assert json.loads(fetched["body"])["application"] == "payment-api"


def test_failure_filter():
    base = {
        "application": "catalog-api",
        "version": "2.0.0",
        "environment": "staging",
    }
    call("POST /deployments", {**base, "status": "succeeded"})
    call("POST /deployments", {**base, "status": "failed"})

    response = call("GET /failures")
    body = json.loads(response["body"])
    assert response["statusCode"] == 200
    assert body["count"] == 1
    assert body["items"][0]["status"] == "failed"


def test_bad_json_returns_400():
    response = api_handler.lambda_handler(
        {"routeKey": "POST /deployments", "body": "{not-json"},
        None,
    )
    assert response["statusCode"] == 400

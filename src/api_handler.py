"""HTTP API entry point for ReleaseWatch."""

import json
import logging
import uuid
from datetime import datetime, timezone

from responses import json_response
from storage import DeploymentStore
from validation import ValidationError, parse_limit, validate_deployment

LOGGER = logging.getLogger()
LOGGER.setLevel(logging.INFO)

_store = None


def get_store():
    global _store
    if _store is None:
        _store = DeploymentStore()
    return _store


def lambda_handler(event, context):
    route_key = event.get("routeKey", "")
    path_parameters = event.get("pathParameters") or {}
    query = event.get("queryStringParameters") or {}

    try:
        if route_key == "GET /health":
            return json_response(200, {"status": "ok", "service": "release-watch"})

        if route_key == "POST /deployments":
            return create_deployment(event)

        if route_key == "GET /deployments":
            limit = parse_limit(query.get("limit"))
            items = get_store().recent(limit)
            return json_response(200, {"count": len(items), "items": items})

        if route_key == "GET /deployments/{id}":
            deployment_id = path_parameters.get("id", "").strip()
            if not deployment_id:
                raise ValidationError("Deployment id is required.")
            item = get_store().get(deployment_id)
            if item is None:
                return json_response(404, {"error": "Deployment was not found."})
            return json_response(200, item)

        if route_key == "GET /failures":
            limit = parse_limit(query.get("limit"))
            items = get_store().failures(limit)
            return json_response(200, {"count": len(items), "items": items})

        return json_response(404, {"error": "Route was not found."})

    except ValidationError as exc:
        return json_response(400, {"error": str(exc)})
    except Exception:
        LOGGER.exception("Request failed")
        return json_response(500, {"error": "Internal server error."})


def create_deployment(event):
    try:
        payload = json.loads(event.get("body") or "{}")
    except json.JSONDecodeError as exc:
        raise ValidationError("Request body contains invalid JSON.") from exc

    deployment = validate_deployment(payload)
    deployment.update(
        {
            "deployment_id": str(uuid.uuid4()),
            "record_type": "DEPLOYMENT",
            "created_at": datetime.now(timezone.utc).isoformat(),
        }
    )

    get_store().create(deployment)
    LOGGER.info(
        "Recorded deployment %s for %s",
        deployment["deployment_id"],
        deployment["application"],
    )
    return json_response(201, deployment)

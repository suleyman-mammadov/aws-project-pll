"""Input validation for deployment events."""

ALLOWED_ENVIRONMENTS = {"dev", "test", "staging", "production"}
ALLOWED_STATUSES = {"running", "succeeded", "failed"}
REQUIRED_FIELDS = {"application", "version", "environment", "status"}
OPTIONAL_FIELDS = {"message"}


class ValidationError(ValueError):
    """Raised when an API request contains invalid deployment data."""


def validate_deployment(payload):
    if not isinstance(payload, dict):
        raise ValidationError("Request body must be a JSON object.")

    missing = sorted(REQUIRED_FIELDS - payload.keys())
    if missing:
        raise ValidationError(f"Missing required fields: {', '.join(missing)}.")

    unexpected = sorted(payload.keys() - REQUIRED_FIELDS - OPTIONAL_FIELDS)
    if unexpected:
        raise ValidationError(f"Unexpected fields: {', '.join(unexpected)}.")

    cleaned = {}
    limits = {
        "application": 80,
        "version": 50,
        "environment": 20,
        "status": 20,
        "message": 500,
    }

    for field in REQUIRED_FIELDS | OPTIONAL_FIELDS:
        if field not in payload:
            continue
        value = payload[field]
        if not isinstance(value, str):
            raise ValidationError(f"Field '{field}' must be a string.")
        value = value.strip()
        if field in REQUIRED_FIELDS and not value:
            raise ValidationError(f"Field '{field}' cannot be empty.")
        if len(value) > limits[field]:
            raise ValidationError(
                f"Field '{field}' cannot be longer than {limits[field]} characters."
            )
        cleaned[field] = value

    cleaned["environment"] = cleaned["environment"].lower()
    cleaned["status"] = cleaned["status"].lower()

    if cleaned["environment"] not in ALLOWED_ENVIRONMENTS:
        choices = ", ".join(sorted(ALLOWED_ENVIRONMENTS))
        raise ValidationError(f"Environment must be one of: {choices}.")

    if cleaned["status"] not in ALLOWED_STATUSES:
        choices = ", ".join(sorted(ALLOWED_STATUSES))
        raise ValidationError(f"Status must be one of: {choices}.")

    return cleaned


def parse_limit(raw_value, default=20, maximum=100):
    if raw_value in (None, ""):
        return default
    try:
        value = int(raw_value)
    except (TypeError, ValueError) as exc:
        raise ValidationError("Query parameter 'limit' must be an integer.") from exc
    if value < 1 or value > maximum:
        raise ValidationError(f"Query parameter 'limit' must be between 1 and {maximum}.")
    return value

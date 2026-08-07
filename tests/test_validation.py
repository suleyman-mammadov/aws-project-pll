import pytest

from validation import ValidationError, parse_limit, validate_deployment


def test_valid_deployment_is_cleaned():
    result = validate_deployment(
        {
            "application": " payment-api ",
            "version": "1.4.2",
            "environment": "TEST",
            "status": "FAILED",
            "message": " Package upload failed ",
        }
    )

    assert result["application"] == "payment-api"
    assert result["environment"] == "test"
    assert result["status"] == "failed"
    assert result["message"] == "Package upload failed"


def test_missing_required_field_is_rejected():
    with pytest.raises(ValidationError, match="version"):
        validate_deployment(
            {
                "application": "payment-api",
                "environment": "test",
                "status": "failed",
            }
        )


def test_unknown_status_is_rejected():
    with pytest.raises(ValidationError, match="Status must be one of"):
        validate_deployment(
            {
                "application": "payment-api",
                "version": "1.0.0",
                "environment": "test",
                "status": "broken",
            }
        )


def test_limit_is_checked():
    assert parse_limit("10") == 10
    with pytest.raises(ValidationError, match="between 1 and 100"):
        parse_limit("101")

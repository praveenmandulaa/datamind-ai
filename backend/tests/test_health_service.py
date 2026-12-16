from app.services.health_service import HealthService


def test_health_service_status():
    result = HealthService.get_health()

    assert result.status == "healthy"


def test_health_service_timestamp_timezone():
    result = HealthService.get_health()

    assert result.timestamp.tzinfo is not None


def test_health_service_application():
    result = HealthService.get_health()

    assert result.application == "DataMind AI"

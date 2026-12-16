from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_root_endpoint():
    response = client.get("/")

    assert response.status_code == 200
    assert response.json()["message"] == "Welcome to DataMind AI"


def test_health_endpoint():
    response = client.get("/api/v1/health")

    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


def test_health_application_name():
    response = client.get("/api/v1/health")

    assert response.json()["application"] == "DataMind AI"


def test_health_version():
    response = client.get("/api/v1/health")

    assert response.json()["version"] == "0.1.0"


def test_health_timestamp():
    response = client.get("/api/v1/health")

    assert response.json()["timestamp"]


def test_swagger_documentation():
    response = client.get("/docs")

    assert response.status_code == 200


def test_openapi_schema():
    response = client.get("/openapi.json")

    assert response.status_code == 200
    assert "/api/v1/health" in response.json()["paths"]


def test_invalid_endpoint():
    response = client.get("/invalid-endpoint")

    assert response.status_code == 404


def test_invalid_http_method():
    response = client.post("/api/v1/health")

    assert response.status_code == 405


def test_cors_allowed_origin():
    response = client.options(
        "/api/v1/health",
        headers={
            "Origin": "http://localhost:5173",
            "Access-Control-Request-Method": "GET",
        },
    )

    assert response.status_code == 200

    assert response.headers["access-control-allow-origin"] == "http://localhost:5173"


def test_cors_disallowed_origin():
    response = client.options(
        "/api/v1/health",
        headers={
            "Origin": "https://untrusted.example",
            "Access-Control-Request-Method": "GET",
        },
    )

    assert response.status_code == 400
    assert "access-control-allow-origin" not in response.headers

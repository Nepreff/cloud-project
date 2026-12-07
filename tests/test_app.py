from app import app


def test_home_page():
    client = app.test_client()
    response = client.get("/")
    assert response.status_code == 200
    assert b"Cloud project is running in Docker! Version 2" in response.data


def test_health_endpoint():
    client = app.test_client()
    response = client.get("/health")
    assert response.status_code == 200
    assert response.get_json() == {"status": "ok"}


def test_version():
    client = app.test_client()
    response = client.get("/version")
    assert response.status_code == 200
    assert response.get_json()["version"] == "1.0"


def test_hello_too_long_name():
    client = app.test_client()
    response = client.get("/hello/" + "a" * 31)
    assert response.status_code == 400
from app import app


def test_home_page():
    client = app.test_client()
    response = client.get("/")
    assert response.status_code == 200
    assert b"Cloud project is running in Docker!" in response.data


def test_health_endpoint():
    client = app.test_client()
    response = client.get("/health")
    assert response.status_code == 200
    assert response.get_json() == {"status": "ok"}


def test_version():
    client = app.test_client()
    response = client.get("/version")
    assert response.status_code == 200
    assert response.get_json()["version"] == "1.0"


def test_hello_too_long_name():
    client = app.test_client()
    response = client.get("/hello/" + "a" * 31)
    assert response.status_code == 400

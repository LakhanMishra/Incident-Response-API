import pytest
import os
import logging
from fastapi.testclient import TestClient
from src.api.main import app
from src.api.main import app



@pytest.fixture(scope="function", autouse=True)
def disable_otel_during_tests(monkeypatch):
    """
    Disable OpenTelemetry background threads and logs during pytest.
    Prevents 'I/O operation on closed file' errors after test teardown.
    """
    # Disable all OTEL activity
    monkeypatch.setenv("OTEL_SDK_DISABLED", "true")
    monkeypatch.setenv("ENV", "test")

    # Silence noisy OpenTelemetry loggers
    logging.getLogger("opentelemetry").setLevel(logging.ERROR)
    for name in logging.root.manager.loggerDict:
        if "opentelemetry" in name.lower():
            logging.getLogger(name).disabled = True

    # Also disable azure monitor exporter logs if present
    logging.getLogger("azure.monitor.opentelemetry.exporter").setLevel(logging.CRITICAL)


@pytest.fixture(scope="module")
def client():
    """
    Fixture to provide FastAPI TestClient for integration tests.
    Uses the main FastAPI app instance from src/api/main.py.
    """
    return TestClient(app)

import logging
from opentelemetry import trace
from opentelemetry.sdk.resources import Resource
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor, ConsoleSpanExporter
from azure.monitor.opentelemetry.exporter import AzureMonitorTraceExporter
from opentelemetry.instrumentation.fastapi import FastAPIInstrumentor
from opentelemetry.instrumentation.requests import RequestsInstrumentor
# ✅ FIXED IMPORT (removed dots)
from configs import settings


def setup_tracing(service_name: str = "incident-api", app=None):
    """
    Sets up OpenTelemetry tracing with Azure Monitor exporter + console exporter for debugging.
    Automatically instruments FastAPI and outgoing HTTP requests.
    """
    try:
        # Define resource (metadata)
        resource = Resource.create({"service.name": service_name})

        # Tracer Provider
        provider = TracerProvider(resource=resource)

        # Console Exporter – see traces in terminal
        console_exporter = ConsoleSpanExporter()
        provider.add_span_processor(BatchSpanProcessor(console_exporter))

        # Azure Monitor Exporter – send to Application Insights
        azure_exporter = AzureMonitorTraceExporter.from_connection_string(
            settings.appinsights_conn
        )
        provider.add_span_processor(BatchSpanProcessor(azure_exporter))

        # Set provider globally
        trace.set_tracer_provider(provider)
        tracer = trace.get_tracer(service_name)

        # Auto-instrument FastAPI if app is provided
        if app is not None:
            FastAPIInstrumentor().instrument_app(app)

        # Auto-instrument outgoing HTTP calls
        RequestsInstrumentor().instrument()

        logging.info(f"Tracing initialized successfully for {service_name}")
        print("[Telemetry] Azure Monitor tracing enabled successfully!")
        print(f"Using App Insights Connection String: {settings.appinsights_conn[:60]}...")

        return tracer

    except Exception as e:
        logging.error(f"Failed to initialize tracing: {e}")
        print(f"[Telemetry Error] {e}")
        return trace.get_tracer(service_name)
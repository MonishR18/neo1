"""OpenTelemetry distributed tracing."""

from opentelemetry import trace
from opentelemetry.exporter.otlp.proto.grpc.trace_exporter import OTLPSpanExporter
from opentelemetry.instrumentation.fastapi import FastAPIInstrumentor
from opentelemetry.sdk.resources import Resource
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor

from shared.config import get_settings


def setup_tracing(service_name: str) -> trace.Tracer:
    settings = get_settings()
    resource = Resource.create(
        {
            "service.name": f"{settings.otel_service_name}-{service_name}",
            "deployment.environment": settings.environment,
        }
    )
    provider = TracerProvider(resource=resource)
    exporter = OTLPSpanExporter(endpoint=settings.otel_exporter_endpoint, insecure=True)
    provider.add_span_processor(BatchSpanProcessor(exporter))
    trace.set_tracer_provider(provider)
    return trace.get_tracer(service_name)


def instrument_fastapi(app, service_name: str) -> None:
    setup_tracing(service_name)
    FastAPIInstrumentor.instrument_app(app)

from fastapi import FastAPI
from opentelemetry import trace
from opentelemetry.exporter.otlp.proto.grpc.trace_exporter import OTLPSpanExporter
from opentelemetry.instrumentation.fastapi import FastAPIInstrumentor
from opentelemetry.sdk.resources import Resource
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor


def setup_tracing(app: FastAPI, service_name: str = "newsletter_api") -> None:
    resource = Resource.create({"service.name": service_name})

    provider = TracerProvider(resource=resource)

    exporter = OTLPSpanExporter(
        endpoint="https://jaeger.alikson-tech.ru/search",
        insecure=True,
    )

    span_processor = BatchSpanProcessor(exporter)
    provider.add_span_processor(span_processor)

    trace.set_tracer_provider(provider)

    FastAPIInstrumentor.instrument_app(app)

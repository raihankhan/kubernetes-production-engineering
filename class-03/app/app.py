"""Small instrumented frontend and worker for the observability lab."""
import json
import os
import time
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from opentelemetry import propagate, trace
from opentelemetry.exporter.otlp.proto.http.trace_exporter import OTLPSpanExporter
from opentelemetry.sdk.resources import Resource
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor
from prometheus_client import Counter, Histogram, generate_latest, CONTENT_TYPE_LATEST

ROLE = os.environ["APP_ROLE"]
provider = TracerProvider(resource=Resource.create({"service.name": ROLE}))
provider.add_span_processor(BatchSpanProcessor(OTLPSpanExporter(
    endpoint="http://otel-collector:4318/v1/traces")))
trace.set_tracer_provider(provider)
tracer = trace.get_tracer(__name__)
requests = Counter("lab_requests", "Completed lab requests", ["role", "path"])
duration = Histogram("lab_request_seconds", "Lab request duration", ["role", "path"])


def log_event(path, elapsed, trace_id, status):
    event = {"service": ROLE, "path": path, "duration_seconds": elapsed,
             "trace_id": trace_id, "status": status}
    line = json.dumps(event)
    print(line, flush=True)
    payload = json.dumps({"streams": [{"stream": {"service": ROLE},
        "values": [[str(time.time_ns()), line]]}]}).encode()
    request = urllib.request.Request("http://loki:3100/loki/api/v1/push",
        data=payload, headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(request, timeout=2):
            pass
    except OSError as exc:
        print(json.dumps({"log_delivery_error": str(exc)}), flush=True)


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == "/metrics":
            body = generate_latest()
            self.send_response(200)
            self.send_header("Content-Type", CONTENT_TYPE_LATEST)
            self.end_headers()
            self.wfile.write(body)
            return
        if self.path == "/health":
            self.send_response(200)
            self.end_headers()
            return
        path = self.path if self.path in ("/fast", "/slow") else "/fast"
        context = propagate.extract({key.lower(): value for key, value in self.headers.items()})
        started = time.monotonic()
        status = 200
        with tracer.start_as_current_span(ROLE + " " + path, context=context) as span:
            trace_id = format(span.get_span_context().trace_id, "032x")
            try:
                if ROLE == "lab-frontend":
                    headers = {}
                    propagate.inject(headers)
                    request = urllib.request.Request(
                        "http://lab-worker:8080" + path, headers=headers)
                    with urllib.request.urlopen(request, timeout=5) as response:
                        result = response.read().decode()
                else:
                    with tracer.start_as_current_span("process item"):
                        time.sleep(0.8 if path == "/slow" else 0.02)
                    result = "item processed"
            except OSError as exc:
                status = 502
                result = str(exc)
            elapsed = time.monotonic() - started
            requests.labels(ROLE, path).inc()
            duration.labels(ROLE, path).observe(elapsed)
            log_event(path, elapsed, trace_id, status)
            body = json.dumps({"result": result, "trace_id": trace_id}).encode()
            self.send_response(status)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(body)

    def log_message(self, format, *args):
        pass


ThreadingHTTPServer(("0.0.0.0", 8080), Handler).serve_forever()

# Class 03 · Observability and production debugging

60 minutes · Continue from the Boutique lab. This session adds a small instrumented application in the observe namespace so students can follow a complete request through metrics, logs and traces.

## Architecture

```mermaid
flowchart LR
    C[Local client] --> F[Lab frontend]
    F --> W[Lab worker]
    F -->|metrics| P[Prometheus]
    W -->|metrics| P
    F -->|JSON logs| L[Loki]
    W -->|JSON logs| L
    F -->|OTLP traces| O[OpenTelemetry Collector]
    W -->|OTLP traces| O
    O --> T[Tempo]
    G[Grafana] --> P
    G --> L
    G --> T
```

The example instruments its own frontend and worker. Boutique continues running separately. The demo sends logs directly to Loki and also prints them to container output. Production log collection and storage need separate capacity planning.

## Prepare

Start Docker Desktop and confirm the kind cluster from Class 01 is running. From the repository root, build and load the demo image into kind. Internet access is needed for base images and Python packages.

```bash
docker build -t course-telemetry:1 class-03/app
kind load docker-image course-telemetry:1 --name production-lab
kubectl --context kind-production-lab apply -f class-03/manifests/00-namespace.yaml
kubectl --context kind-production-lab apply -f class-03/manifests/
kubectl --context kind-production-lab -n observe get pods
```

Wait for the deployments to become available before recording.

```bash
kubectl --context kind-production-lab -n observe wait --for=condition=Available deployment --all --timeout=600s
```

The ConfigMaps in manifests contain the configuration shown in config/. If editing a configuration file, copy its contents into the corresponding ConfigMap before applying it.

## 1 · Generate requests

Forward the frontend in one terminal.

```bash
kubectl --context kind-production-lab -n observe port-forward svc/lab-frontend 8081:8080
```

In another terminal, send a mix of requests.

```bash
for request_index in {1..30}; do curl -s http://localhost:8081/fast; done
for request_index in {1..20}; do curl -s http://localhost:8081/slow; done
```

Each response includes a trace ID. The slow path adds approximately 800 ms in the worker.

## 2 · Explore Grafana

```bash
kubectl --context kind-production-lab -n observe port-forward svc/grafana 3000:3000
```

Open http://localhost:3000 and use the Grafana login screen. Data sources for Prometheus, Loki and Tempo are provisioned from the manifest. Open Explore to run these PromQL queries.

```promql
sum by (role) (rate(lab_requests_total[1m]))
```

```promql
histogram_quantile(0.95, sum by (le, role) (rate(lab_request_seconds_bucket[1m])))
```

Generate traffic for at least a minute if the rate query has too few samples. The optional [dashboard](config/dashboard.json) can be imported through Grafana's dashboard import screen.

## 3 · Correlate logs and traces

In Grafana Explore, select Loki and query:

```logql
{service="lab-worker"} | json
```

Find a slow request and copy its trace_id. Select Tempo in Explore and search by that trace ID. Compare the frontend and worker spans. Trace export can take a few seconds because the collector batches spans.

Inspect application output if needed.

```bash
kubectl --context kind-production-lab -n observe logs deployment/lab-worker
kubectl --context kind-production-lab -n observe logs deployment/otel-collector
```

## 4 · Investigate the delay

Compare the fast and slow paths. Use the request duration metric to identify the change, the logs to locate an example and the trace to identify the worker span. The example delay is intentional.

## Cleanup

Stop port forwards with Ctrl+C. Removing the namespace deletes the demo and its local telemetry data.

```bash
kubectl --context kind-production-lab delete -f class-03/manifests/00-namespace.yaml
```

Keep the Boutique namespace for the next class.

## Teaching materials

- [Instructor notes](instructor-notes.md)
- [Student worksheet](worksheet.md)
- [Manifests](manifests/)
- [Application source](app/)
- [Configuration and dashboard](config/)

## References

- [OpenTelemetry Collector](https://opentelemetry.io/docs/collector/)
- [Tempo configuration](https://grafana.com/docs/tempo/latest/configuration/)
- [Prometheus documentation](https://prometheus.io/docs/)

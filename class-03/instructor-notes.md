# Class 03 instructor notes

| Minutes | Demonstration |
| --- | --- |
| 00–10 | Draw the metrics, logs and traces paths |
| 10–20 | Generate traffic and open Grafana |
| 20–35 | Compare request rates and latency |
| 35–50 | Follow a trace ID from a log to Tempo |
| 50–60 | Explain the delay and recap |

## Before recording

Build the image, load it into kind and start the stack. Generate traffic for at least a minute so rate queries have enough samples. Keep separate terminals for traffic and port forwarding.

## Narration

The frontend calls the worker and propagates the trace context. Prometheus scrapes request counts and duration buckets. The application sends structured logs to Loki and spans through the collector to Tempo.

Show the duration query, find a slow worker log and copy its trace ID into Tempo. The worker's process item span contains the intentional delay. Boutique remains a separate application.

## If the demo stalls

Check the Pods and application logs. Confirm Prometheus targets are up, and inspect collector output if traces are absent. Allow time for batch export.

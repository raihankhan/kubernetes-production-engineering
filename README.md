# Kubernetes Production Engineering

Four hands-on masterclasses using one evolving local Kubernetes cluster and Google’s Online Boutique microservices application. Each session is planned for 60 minutes.

## Course journey

![Four classes](docs/diagrams/course-journey.svg)

| Class | Focus | Outcome |
| --- | --- | --- |
| [01 · Production workloads](class-01/README.md) | Deployments, configuration, probes, resources, scaling and rollouts | Operate a microservices application on kind |
| [02 · Networking and traffic](class-02/README.md) | Services, DNS, Ingress, Gateway API and traffic splitting | Explain how requests reach workloads and how traffic changes |
| [03 · Observability and debugging](class-03/README.md) | Prometheus, Grafana, Loki, OpenTelemetry and Tempo | Follow a request using metrics, logs and traces |
| [04 · AI assisted platform operations](class-04/README.md) | Ollama, tool calling and workload status | Run and review an agent using workload snapshots |

Each class includes a guide, teaching notes and exercises. Class 04 covers AI assisted workload operations. The original plan’s cluster security labs are not included.

## Masterclass outlines

### 01 · Production workloads

Deploy Online Boutique, inspect its controllers, practice configuration and health checks, and rehearse scaling and rollouts. The [complete lab](class-01/README.md) includes manifests, diagrams and a worksheet.

### 02 · Networking and modern traffic management

Map the path from a client to a Service and its Pods. Discuss cluster DNS, Ingress, Gateway API, traffic splitting and canary releases. Students will interpret a routing diagram and compare stable and canary responses. Plan the hour around 15 minutes of architecture, 30 minutes of demonstration and 15 minutes of discussion.

The optional [KEDA lab](class-02/keda-lab.md) demonstrates scaling a worker from a Redis queue.

### 03 · Observability and production debugging

Follow a slow request through metrics, logs and traces. Introduce Prometheus, Grafana, Loki, OpenTelemetry and Tempo. Students will correlate evidence from a prepared application slowdown. Plan 15 minutes for the signal model, 30 minutes for the demonstration and 15 minutes for interpretation.

### 04 · AI assisted platform operations

Run an Ollama model and a tool calling agent in kind. Inspect workload status snapshots, follow the tool calls and compare the response with the recorded evidence. Plan 20 minutes for architecture, 25 minutes for the demonstration and 15 minutes for discussion.

## Class 01 deployment architecture

The deployable per-service manifests are included in [class-01/manifests/boutique](class-01/manifests/boutique/). They contain public image references and can be applied directly to the lab cluster. The directory includes the load generator.

```mermaid
flowchart TD
    Browser["Browser"] -->|localhost:8080| Forward["kubectl port-forward"]
    Forward --> Frontend["frontend :80 → 8080"]
    Load["loadgenerator"] --> Frontend
    Frontend --> Catalog["productcatalogservice :3550"]
    Frontend --> Currency["currencyservice :7000"]
    Frontend --> Cart["cartservice :7070"]
    Frontend --> Recommend["recommendationservice :8080"]
    Frontend --> Ads["adservice :9555"]
    Frontend --> Checkout["checkoutservice :5050"]
    Recommend --> Catalog
    Cart --> Redis["redis-cart :6379"]
    Checkout --> Catalog
    Checkout --> Currency
    Checkout --> Cart
    Checkout --> Payment["paymentservice :50051"]
    Checkout --> Shipping["shippingservice :50051"]
    Checkout --> Email["emailservice :5000"]
```

This is the logical application request path. Services communicate using Kubernetes service names, primarily over gRPC. The browser connection is forwarded to the frontend Service. The diagram omits optional integrations and shows the main dependencies; the bundled manifests are the source of truth for the deployed version.

| Deployment component | Role |
| --- | --- |
| frontend | Storefront web UI |
| productcatalogservice, currencyservice | Product data and currency conversion |
| cartservice, redis-cart | Shopping cart and its in-memory storage |
| recommendationservice, adservice | Recommendations and advertisements |
| checkoutservice | Coordinates checkout |
| paymentservice, shippingservice, emailservice | Mock payment, shipping quotes and order email |
| loadgenerator | Generates storefront traffic |

## Shared lab

![Local lab topology](docs/diagrams/local-lab.svg)

Use Docker Desktop and kind on macOS. The lab has one control-plane node and two workers. Online Boutique runs in the `boutique` namespace. Keep the cluster between sessions to retain the application state. This is a local teaching environment and does not reproduce the availability or infrastructure of a managed production cluster.

## Prerequisites

- macOS with Docker Desktop running. Allow roughly 6 CPUs, 8 GB RAM and 30 GB free disk as a starting point. Increase resources if the application or later tooling needs them.
- Homebrew, Git, kubectl, kind and Helm. Helm is reserved for later sessions.
- Familiarity with a terminal, containers, YAML and basic Kubernetes objects.
- Internet access for initial image pulls, chart downloads and the Class 04 model download.

```bash
brew install git kubectl kind helm
docker version
kubectl version --client
kind version
helm version
```

If Docker Desktop Kubernetes is enabled, explicitly use the kind context for this course. See the [Class 01 guide](class-01/README.md) for setup and commands.

## Teaching materials

- [Class 01 instructor guide and lab](class-01/README.md)
- [Class 01 diagrams](class-01/diagrams/)
- [Class 01 manifests](class-01/manifests/)
- [Class 02 guide](class-02/README.md)
- [Class 03 guide](class-03/README.md)
- [Class 04 guide](class-04/README.md)
- [Course diagrams](docs/diagrams/)

## References

- [Online Boutique source and deployment instructions](https://github.com/GoogleCloudPlatform/microservices-demo)
- [kind quick start](https://kind.sigs.k8s.io/docs/user/quick-start/)
- [Kubernetes documentation](https://kubernetes.io/docs/)

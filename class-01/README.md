# Class 01 · Production Workloads and Kubernetes Operations

**Duration** 60 minutes · **Lab** macOS, Docker Desktop, kind and Online Boutique

## Outcomes

Students deploy and inspect a microservices application, explain controller reconciliation, consume configuration, interpret health checks and resource requests, scale a workload, and practice a rollout and rollback.

## Before class

1. Install the tools listed in the [course README](../README.md). Start Docker Desktop.
2. Run the commands from the repository root. Allow time for node and application image downloads before class.

```bash
kind create cluster --config class-01/kind-config.yaml --wait 180s
kubectl --context kind-production-lab apply -f class-01/manifests/namespace.yaml
kubectl --context kind-production-lab -n boutique apply -f class-01/manifests/boutique/
kubectl --context kind-production-lab -n boutique wait --for=condition=Available deployment --all --timeout=600s
```

Cluster creation changes the current kubectl context. If `production-lab` already exists, inspect it before reusing it. The application manifests are bundled locally and use public image references.

## Manifest walkthrough

Open each file during the demonstration. Apply individual files in this order to show the deployment process, or use the directory command above for a quick setup.

| File in [manifests/boutique](manifests/boutique/) | Purpose |
| --- | --- |
| `productcatalogservice.yaml` | Product data |
| `currencyservice.yaml` | Currency conversion |
| `cartservice.yaml` | Cart service and Redis |
| `paymentservice.yaml` | Mock payment |
| `shippingservice.yaml` | Shipping quotes |
| `emailservice.yaml` | Order email |
| `checkoutservice.yaml` | Checkout coordination |
| `recommendationservice.yaml` | Product recommendations |
| `adservice.yaml` | Advertisements |
| `frontend.yaml` | Storefront |
| `loadgenerator.yaml` | Background traffic |

For example, after creating the namespace, apply the product catalog and inspect its resources.

```bash
kubectl --context kind-production-lab -n boutique apply -f class-01/manifests/boutique/productcatalogservice.yaml
kubectl --context kind-production-lab -n boutique get deployment,service,pods
```

Repeat with the remaining files using the table order. Start the load generator last. Each file contains the Kubernetes resources for that component. See the [deployment architecture](../README.md#class-01-deployment-architecture) in the root README.

## Session schedule

| Minutes | Activity |
| --- | --- |
| 00–05 | Introduce the lab and workload controllers |
| 05–12 | Inspect kind nodes and namespaces |
| 12–22 | Review the deployed application and open the storefront |
| 22–32 | Inspect controllers and configuration |
| 32–42 | Explain probes, resources and scaling |
| 42–52 | Roll out and undo a demo update, inspect events |
| 52–60 | Recap and preview networking |

## 1 · Understand the lab

![Local lab](../docs/diagrams/local-lab.svg)

kind runs Kubernetes nodes as Docker containers. The lab has one control plane and two workers. The application can run across workers, subject to scheduling decisions. A namespace groups resources and provides a scope for names.

```bash
kubectl --context kind-production-lab get nodes -o wide
kubectl --context kind-production-lab get namespaces
kubectl --context kind-production-lab -n boutique get pods -o wide
```

## 2 · Explore Online Boutique

See the [application architecture diagram](../README.md#class-01-deployment-architecture) in the course README.

The diagram shows the main request paths between the bundled services.

```bash
kubectl --context kind-production-lab -n boutique get deployments,replicasets,pods,services
kubectl --context kind-production-lab -n boutique rollout status deployment/frontend
kubectl --context kind-production-lab -n boutique port-forward svc/frontend 8080:80
```

Open [http://localhost:8080](http://localhost:8080). Browse products, add an item and complete a mock checkout. Keep the port-forward terminal open and stop it with Ctrl+C when finished.

## 3 · Controllers and reconciliation

![Deployment ownership](diagrams/controllers.svg)

A Deployment manages rollout history and ReplicaSets. A ReplicaSet maintains its desired Pod count. Pods are scheduled onto nodes and run containers.

```bash
kubectl --context kind-production-lab -n boutique describe deployment frontend
kubectl --context kind-production-lab -n boutique get replicasets
kubectl --context kind-production-lab -n boutique get pods -l app=frontend
```

Ask students what happens when a managed Pod stops existing. The ReplicaSet creates a replacement to maintain the desired count. Pod names can change.

## 4 · Configuration

Apply a separate example Pod that consumes a ConfigMap.

```bash
kubectl --context kind-production-lab apply -f class-01/manifests/config-demo.yaml
kubectl --context kind-production-lab -n boutique wait --for=condition=Ready pod/config-demo --timeout=120s
kubectl --context kind-production-lab -n boutique exec config-demo -- printenv APP_ENV LOG_LEVEL
```

Expected values are `lab` and `info`. Environment variables loaded from a ConfigMap do not automatically update in an existing container when the ConfigMap changes. Kubernetes also has a Secret object for sensitive values. Use synthetic data in teaching environments.

## 5 · Health checks and resources

![Probe types](diagrams/probes.svg)

Apply the isolated web example and inspect its probe and resource settings.

```bash
kubectl --context kind-production-lab apply -f class-01/manifests/probe-demo.yaml
kubectl --context kind-production-lab -n boutique rollout status deployment/probe-demo
kubectl --context kind-production-lab -n boutique describe deployment probe-demo
kubectl --context kind-production-lab -n boutique get pods -l app=probe-demo
```

Requests inform scheduling. CPU limits can throttle execution and memory limits can lead to container termination when exceeded. Choose production values using measured usage and capacity planning.

## 6 · Scale and roll out

```bash
kubectl --context kind-production-lab -n boutique scale deployment/probe-demo --replicas=3
kubectl --context kind-production-lab -n boutique rollout status deployment/probe-demo
kubectl --context kind-production-lab -n boutique set image deployment/probe-demo web=nginx:1.28
kubectl --context kind-production-lab -n boutique rollout status deployment/probe-demo
kubectl --context kind-production-lab -n boutique rollout history deployment/probe-demo
kubectl --context kind-production-lab -n boutique rollout undo deployment/probe-demo
kubectl --context kind-production-lab -n boutique rollout status deployment/probe-demo
```

The example uses a separate Deployment so the Boutique frontend stays unchanged. Image pulls may take time.

### Optional autoscaling

The HPA example requires a working resource metrics API. Check `kubectl --context kind-production-lab top pods -n boutique` first. If metrics are unavailable, prepare Metrics Server using its [official documentation](https://github.com/kubernetes-sigs/metrics-server) before class. CPU-based scaling also requires CPU requests, which the example supplies.

```bash
kubectl --context kind-production-lab apply -f class-01/manifests/hpa-demo.yaml
kubectl --context kind-production-lab -n boutique get hpa
```

The static web example may remain at the minimum replica count without sustained load. Remove the HPA before changing replica counts manually.

## 7 · Inspect a workload problem

```bash
kubectl --context kind-production-lab -n boutique get pods
kubectl --context kind-production-lab -n boutique describe pod <pod-name>
kubectl --context kind-production-lab -n boutique logs <pod-name>
kubectl --context kind-production-lab -n boutique get events --sort-by=.lastTimestamp
```

Replace `<pod-name>` with a Pod from the lab. Compare readiness, restart counts, events and application logs. For a restarted container, `kubectl logs --previous` can show its previous instance when available.

## Cleanup

Remove only the Class 01 demo resources. Keep Online Boutique for Class 02.

```bash
kubectl --context kind-production-lab -n boutique delete hpa probe-demo --ignore-not-found
kubectl --context kind-production-lab -n boutique delete deployment probe-demo --ignore-not-found
kubectl --context kind-production-lab -n boutique delete pod config-demo --ignore-not-found
kubectl --context kind-production-lab -n boutique delete configmap demo-config --ignore-not-found
```

After all classes, if the cluster is no longer needed, `kind delete cluster --name production-lab` removes its local cluster and workloads.

## Teaching files

- [Instructor notes](instructor-notes.md)
- [Student worksheet](worksheet.md)
- [Manifests](manifests/)
- [Diagrams](diagrams/)
- [Application manifests](manifests/boutique/)

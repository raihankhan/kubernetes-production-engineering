# Class 02 · Networking and modern traffic management

60 minutes · Continue from Class 01 with the boutique namespace running.

## Outcomes

Trace a request through DNS, a Service and its endpoints. Route storefront traffic through Gateway API and demonstrate weighted routing with two small example backends.

The [KEDA scaling lab](keda-lab.md) adds an optional queue based scaling demonstration using Redis and a worker.

## Request path

```mermaid
flowchart LR
    C[Browser] --> G[Envoy Gateway]
    G --> R[HTTPRoute]
    R --> S[Frontend Service]
    S --> P[Frontend Pod]
    R -->|version path| V[Stable and canary Services]
```

## Preparation

Start Docker Desktop and confirm the lab context exists. Install Envoy Gateway with Helm as described in the [version 1.5 installation guide](https://gateway.envoyproxy.io/v1.5/install/install-helm/). This lab uses chart v1.5.9. Check the linked compatibility matrix against your kind Kubernetes version before installing.

```bash
helm --kube-context kind-production-lab install eg oci://docker.io/envoyproxy/gateway-helm --version v1.5.9 -n envoy-gateway-system --create-namespace
kubectl --context kind-production-lab -n envoy-gateway-system wait --for=condition=Available deployment/envoy-gateway --timeout=300s
```

Run the install once. The chart installs Gateway API definitions and the controller.

## Run the lab

```bash
kubectl --context kind-production-lab -n boutique get service frontend
kubectl --context kind-production-lab -n boutique get endpointslices
kubectl --context kind-production-lab -n boutique run dns-demo --image=busybox:1.36 --restart=Never --rm -i -- nslookup frontend.boutique.svc.cluster.local
kubectl --context kind-production-lab apply -f class-02/manifests/01-gatewayclass.yaml
kubectl --context kind-production-lab apply -f class-02/manifests/02-gateway.yaml
kubectl --context kind-production-lab apply -f class-02/manifests/03-frontend-route.yaml
kubectl --context kind-production-lab -n boutique get gateway,httproute
```

Wait for the Gateway to be programmed and inspect route conditions with describe. Find the generated proxy Service and forward it locally.

```bash
ENVOY_SERVICE=$(kubectl --context kind-production-lab -n envoy-gateway-system get svc -l gateway.envoyproxy.io/owning-gateway-namespace=boutique,gateway.envoyproxy.io/owning-gateway-name=boutique-gateway -o jsonpath='{.items[0].metadata.name}')
kubectl --context kind-production-lab -n envoy-gateway-system port-forward "service/$ENVOY_SERVICE" 8888:80
```

Open http://localhost:8888 in a browser. Keep the forwarding terminal open.

## Weighted routing

In another terminal, apply the two example versions and their route.

```bash
kubectl --context kind-production-lab apply -f class-02/manifests/04-versions.yaml
kubectl --context kind-production-lab -n boutique wait --for=condition=Available deployment/version-stable deployment/version-canary --timeout=180s
kubectl --context kind-production-lab apply -f class-02/manifests/05-split-route.yaml
kubectl --context kind-production-lab -n boutique describe httproute version-split
for request_index in {1..100}; do curl -s http://localhost:8888/version; done | sort | uniq -c
```

Expect roughly nine stable responses per canary response over many requests. The weights are relative and a small sample can vary. The more specific /version route takes precedence over the storefront route.

## Cleanup

Stop port forwarding with Ctrl+C. Remove the lab routes and examples before uninstalling the controller if you no longer need it.

```bash
kubectl --context kind-production-lab delete -f class-02/manifests/05-split-route.yaml
kubectl --context kind-production-lab delete -f class-02/manifests/04-versions.yaml
kubectl --context kind-production-lab delete -f class-02/manifests/03-frontend-route.yaml
kubectl --context kind-production-lab delete -f class-02/manifests/02-gateway.yaml
kubectl --context kind-production-lab delete -f class-02/manifests/01-gatewayclass.yaml
helm --kube-context kind-production-lab uninstall eg -n envoy-gateway-system
```

The chart's CRDs may remain after uninstall. Keep Boutique running for Class 03.

## Teaching materials

- [Instructor notes](instructor-notes.md)
- [Student worksheet](worksheet.md)
- [Manifests](manifests/)

## References

- [Gateway API traffic splitting](https://gateway-api.sigs.k8s.io/guides/user-guides/traffic-splitting/)
- [Envoy Gateway quickstart](https://gateway.envoyproxy.io/latest/tasks/quickstart/)

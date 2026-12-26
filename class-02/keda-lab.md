# Class 02 · KEDA event scaling lab

Run this exercise in the Class 02 demonstration block. KEDA scales a worker using the length of a Redis list. The queue is separate from Boutique's cart Redis.

## Install KEDA

From the repository root, install the KEDA chart in the kind cluster.

```bash
helm repo add kedacore https://kedacore.github.io/charts
helm repo update
helm --kube-context kind-production-lab install keda kedacore/keda --version 2.18.0 --namespace keda --create-namespace
kubectl --context kind-production-lab -n keda rollout status deployment/keda-operator --timeout=300s
```

## Deploy the queue and worker

```bash
kubectl --context kind-production-lab apply -f class-02/manifests/keda/00-namespace.yaml
kubectl --context kind-production-lab apply -f class-02/manifests/keda/01-redis.yaml
kubectl --context kind-production-lab -n queue-lab rollout status deployment/queue-redis
kubectl --context kind-production-lab apply -f class-02/manifests/keda/02-worker.yaml
kubectl --context kind-production-lab apply -f class-02/manifests/keda/03-scaledobject.yaml
kubectl --context kind-production-lab -n queue-lab get scaledobject,hpa,deploy
```

The worker starts at zero replicas. KEDA observes the queue and creates an HPA for scaling above zero.

## Add work

Run this in one terminal.

```bash
kubectl --context kind-production-lab -n queue-lab exec deployment/queue-redis -- sh -c 'for i in $(seq 1 100); do redis-cli RPUSH jobs "job-$i" > /dev/null; done'
```

In another terminal, observe the queue and replicas.

```bash
kubectl --context kind-production-lab -n queue-lab get deployment,hpa,pods -w
kubectl --context kind-production-lab -n queue-lab exec deployment/queue-redis -- redis-cli LLEN jobs
kubectl --context kind-production-lab -n queue-lab logs -l app=queue-worker --tail=20
```

Stop the watch with Ctrl+C. The desired replica count depends on queue length and the target of five items per replica, capped at five replicas. Scaling takes time and the queue can drain between observations. After the queue empties, KEDA returns the worker to zero after the cooldown and controller processing time.

## Discussion

Compare this event trigger with the CPU HPA from Class 01. Ask what happens when the queue grows while CPU usage is low. This example removes an item before processing it, so a worker failure can lose that item. Production queue consumers need an appropriate acknowledgement and retry design.

## Cleanup

```bash
kubectl --context kind-production-lab delete -f class-02/manifests/keda/03-scaledobject.yaml
kubectl --context kind-production-lab delete -f class-02/manifests/keda/00-namespace.yaml
helm --kube-context kind-production-lab uninstall keda --namespace keda
```

## References

- [KEDA 2.18 deployment guide](https://keda.sh/docs/2.18/deploy/)
- [Redis list scaler](https://keda.sh/docs/2.18/scalers/redis-lists/)

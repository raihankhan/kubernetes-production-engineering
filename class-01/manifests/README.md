# Class 01 manifests

- `namespace.yaml` creates the lab namespace.
- `boutique/` contains one file per application component. The cart file also contains Redis.
- `config-demo.yaml`, `probe-demo.yaml` and `hpa-demo.yaml` are separate exercises described in the [Class 01 guide](../README.md).

From the repository root, create the namespace and apply the application files.

```bash
kubectl --context kind-production-lab apply -f class-01/manifests/namespace.yaml
kubectl --context kind-production-lab -n boutique apply -f class-01/manifests/boutique/
```

For a step-by-step demonstration, apply individual files in the order shown in the Class 01 guide.

The application manifests originate from [Google’s Online Boutique](https://github.com/GoogleCloudPlatform/microservices-demo/tree/main/kubernetes-manifests) and retain their copyright notices and [Apache 2.0 license](boutique/LICENSE). Image placeholders have been replaced with the public image references from Google’s release bundle, using version `v0.10.7` for the application images.

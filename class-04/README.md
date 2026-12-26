# Class 04 · AI assisted platform operations

60 minutes · Continue from the Boutique lab. This exercise runs a model and a tool calling agent inside kind.

## Outcomes

Explain the model, agent and tool loop. Run an agent against a workload status snapshot, inspect its tool calls and compare its summary with Kubernetes state. The agent has two functions that read the snapshot.

## Prepare before class

This lab uses Ollama and Qwen3. Model download and inference can take several minutes on CPU. Allocate additional Docker memory if needed. Model files live in an emptyDir and must be pulled again after the Ollama Pod is replaced.

```bash
kubectl --context kind-production-lab apply -f class-04/manifests/00-namespace.yaml
kubectl --context kind-production-lab apply -f class-04/manifests/01-ollama.yaml
kubectl --context kind-production-lab -n ai-lab rollout status deployment/ollama --timeout=300s
kubectl --context kind-production-lab -n ai-lab exec deployment/ollama -- ollama pull qwen3:1.7b
```

Create the code and example snapshot ConfigMaps from the files students can inspect in this directory.

```bash
kubectl --context kind-production-lab -n ai-lab create configmap agent-code --from-file=agent.py=class-04/agent/agent.py --dry-run=client -o yaml | kubectl --context kind-production-lab apply -f -
kubectl --context kind-production-lab -n ai-lab create configmap workload-snapshot --from-file=deployments.json=class-04/examples/deployments.json --dry-run=client -o yaml | kubectl --context kind-production-lab apply -f -
```

## Run the agent

```bash
kubectl --context kind-production-lab apply -f class-04/manifests/02-agent-job.yaml
kubectl --context kind-production-lab -n ai-lab logs -f job/workload-agent
```

Look for tool calls followed by the answer. The example snapshot contains one checkout replica short of its desired count. Model wording and tool choices can vary.

## Use current lab workload status

Export a fresh status snapshot and replace the example ConfigMap. The helper keeps deployment names, replica counts and condition summaries.

```bash
kubectl --context kind-production-lab -n boutique get deployments -o json | python3 class-04/agent/snapshot.py > /tmp/boutique-deployments.json
kubectl --context kind-production-lab -n ai-lab create configmap workload-snapshot --from-file=deployments.json=/tmp/boutique-deployments.json --dry-run=client -o yaml | kubectl --context kind-production-lab apply -f -
kubectl --context kind-production-lab -n ai-lab delete job workload-agent
kubectl --context kind-production-lab apply -f class-04/manifests/02-agent-job.yaml
kubectl --context kind-production-lab -n ai-lab logs -f job/workload-agent
```

The snapshot represents the time of export. Compare the answer with the saved JSON and current deployment status. To change the question, edit QUESTION in the Job manifest and recreate the Job.

## Architecture

```mermaid
flowchart LR
    S[Workload snapshot] --> A[Agent Job]
    A --> M[Ollama model]
    M --> A
    A --> T[Snapshot functions]
    T --> A
    A --> O[Job logs]
```

## Troubleshooting

Check the Ollama Pod and Job logs if the model request fails. Confirm the model was pulled into the running Pod. If the model responds without calling a tool, inspect the prompt and repeat the Job. A small model can omit or misinterpret evidence.

## Cleanup

```bash
kubectl --context kind-production-lab delete -f class-04/manifests/02-agent-job.yaml
kubectl --context kind-production-lab delete -f class-04/manifests/01-ollama.yaml
kubectl --context kind-production-lab delete -f class-04/manifests/00-namespace.yaml
```

## Teaching materials

- [Instructor notes](instructor-notes.md)
- [Student worksheet](worksheet.md)
- [Manifests](manifests/)
- [Agent source](agent/)

## References

- [Ollama tool calling](https://docs.ollama.com/capabilities/tool-calling)
- [Ollama chat API](https://docs.ollama.com/api/chat)
- [Kagent quickstart](https://kagent.dev/docs/kagent/latest/quickstart/) describes a separate agent platform and its cluster requirements.

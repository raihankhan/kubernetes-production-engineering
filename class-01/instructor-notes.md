# Class 01 · Instructor notes

## Preparation

Run the setup scripts before recording and confirm the storefront loads. Pull the demo images by rehearsing the example deployment and rollout. Check available memory and keep a terminal for port forwarding. The optional HPA needs Metrics Server and resource metrics.

## Talking points

- **Architecture** — kind nodes are containers on one Mac. A local cluster shares the host’s resources and does not provide multi-host availability.
- **Reconciliation** — a Deployment creates and manages ReplicaSets. ReplicaSets maintain the desired Pod count.
- **Configuration** — the demo consumes a ConfigMap through environment variables. A new Pod is needed to pick up updated values.
- **Probes** — startup gates the other probes until it succeeds. Readiness affects traffic eligibility. Liveness failures can restart a container.
- **Resources** — requests affect scheduling. CPU limits can throttle and memory limits can lead to OOM termination.
- **Rollouts** — changing the Pod template creates a new revision. Undo restores an earlier template when history is available.

## Discussion prompts

1. Why can a Pod be running while it is unready?
2. What might happen if a CPU request exceeds available node capacity?
3. What changes when a Deployment rolls out a new image?
4. Which evidence would you inspect first when a rollout stalls?

## Optional Bengali narration

“এখানে আমরা kind দিয়ে একটি local cluster ব্যবহার করছি। Deployment desired state ধরে রাখে, আর controller বর্তমান state দেখে সেটিকে মিলিয়ে নেয়। Probe দিয়ে আমরা application কখন traffic নিতে প্রস্তুত এবং কখন restart দরকার তা বুঝতে পারি।”

## Handoff

Leave the `boutique` namespace and application running for the networking class. Remove the isolated demo resources using the cleanup commands in the guide.

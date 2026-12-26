# Class 04 instructor notes

| Minutes | Activity |
| --- | --- |
| 00–10 | Explain model, tools and agent loop |
| 10–20 | Inspect the snapshot and tool definitions |
| 20–35 | Run the Job and follow its tool calls |
| 35–50 | Export current workload status and repeat |
| 50–60 | Compare evidence and discuss review |

## Before recording

Pull the model into Ollama before the session. Run the example Job once and retain its logs for the discussion. CPU inference can take several minutes.

## Narration

The model receives a question and descriptions of two functions. When it requests a function, the agent runs that function against the saved snapshot and returns the result. The loop ends when the model responds or reaches the turn limit.

Ask students which claims are supported by the snapshot. A ready replica count alone cannot explain why a Pod is unready. Refresh the snapshot and compare the answer with the current deployment status.

## If the demo stalls

Inspect Job logs and confirm the model exists in the running Ollama Pod. If the model answers without calling a tool, repeat the Job and compare the output.

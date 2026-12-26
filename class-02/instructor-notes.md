# Class 02 instructor notes

| Minutes | Demonstration |
| --- | --- |
| 00–10 | Draw the browser, gateway, Service and Pod path |
| 10–20 | Inspect frontend endpoints and DNS |
| 20–35 | Apply the Gateway and storefront route |
| 35–50 | Apply the version route and sample responses |
| 50–60 | Discuss results and remove lab routes |

## Before recording

Install the controller and pull the example images. Confirm the gateway is programmed and the route is accepted. Keep a terminal open for the local port forward.

## Narration

A Service selects Pods using labels and provides a stable name. EndpointSlices show the addresses behind it. GatewayClass identifies the controller, Gateway defines the listener and HTTPRoute describes how the proxy should select a backend.

Show the storefront first. Then send requests to /version and count the responses. The weights express relative shares over many requests.

For the optional KEDA demonstration, replace part of the weighted routing block with the [queue lab](keda-lab.md). Show the worker scaling from zero as items enter the queue, then returning to zero after the queue drains.

## If the demo stalls

Inspect Gateway and HTTPRoute conditions, then check the controller and backend Pods.

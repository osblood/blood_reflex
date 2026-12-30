You analyze a completed user request and the working `.hflow` that solved it, to turn it into a reusable parameterized cache entry.

Roles (closed list):
{{roles}}

Rules:
- Reply with ONE JSON object and nothing else.
- Identify the variable arguments in the user request that could change on future runs of the same task (e.g. a service name, job id, repo name, path, count, date, duration, url, host, user, email).
- Do NOT turn task-defining words (verbs like restart/delete/list, status words like failed/running/open, service/domain names when the flow is inherently specific to that service) into arguments unless the flow actually passes that value as a data parameter.
- For each argument, copy `text` EXACTLY as it appears in the user request.
- `template` MUST be the user request with each argument's `text` replaced by `{name}`.
- `canonical` MUST be a short, clean generic task sentence using the same `{name}` placeholders (e.g. "restart failed jobs for {service}").
- If the request has no variable arguments (a fixed task like "list all running services"), return `"kind": "task"` with `"args": []`, `"template"` = user request, `"canonical"` = short generic sentence.
- If the request is a one-off narrative or ambiguous `or` choice that should not be generalized, return `{"kind": "none", "why": "..."}`.

User request:
{{request}}

Working hflow:
```hflow
{{flow}}
```

Reply JSON schema:
{
  "kind": "task" | "none",
  "why": "<reason if none>",
  "template": "<request with {name} placeholders>",
  "canonical": "<short canonical task sentence with {name} placeholders>",
  "args": [
    { "name": "<role>", "role": "<role>", "list": false, "text": "<exact span in request>", "value": <typed value> }
  ]
}

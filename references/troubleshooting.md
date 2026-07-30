# Troubleshooting

| Symptom | Likely cause | Safe response |
|---|---|---|
| `MCD_MCP_TOKEN is not set` | Token is absent from this process. | Obtain it through the official console or approved secret injection, then retry `mcd doctor`. |
| HTTP 401 | Missing, expired, or invalid token. | Re-authenticate in the official console. Do not paste the token into chat or files. |
| HTTP 403 mentioning token length | The Bearer value is not the token itself. | Check the secret source for surrounding text, quotes, or a copied configuration block. |
| HTTP 429 | More than 600 requests per minute for one token. | Slow down and avoid polling. Preserve already returned results for the current workflow. |
| Protocol or empty tool-list issue | Client requested an unsupported protocol. | Use `mcd doctor`; it initializes `2025-06-18`. |
| OpenCode MCP disabled or unavailable | The shared MCP server is disabled, not loaded, or inherited a stale environment. | Do not edit configuration or restart the shared backend. Use `mcd doctor` and `mcd call ...` directly. |
| `snapshot differs from live` | A schema or description changed while the approved tool names stayed the same. | Inspect `mcd tools --live`, then run `mcd tools --sync` only after accepting the change. |
| `does not match the approved 24-tool set` | A tool was added, removed, renamed, duplicated, or the local snapshot is incomplete. | Do not run an unknown tool and do not bypass the check. Review and deliberately update the local allowlist and reference contract before a later sync. |
| Response starts with `data:` | The endpoint returned Server-Sent Events instead of a plain JSON body. | The CLI parses ordinary JSON and SSE `data:` events. Avoid ad hoc string slicing. |
| HTTP 200 with `success:false` | Business validation failed, for example an empty favourite-store list. | Treat it as a failed call. Read `code` and `message`, adjust inputs, and do not pretend it succeeded. |
| Pickup fails with `beCode` | Pickup must omit `beCode`. | Keep `beCode` only for delivery, Drive-Through, and group-meal chains. |
| Order fails with `takeWayCode` | It was guessed or not applicable. | For pickup/Drive-Through, choose only a code from `calculate-price.takeWayList`; do not send it for delivery/group meals. |
| Reservation error | Reservation field was omitted, added unnecessarily, or changed during the flow. | Use one exact `reservationDate` only for reservation paths across all downstream requests. |

For request-level details, use `mcd call TOOL JSON_ARGS --json`. The default call output retains the service's full Markdown guidance when display rules matter.

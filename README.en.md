<p align="right">
  <a href="./README.md"><img src="https://img.shields.io/badge/README-中文说明-ff5c4d?style=flat-square" alt="阅读中文说明"></a>
</p>

<p align="center">
  <img src="./assets/release/mcdonald-skill-social-preview.png" alt="mcdonald-skill connects store, menu, coupon, points, and ordering workflows on demand" width="100%">
</p>

<h1 align="center">mcdonald-skill</h1>

<p align="center"><strong>McDonald's China MCP, with operational guardrails.</strong></p>

<p align="center">
  An Agent Skill for discovering stores and meals, using coupons and points,<br>
  and guiding pickup, delivery, Drive-Through, group-meal, and points-mall orders.
</p>

<p align="center">
  <a href="#quickstart"><img src="https://img.shields.io/badge/skills.sh-nxxxsooo%2Fmcdonald--skill-111418" alt="Install with skills.sh"></a>
  <a href="https://github.com/nxxxsooo/mcdonald-skill/releases/latest"><img src="https://img.shields.io/github/v/release/nxxxsooo/mcdonald-skill?color=ff5c4d" alt="Latest release"></a>
  <a href="https://github.com/nxxxsooo/mcdonald-skill/actions/workflows/validate.yml"><img src="https://github.com/nxxxsooo/mcdonald-skill/actions/workflows/validate.yml/badge.svg" alt="Validation status"></a>
  <a href="./LICENSE"><img src="https://img.shields.io/badge/license-personal_non--commercial-111418" alt="Personal non-commercial license"></a>
</p>

> [!IMPORTANT]
> This is an unofficial, personal, non-commercial integration. It is not affiliated with, sponsored by, authorized by, or endorsed by McDonald's or its affiliates. The [McDonald's China MCP service](https://mcp.mcd.cn) is official; this Skill is not.

## Why I built this

I did not build this to replace the official MCP. I wanted a lighter, more adaptable way for agents to use it.

- **Use context deliberately.** In hosts that register every MCP tool schema up front, enabling a server can place its entire tool surface in the working context. Here that means 24 tools, even when a request needs only one menu or nutrition query. The exact cost varies by host and caching strategy, but unused schemas still compete with the conversation and task material.
- **Load capability on demand.** Agent Skills use progressive disclosure: only compact metadata is always visible, the operating instructions load when the Skill triggers, and detailed workflows or exact schemas are read only when needed. The agent can use hosted `mcd-mcp` tools when they are available or fall back to the bundled CLI when they are not.
- **Make room for personal preferences.** Local Skill overlays or project instructions can add preferred channels, result ordering, dietary preferences, and confirmation style without forking the official server or publishing owner-specific data in this repository.

The official MCP remains the source of live data and real account actions. **mcdonald-skill supplies the operating layer around it:** it carries identifiers through multi-step flows, converts prices for presentation, matches coupons to the selected order, requires explicit confirmation before writes, and keeps the execution path replaceable.

## Requirements

- An Agent Skills-compatible host and `npx`.
- Python 3.11 or later when using the bundled CLI fallback.
- A token from the [official MCP console](https://open.mcd.cn/mcp) for live service access. Offline tool discovery and schema inspection do not require one.

The `skills` command below is an npm-hosted installer. The Skill source comes from this GitHub repository.

## Quickstart

1. Install the Skill:

   ```bash
   npx skills@latest add nxxxsooo/mcdonald-skill
   ```

2. Obtain a token from the [official MCP console](https://open.mcd.cn/mcp), then inject it into the current shell without echoing or storing it:

   ```bash
   # zsh
   read -r -s "MCD_MCP_TOKEN?MCD MCP token: "; printf '\n'; export MCD_MCP_TOKEN

   # bash
   read -r -s -p "MCD MCP token: " MCD_MCP_TOKEN; printf '\n'; export MCD_MCP_TOKEN
   ```

3. Ask your agent in natural language:

   > Use the mcdonald skill to find nearby pickup stores and show me the burger menu. Do not place an order.

   > Use the mcdonald skill to check my points balance and show what food vouchers I can redeem. Do not redeem anything yet.

> [!TIP]
> Naming `mcdonald` explicitly is the most reliable trigger across Claude Code, Codex, and other Agent Skills-compatible hosts. The agent should investigate read-only choices immediately and pause for confirmation before any account-changing action.

When the session is over, clear the short-lived token:

```bash
unset MCD_MCP_TOKEN
```

## What it can do

| Goal | Supported workflows |
| --- | --- |
| Discover | Campaign calendar, nutrition, nearby stores, delivery stores, menus, meal details, and current service time |
| Save | Available offers, owned coupons, store-eligible coupons, coupon claiming, and points balance |
| Order food | Pickup, McDelivery, Drive-Through, and group-meal flows from location selection through price calculation and order creation |
| Use the points mall | Browse products, inspect exact SKUs, redeem food vouchers or physical goods, and check mall orders |
| Track orders | List food orders and inspect an individual order's status |
| Troubleshoot access | Token checks, protocol negotiation, schema inspection, live-contract comparison, and 401/429 guidance |

The Skill does not support other delivery platforms or McDonald's services outside mainland China.

## How it works

```mermaid
flowchart LR
    A["You"] --> B["Agent host"]
    B --> C["mcdonald Skill"]
    C --> D{"mcd-mcp loaded?"}
    D -->|"Yes"| E["Hosted MCP tools"]
    D -->|"No"| F["Bundled mcd CLI"]
    E --> G["Official McDonald's China MCP service"]
    F --> G
    C --> H["Workflow and write-safety rules"]
```

The hosted tools are preferred when available. The bundled CLI speaks to the same official service directly and uses the checked-in tool-contract snapshot for offline discovery and schema inspection.

## Safety model

Most tools are read-only. Four can change external state:

- `auto-bind-coupons` claims currently available coupons.
- `delivery-create-address` writes a personal delivery address.
- `create-order` creates a real food order.
- `mall-create-order` creates a real points-mall order or redemption.

Before any write, the agent must explain the effect and receive explicit confirmation. Before a food order, it must also calculate the price and restate the store, items, quantities, coupons, and payable amount. The CLI rejects guarded writes before reading the token or making a network request unless `--confirm-write` is present; the flag records confirmation but never replaces it.

No token, user data, order data, address, phone number, payment data, or personal account information is bundled in this repository. Keep those values out of prompts, source files, `.env` files, issues, and logs. See [Token onboarding](./references/onboarding.md) and [Troubleshooting](./references/troubleshooting.md).

## CLI fallback

From the installed Skill directory, where `SKILL.md` is present:

```bash
./scripts/mcd doctor
./scripts/mcd tools
./scripts/mcd schema query-meals
./scripts/mcd call now-time-info --json
```

`tools` and `schema` use the checked-in snapshot and require neither a token nor network access. `doctor` and live calls require `MCD_MCP_TOKEN`. The CLI reads the token only from the environment and never prints or stores it.

The optional global `mcd` command is a convenience symlink, not a requirement:

```bash
mkdir -p "$HOME/.local/bin"
ln -sf "$PWD/scripts/mcd" "$HOME/.local/bin/mcd"
mcd tools
```

Ensure `$HOME/.local/bin` is on `PATH`, or keep using `./scripts/mcd`.

## The 24 approved tools

| Group | Tools |
| --- | --- |
| Time, campaigns, nutrition | `now-time-info`, `campaign-calendar`, `list-nutrition-foods` |
| Nearby and delivery locations | `query-nearby-stores`, `delivery-query-addresses`, `delivery-create-address`, `delivery-query-stores` |
| Menu and pricing | `query-meals`, `query-meal-detail`, `calculate-price`, `query-meal-assistance` |
| Coupons | `available-coupons`, `auto-bind-coupons`, `query-my-coupons`, `query-store-coupons` |
| Points mall | `query-my-account`, `mall-points-products`, `mall-product-detail`, `mall-create-order`, `mall-order-list`, `mall-order-detail` |
| Food orders | `create-order`, `order-list`, `query-order` |

Exact descriptions and schemas live in [`references/tools.json`](./references/tools.json). Use `./scripts/mcd schema TOOL` whenever a field matters, and read [Workflows](./references/workflows.md) before planning an order or redemption.

## Update

Installed copies do not automatically follow repository commits or GitHub releases. Update a global installation deliberately:

```bash
npx skills@latest update mcdonald -g -y
```

Use `-p` instead of `-g` for a project-scoped installation. Here, `@latest` selects the latest `skills` CLI; the Skill content still comes from this repository.

## Repository guide

| Path | Purpose |
| --- | --- |
| [`SKILL.md`](./SKILL.md) | Agent-facing workflow, routing, and safety instructions |
| [`references/workflows.md`](./references/workflows.md) | Complete read, order, and redemption flows |
| [`references/tools.md`](./references/tools.md) | Cross-call identifiers, price units, customization, and presentation rules |
| [`references/tools.json`](./references/tools.json) | Pinned 24-tool contract snapshot |
| [`references/onboarding.md`](./references/onboarding.md) | Token setup and MCP-disabled operation |
| [`references/troubleshooting.md`](./references/troubleshooting.md) | Authentication, protocol, rate-limit, and business-error diagnosis |
| [`scripts/mcd`](./scripts/mcd) | Standalone Python CLI fallback |
| [`evals/evals.json`](./evals/evals.json) | Representative Agent Skill evaluation scenarios |

## Validation

The repository tests are offline and deterministic. They do not read a live token, call the MCP service, or perform a write:

```bash
python3 -m py_compile scripts/mcd tests/test_mcd.py
python3 -m unittest discover -s tests -v
```

GitHub Actions runs the same checks on every push and pull request.

## Scope and license

This public source tree was scrubbed of secrets, internal hosts and IP addresses, password-manager references, local filesystem paths, and personal owner mappings. Do not add them to issues, examples, tests, snapshots, or documentation.

The repository is available under the [McDonald's China MCP Skill Personal Non-Commercial License](./LICENSE). McDonald's names, marks, and logos belong to their respective owners; this repository grants no trademark rights. See [NOTICE.md](./NOTICE.md) for the complete attribution and non-affiliation notice.

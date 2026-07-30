# McDonald's China MCP Skill

This repository is an unofficial, personal, non-commercial Agent Skill for using the official McDonald's China MCP service. It is not affiliated with, sponsored by, authorized by, or endorsed by McDonald's or its affiliates. The MCP service is official; this Skill is not.

No logos, brand assets, tokens, user data, order data, addresses, phone numbers, or personal account information are bundled in this repository. See [NOTICE.md](NOTICE.md) and [LICENSE](LICENSE).

## Public Scrub

This source release was prepared for public distribution without secrets, internal hosts or IP addresses, password-manager references, local filesystem paths, or personal owner mappings. Do not add any of those materials to issues, examples, tests, snapshots, or documentation.

## What You Need

- A supported Agent Skills host and `npx`.
- Python 3.11 or later for the CLI fallback.
- A McDonald's China MCP token obtained from the official console, only when you need live MCP access.

The `skills` command below is an npm-hosted installer. The Skill source is this GitHub repository.

## Install and Update

First install:

```bash
npx skills@latest add nxxxsooo/mcdonald-skill
```

Update an existing global installation:

```bash
npx skills@latest update mcdonald -g -y
```

Installed copies do not update automatically when this repository changes. Run the update command deliberately.

## Token Onboarding

1. Open the official console at https://open.mcd.cn/mcp, sign in, activate the MCP service, accept its applicable terms, and obtain a token.
2. Keep the token in the current process environment only. Do not paste it into a prompt, command argument, shell history, source file, `.env` file, issue, or chat.
3. Use a silent shell read or password-manager environment injection. Never record the token in this repository.

```bash
# bash
read -r -s -p "MCD MCP token: " MCD_MCP_TOKEN; printf '\n'; export MCD_MCP_TOKEN

# zsh
read -r -s "MCD_MCP_TOKEN?MCD MCP token: "; printf '\n'; export MCD_MCP_TOKEN
```

After all work is complete, clear the short-lived value:

```bash
unset MCD_MCP_TOKEN
```

Full onboarding and troubleshooting guidance is in [references/onboarding.md](references/onboarding.md) and [references/troubleshooting.md](references/troubleshooting.md).

## Use the MCP or CLI Fallback

Prefer the `mcd-mcp` tools when your Agent host has loaded them. If the MCP is disabled, unavailable, or has not inherited the environment, use the bundled CLI.

The optional `mcd` command is only a convenience symlink. It is not required. From the installed Skill directory, where `SKILL.md` is present, use the Skill-relative fallback:

```bash
./scripts/mcd tools
./scripts/mcd schema query-meals
./scripts/mcd call now-time-info --json
```

To create an optional user-local command while you are in that same Skill directory:

```bash
mkdir -p "$HOME/.local/bin"
ln -sf "$PWD/scripts/mcd" "$HOME/.local/bin/mcd"
mcd tools
```

Ensure `$HOME/.local/bin` is on your `PATH` before relying on the optional symlink. Without it, continue to use `./scripts/mcd` or the full path to `scripts/mcd`.

## Safe Examples

The following commands are read-only. `tools` and `schema` use the checked-in contract snapshot and do not require a token or network access. The time call requires a token and contacts the official service, but it does not change account state.

```bash
./scripts/mcd tools
./scripts/mcd schema now-time-info
./scripts/mcd call now-time-info --json
```

Run `./scripts/mcd doctor` only after safely injecting `MCD_MCP_TOKEN`. It reports token presence, negotiated protocol, and tool count without printing the token.

## Write Confirmation

Four tools can change external state: `auto-bind-coupons`, `create-order`, `delivery-create-address`, and `mall-create-order`.

Before any one of them, the agent must show the relevant effect and receive an explicit confirmation from the user. For food orders, it must first calculate the price and restate the store, items, quantities, coupons, and payable amount. The CLI rejects every guarded write before reading a token or making a network request unless `--confirm-write` is present. That flag records confirmation; it never substitutes for user confirmation.

Never use `--confirm-write` for a read-only request, and never use it merely to test the Skill.

## 24 Tool Capability Groups

The 24 approved tool contracts are grouped below. Exact live descriptions and schemas are stored in [references/tools.json](references/tools.json); use `./scripts/mcd schema TOOL` when a field matters.

| Group | Tools |
| --- | --- |
| Time, campaigns, nutrition | `now-time-info`, `campaign-calendar`, `list-nutrition-foods` |
| Nearby and delivery locations | `query-nearby-stores`, `delivery-query-addresses`, `delivery-create-address`, `delivery-query-stores` |
| Menu and pricing | `query-meals`, `query-meal-detail`, `calculate-price`, `query-meal-assistance` |
| Coupons | `available-coupons`, `auto-bind-coupons`, `query-my-coupons`, `query-store-coupons` |
| Points mall | `query-my-account`, `mall-points-products`, `mall-product-detail`, `mall-create-order`, `mall-order-list`, `mall-order-detail` |
| Food orders | `create-order`, `order-list`, `query-order` |

Read [references/workflows.md](references/workflows.md) before planning an order or redemption flow. The Service's own terms, account requirements, and operational rules always apply.

## Validation

The repository's tests are offline and deterministic. They never use a live token, invoke the MCP service, or make a write request.

```bash
python3 -m py_compile scripts/mcd tests/test_mcd.py
python3 -m unittest discover -s tests -v
```

## 中文说明

### 定位与边界

本仓库是连接麦当劳中国官方 MCP 服务的非官方个人非商业 Agent Skill，不隶属于、未获授权于、未受赞助于，也未得到麦当劳或其关联方背书。MCP 服务是官方服务；本 Skill 不是官方产品。

仓库不包含 logo、品牌素材、token、用户数据、订单数据、地址、手机号或个人账户信息。请阅读 [NOTICE.md](NOTICE.md) 和 [LICENSE](LICENSE)。

### 公开前脱敏

本次源码发布已清除秘密、内网主机或 IP、密码管理器引用、本地文件路径和个人所有者映射。请勿将这些内容加入 Issue、示例、测试、快照或文档。

### 前置条件

- 支持 Agent Skills 的宿主环境与 `npx`。
- CLI 回退需要 Python 3.11 或更高版本。
- 仅在访问实时 MCP 时，才需要通过官方控制台申请的麦当劳中国 MCP token。

下面的 `skills` 是 npm 提供的安装器；Skill 源码来自此 GitHub 仓库。

### 安装与更新

首次安装：

```bash
npx skills@latest add nxxxsooo/mcdonald-skill
```

更新已有的全局安装：

```bash
npx skills@latest update mcdonald -g -y
```

已安装副本不会随仓库变更自动更新，请主动执行更新命令。

### Token 安全接入

1. 打开官方控制台 https://open.mcd.cn/mcp，登录并开通 MCP 服务，接受适用条款后获取 token。
2. token 只放入当前进程环境变量，不要粘贴到提示词、命令参数、shell 历史、源文件、`.env`、Issue 或聊天记录。
3. 使用静默 shell 输入或密码管理器注入环境变量，不在仓库中记录 token。

```bash
# bash
read -r -s -p "MCD MCP token: " MCD_MCP_TOKEN; printf '\n'; export MCD_MCP_TOKEN

# zsh
read -r -s "MCD_MCP_TOKEN?MCD MCP token: "; printf '\n'; export MCD_MCP_TOKEN
```

完成后清除短期环境变量：

```bash
unset MCD_MCP_TOKEN
```

完整说明见 [references/onboarding.md](references/onboarding.md) 与 [references/troubleshooting.md](references/troubleshooting.md)。

### MCP 与 CLI 回退

优先使用宿主已加载的 `mcd-mcp` 工具。若 MCP 被禁用、不可用或未继承环境变量，请使用随 Skill 提供的 CLI。

全局 `mcd` 命令只是可选的便利软链接，不是前提。在安装后 Skill 目录中，也就是含有 `SKILL.md` 的目录，直接使用相对路径：

```bash
./scripts/mcd tools
./scripts/mcd schema query-meals
./scripts/mcd call now-time-info --json
```

若希望创建可选的用户级命令，可在同一 Skill 目录执行：

```bash
mkdir -p "$HOME/.local/bin"
ln -sf "$PWD/scripts/mcd" "$HOME/.local/bin/mcd"
mcd tools
```

请先确认 `$HOME/.local/bin` 在 `PATH` 中。没有软链接时，继续使用 `./scripts/mcd` 或 `scripts/mcd` 的完整路径即可。

### 安全示例与写入确认

以下命令均为只读。`tools` 与 `schema` 使用仓库中的契约快照，不需要 token 或网络；查询服务时间需要 token 并访问官方服务，但不会改变账户状态。

```bash
./scripts/mcd tools
./scripts/mcd schema now-time-info
./scripts/mcd call now-time-info --json
```

安全注入 `MCD_MCP_TOKEN` 后，可执行 `./scripts/mcd doctor`。它只报告 token 是否存在、协商协议和工具数量，不会输出 token。

`auto-bind-coupons`、`create-order`、`delivery-create-address` 与 `mall-create-order` 会改变外部状态。执行前必须向用户说明影响并获得明确确认。食品订单还必须先算价，并复述门店、餐品、数量、优惠券和应付金额。缺少 `--confirm-write` 时，CLI 会在读取 token 或联网前拒绝所有这四类写操作；该参数只记录确认，不能替代用户确认。

不要为只读请求使用 `--confirm-write`，也不要用写操作测试本 Skill。

### 24 个工具能力分组

24 个批准工具的分组与英文部分一致。实时描述和 schema 以 [references/tools.json](references/tools.json) 为准；字段有疑问时执行 `./scripts/mcd schema TOOL`。规划点餐或积分兑换前，请阅读 [references/workflows.md](references/workflows.md)。官方服务条款、账户要求与运营规则始终优先适用。

### 离线验证

仓库测试完全离线且可重复，不会读取真实 token、调用 MCP 服务或发起写操作：

```bash
python3 -m py_compile scripts/mcd tests/test_mcd.py
python3 -m unittest discover -s tests -v
```

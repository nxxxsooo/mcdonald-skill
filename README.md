<p align="right">
  <a href="./README.en.md"><img src="https://img.shields.io/badge/README-English-111418?style=flat-square" alt="Read in English"></a>
</p>

<p align="center">
  <img src="./assets/release/mcdonald-skill-social-preview.png" alt="mcdonald-skill——按需连接门店、菜单、优惠券、积分与订单工作流" width="100%">
</p>

<h1 align="center">mcdonald-skill</h1>

<p align="center"><strong>麦当劳中国 MCP，加上可执行的工作流与安全护栏。</strong></p>

<p align="center">
  一个能查门店与餐品、使用优惠券与积分，<br>
  并完成到店自取、麦乐送、得来速、企业团餐及麦麦商城流程的 Agent Skill。
</p>

<p align="center">
  <a href="#快速开始"><img src="https://img.shields.io/badge/skills.sh-nxxxsooo%2Fmcdonald--skill-111418" alt="通过 skills.sh 安装"></a>
  <a href="https://github.com/nxxxsooo/mcdonald-skill/releases/latest"><img src="https://img.shields.io/github/v/release/nxxxsooo/mcdonald-skill?color=ff5c4d" alt="最新版本"></a>
  <a href="https://github.com/nxxxsooo/mcdonald-skill/actions/workflows/validate.yml"><img src="https://github.com/nxxxsooo/mcdonald-skill/actions/workflows/validate.yml/badge.svg" alt="验证状态"></a>
  <a href="./LICENSE"><img src="https://img.shields.io/badge/license-personal_non--commercial-111418" alt="个人非商业许可证"></a>
</p>

> [!IMPORTANT]
> 这是非官方的个人非商业集成，不隶属于、未获授权于、未受赞助于，也未得到麦当劳或其关联方背书。[麦当劳中国 MCP 服务](https://mcp.mcd.cn)是官方服务；本 Skill 不是官方产品。

## 为什么做它

我做这个项目，不是为了重做官方 MCP，而是希望 Agent 能以更轻、更灵活的方式使用它。

- **让上下文用在真正需要的地方。** 有些宿主会在启用 MCP 时预先注册全部工具描述与 schema。对这个服务来说，即使只查一次菜单或营养信息，也可能让 24 个工具的完整表面进入工作上下文。具体开销取决于宿主和缓存策略，但未使用的 schema 仍会与对话和任务材料争夺上下文。
- **按需加载，灵活执行。** Agent Skills 采用渐进式披露：常驻的只有精简元数据，触发后才加载操作指令，详细工作流与准确 schema 只在需要时读取。宿主已加载 `mcd-mcp` 时直接使用官方工具；没有加载时，则切换到随附 CLI。
- **方便加入个人偏好。** 可以通过本地 Skill overlay 或项目指令增加默认渠道、结果排序、饮食偏好和确认节奏，不必修改官方服务，也无需把个人专属数据发布到这个仓库。

官方 MCP 仍然负责实时数据与真实账户操作。**mcdonald-skill 提供的是它周围的操作层：**让标识贯穿多步流程，正确展示金额，使优惠券匹配当前订单，对写操作要求明确确认，并让执行路径可以替换。

## 前置条件

- 支持 Agent Skills 的宿主环境与 `npx`。
- 使用随附 CLI 回退时，需要 Python 3.11 或更高版本。
- 访问实时服务时，需要从[官方 MCP 控制台](https://open.mcd.cn/mcp)获取 token。离线查看工具与 schema 不需要 token。

下面的 `skills` 是 npm 提供的安装器；Skill 源码来自此 GitHub 仓库。

## 快速开始

1. 安装 Skill：

   ```bash
   npx skills@latest add nxxxsooo/mcdonald-skill
   ```

2. 从[官方 MCP 控制台](https://open.mcd.cn/mcp)获取 token，再以不回显、不落盘的方式注入当前 shell：

   ```bash
   # zsh
   read -r -s "MCD_MCP_TOKEN?MCD MCP token: "; printf '\n'; export MCD_MCP_TOKEN

   # bash
   read -r -s -p "MCD MCP token: " MCD_MCP_TOKEN; printf '\n'; export MCD_MCP_TOKEN
   ```

3. 直接用自然语言告诉 Agent：

   > 使用 mcdonald skill 查找附近支持到店自取的门店，并展示汉堡菜单。不要下单。

   > 使用 mcdonald skill 查询我的积分，以及可以兑换的餐品券。先不要兑换。

> [!TIP]
> 在 Claude Code、Codex 及其他兼容 Agent Skills 的宿主中，直接点名 `mcdonald` 是最可靠的触发方式。Agent 应立即完成只读调查，但在任何会改变账户状态的操作前暂停并请求确认。

会话结束后，清除短期 token：

```bash
unset MCD_MCP_TOKEN
```

## 能做什么

| 目标 | 支持的工作流 |
| --- | --- |
| 发现 | 活动日历、营养信息、附近门店、配送门店、菜单、餐品详情与当前服务时间 |
| 优惠 | 可领优惠、我的券、当前门店可用券、领券与积分余额 |
| 餐品点单 | 到店自取、麦乐送、得来速和企业团餐，从选择位置到算价与创建订单 |
| 麦麦商城 | 浏览商品、查看准确 SKU、兑换餐品券或实物商品，以及查询商城订单 |
| 追踪订单 | 查询餐品订单列表与单笔订单状态 |
| 接入排障 | token 检查、协议协商、schema 查看、实时契约比较，以及 401／429 指引 |

本 Skill 不支持其他外卖平台，也不支持中国大陆以外的麦当劳服务。

## 工作方式

```mermaid
flowchart LR
    A["你"] --> B["Agent 宿主"]
    B --> C["mcdonald Skill"]
    C --> D{"已加载 mcd-mcp？"}
    D -->|"是"| E["远程 MCP 工具"]
    D -->|"否"| F["随附 mcd CLI"]
    E --> G["麦当劳中国官方 MCP 服务"]
    F --> G
    C --> H["工作流与写操作安全规则"]
```

宿主已加载工具时优先使用远程 MCP。随附 CLI 会直接访问同一个官方服务，并使用仓库内固定的工具契约快照完成离线工具发现与 schema 查看。

## 安全模型

大多数工具都是只读操作。以下四个工具会改变外部状态：

- `auto-bind-coupons`：领取当前可领的优惠券。
- `delivery-create-address`：写入个人配送地址。
- `create-order`：创建真实餐品订单。
- `mall-create-order`：创建真实麦麦商城订单或积分兑换。

任何写操作之前，Agent 都必须说明影响并获得明确确认。创建餐品订单前，还必须先算价，再复述门店、餐品、数量、所用优惠券和应付金额。缺少 `--confirm-write` 时，CLI 会在读取 token 或发起网络请求之前拒绝受保护的写操作；这个参数只记录已经得到的确认，不能替代用户确认。

仓库不包含 token、用户数据、订单数据、地址、手机号、支付数据或个人账户信息。不要把这些值放入提示词、源文件、`.env`、Issue 或日志。详见 [Token 接入](./references/onboarding.md)和[故障排查](./references/troubleshooting.md)。

## CLI 回退

在安装后的 Skill 目录中，也就是含有 `SKILL.md` 的目录，执行：

```bash
./scripts/mcd doctor
./scripts/mcd tools
./scripts/mcd schema query-meals
./scripts/mcd call now-time-info --json
```

`tools` 与 `schema` 使用仓库中的快照，不需要 token 或网络。`doctor` 与实时调用需要 `MCD_MCP_TOKEN`。CLI 只从环境变量读取 token，既不打印，也不保存。

全局 `mcd` 命令只是便利软链接，不是使用前提：

```bash
mkdir -p "$HOME/.local/bin"
ln -sf "$PWD/scripts/mcd" "$HOME/.local/bin/mcd"
mcd tools
```

请确认 `$HOME/.local/bin` 已加入 `PATH`；否则继续使用 `./scripts/mcd`。

## 24 个批准工具

| 分组 | 工具 |
| --- | --- |
| 时间、活动、营养 | `now-time-info`、`campaign-calendar`、`list-nutrition-foods` |
| 附近门店与配送位置 | `query-nearby-stores`、`delivery-query-addresses`、`delivery-create-address`、`delivery-query-stores` |
| 菜单与算价 | `query-meals`、`query-meal-detail`、`calculate-price`、`query-meal-assistance` |
| 优惠券 | `available-coupons`、`auto-bind-coupons`、`query-my-coupons`、`query-store-coupons` |
| 麦麦商城 | `query-my-account`、`mall-points-products`、`mall-product-detail`、`mall-create-order`、`mall-order-list`、`mall-order-detail` |
| 餐品订单 | `create-order`、`order-list`、`query-order` |

准确描述和 schema 保存在 [`references/tools.json`](./references/tools.json)。字段重要时，执行 `./scripts/mcd schema TOOL`；规划点餐或兑换前，请阅读[完整工作流](./references/workflows.md)。

## 更新

已安装副本不会自动跟随仓库提交或 GitHub Release。请主动更新全局安装：

```bash
npx skills@latest update mcdonald -g -y
```

项目级安装请把 `-g` 换成 `-p`。这里的 `@latest` 指最新版 `skills` CLI；Skill 内容仍来自本仓库。

## 仓库导览

| 路径 | 用途 |
| --- | --- |
| [`SKILL.md`](./SKILL.md) | 面向 Agent 的工作流、路由与安全指令 |
| [`references/workflows.md`](./references/workflows.md) | 完整查询、点餐与兑换流程 |
| [`references/tools.md`](./references/tools.md) | 跨调用标识、金额单位、餐品特制与展示规则 |
| [`references/tools.json`](./references/tools.json) | 固定的 24 工具契约快照 |
| [`references/onboarding.md`](./references/onboarding.md) | Token 接入与 MCP 未加载时的操作方式 |
| [`references/troubleshooting.md`](./references/troubleshooting.md) | 鉴权、协议、限流与业务错误诊断 |
| [`scripts/mcd`](./scripts/mcd) | 独立 Python CLI 回退 |
| [`evals/evals.json`](./evals/evals.json) | 代表性的 Agent Skill 评估场景 |

## 离线验证

仓库测试完全离线且可重复，不会读取实时 token、调用 MCP 服务或执行写操作：

```bash
python3 -m py_compile scripts/mcd tests/test_mcd.py
python3 -m unittest discover -s tests -v
```

GitHub Actions 会在每次 push 和 pull request 时执行相同检查。

## 范围与许可证

公开源码已清除秘密、内网主机与 IP、密码管理器引用、本地文件路径和个人所有者映射。请勿把这些内容加入 Issue、示例、测试、快照或文档。

本仓库采用 [McDonald's China MCP Skill Personal Non-Commercial License](./LICENSE)。麦当劳的名称、商标与 logo 归其各自权利人所有；本仓库不授予任何商标权。完整归属与非关联声明见 [NOTICE.md](./NOTICE.md)。

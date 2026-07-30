# Tool Contracts and Data Rules

The exact live descriptions, input schemas, required fields, and output schemas live in [tools.json](tools.json). Query one contract with `mcd schema TOOL`; `--live` checks the endpoint directly. Do not use a stale public README as an authority when it conflicts with the snapshot.

## Shared routing fields

| Route | `beType` | `orderType` | `beCode` |
|---|---:|---:|---|
| Pickup | 1 | 1 | Omit. Supplying it can fail. |
| McDelivery | 2 | 2 | Required from `delivery-query-stores`. |
| Drive-Through | 5 | 1 | Required from `query-nearby-stores`. |
| Group meal | 6 | 2 | Required from `delivery-query-stores`. |

Use `reservationDate` only for reservation ordering, formatted `yyyy-MM-dd HH:mm`. Once used, keep exactly that value in `query-meals`, `query-meal-detail`, `query-store-coupons`, `calculate-price`, `query-meal-assistance`, and `create-order`.

## 24-tool index

This is the live snapshot's top-level required and optional input index. Exact nested inputs and all outputs remain in [tools.json](tools.json).

| Tool | Required | Optional | Risk or display rule |
|---|---|---|---|
| `available-coupons` | None | None | Read-only available coupons. |
| `auto-bind-coupons` | None | None | Real coupon claim. Confirm first. |
| `calculate-price` | `storeCode`, `orderType`, `beType` | `beCode`, `items`, `gmServiceCode`, `reservationDate`, `withOrder` | Read-only. Amounts are cents. |
| `campaign-calendar` | None | `specifiedDate` | Read-only activity calendar. |
| `create-order` | `storeCode`, `orderType`, `beType` | `addressId`, `beCode`, `gmServiceCode`, `items`, `reservationDate`, `takeWayCode`, `withOrder` | Real order and payment link. Price and confirm first. |
| `delivery-create-address` | `address`, `addressDetail`, `city`, `contactName`, `phone` | `gender` | Writes a personal address. Confirm first. |
| `delivery-query-addresses` | None | None | Read-only saved addresses. |
| `delivery-query-stores` | `addressId`, `beType` | None | Read-only delivery store and `beCode` source. |
| `list-nutrition-foods` | None | None | Read-only compact toon-format rows. |
| `mall-create-order` | `skuId`, `spuCategory` | `addressId`, `count` | Real points redemption. Confirm first. |
| `mall-order-detail` | `orderId` | None | Read-only point-mall order detail. |
| `mall-order-list` | None | `lastId`, `size` | Read-only point-mall orders. |
| `mall-points-products` | None | `catRuleIds` | Read-only point-mall products. |
| `mall-product-detail` | `spuId` | None | Read-only exact SKU detail. |
| `now-time-info` | None | None | Read-only service time. |
| `order-list` | None | None | Read-only food-order list. |
| `query-meal-assistance` | `storeCode` | `beCode`, `beType`, `orderType`, `reservationDate` | Read-only group-meal service source. |
| `query-meal-detail` | `storeCode`, `orderType`, `beType`, `code` | `beCode`, `reservationDate` | Read-only defaults and modifications. |
| `query-meals` | `storeCode`, `orderType`, `beType` | `beCode`, `reservationDate` | Read-only product-code source. |
| `query-my-account` | None | None | Read-only points account. |
| `query-my-coupons` | None | `page`, `pageSize` | Read-only holdings, not eligibility. |
| `query-nearby-stores` | `beType`, `searchType` | `city`, `keyword` | Read-only. Show all reservation options. |
| `query-order` | `orderId` | None | Read-only food-order status. |
| `query-store-coupons` | `storeCode`, `orderType`, `beType` | `beCode`, `reservationDate` | Read-only current-store eligibility. |

## Items, rounds, and modifications

`calculate-price` and `create-order` take the same item shape: `productCode`, `quantity`, optional coupon fields, optional single-item `modification`, optional `roundList`, and optional `withOrder`. A set-meal `roundList` contains its round identifier plus selected `comboItemList` records.

For every modification group returned by `query-meal-detail`:

- For a selected option, send its `selectedKey` as `modification.values[].key` with its code and quantity.
- For an unselected option whose `unselectedKey` is nonempty, send that option too, using its `unselectedKey`.
- Therefore a group with `unselectedKey` values requires entries for both selected and unselected choices. An empty `unselectedKey` may be omitted.

`query-meal-detail` identifies `supportModify`; only describe modification options when the user asks. Preserve `isDefault: 1` set-meal choices unless the user explicitly chooses an allowed alternative.

## Money, payment, and failures

- `calculate-price` amounts, including `price`, discounts, product subtotals, delivery, and packing fields, are cents. Divide by 100 before communicating yuan.
- Food-order amounts returned by `create-order` and `query-order` are yuan strings. Point-mall outputs carry their own points and possible payment fields; use the actual schema.
- `create-order` normally returns `orderId`, `payId`, `payH5Url`, and `orderDetail`. Hand `payH5Url` to the user and do not claim payment completed.
- Tool output is commonly a Markdown envelope around JSON such as `{"success": true, "data": ...}`. `mcd call ... --json` extracts the structured payload; a top-level `success: false` is a business failure despite HTTP 200 and returns nonzero.

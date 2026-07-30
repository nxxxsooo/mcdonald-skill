# Workflows

## Tool inventory

The 24 live contracts are preserved in [tools.json](tools.json). Use `mcd schema TOOL` before preparing a call when a field matters; do not infer schema from an older README.

| Area | Tools |
|---|---|
| Time, campaigns, nutrition | `now-time-info`, `campaign-calendar`, `list-nutrition-foods` |
| Nearby and delivery locations | `query-nearby-stores`, `delivery-query-addresses`, `delivery-create-address`, `delivery-query-stores` |
| Menu and pricing | `query-meals`, `query-meal-detail`, `calculate-price`, `query-meal-assistance` |
| Coupons | `available-coupons`, `auto-bind-coupons`, `query-my-coupons`, `query-store-coupons` |
| Point mall | `query-my-account`, `mall-points-products`, `mall-product-detail`, `mall-create-order`, `mall-order-list`, `mall-order-detail` |
| Orders | `create-order`, `order-list`, `query-order` |

## Read-only requests

- Activities: call `now-time-info` before interpreting today, tomorrow, or a date-dependent `campaign-calendar` result.
- Nutrition: `list-nutrition-foods` returns a compact string, not a JSON array. Parse the displayed header and row order together.
- Personal coupons: `query-my-coupons` reports the user's holdings, not current-order eligibility. Use `query-store-coupons` after selecting a store and channel.
- Orders: `order-list` lists food orders; `query-order` obtains a selected food-order status. `mall-order-list` and `mall-order-detail` are for point-mall orders.

## Store and channel selection

1. For pickup or Drive-Through, use `query-nearby-stores`. `searchType: 2` requires both `city` and `keyword`; `searchType: 1` searches favourites.
2. For delivery or group meals, read `delivery-query-addresses`, then use `delivery-query-stores` with the selected `addressId` and `beType`.
3. Display returned `storeCode` and, where present, `beCode`. Display every `reservationTimeOptions` entry without omission. Mark `today: true` clearly.
4. Carry the selected routing identifiers through all later calls. Pickup never sends `beCode`; all other channels do.

## Food ordering

1. Call `query-meals` for the selected store, channel, and reservation state. Product codes come from this response.
2. Call `query-meal-detail` only when detail, set-meal rounds, or modification options are needed. Keep default choices unless the user requested a supported change.
3. Optionally call `query-store-coupons`; attach only a returned `couponId` and `couponCode` to its matching item.
4. For group meals, call `query-meal-assistance` before pricing and send the selected `gmServiceCode` to both pricing and order creation.
5. Call `calculate-price`. Convert every cent-denominated amount to yuan when speaking to the user. For pickup and Drive-Through, take `takeWayCode` only from `takeWayList[].code`.
6. Restate store, items, quantities, coupons, and payable amount. Wait for explicit confirmation.
7. Only then run `create-order` with `--confirm-write`. Give the returned `payH5Url` to the user. The service does not make payment itself.

## Point-mall redemption

1. Use `query-my-account`, then `mall-points-products`; use `mall-product-detail` to select the exact SKU and inspect points, category, terms, and possible cash payment.
2. For a physical product, obtain an existing address or, after confirmation, create one. A virtual product does not need `addressId`.
3. Restate item, SKU, quantity, points, any cash amount, and delivery address if applicable. Wait for explicit confirmation.
4. Use `mall-create-order --confirm-write` for one product at a time and wait for the response before the next product. Return voucher codes or payment URL when supplied.

## State-changing helpers

- `auto-bind-coupons` claims all currently available coupons. Show the available set first and get confirmation.
- `delivery-create-address` writes a personal address. Collect user-supplied name, phone, city, address, and address detail, restate them, then confirm.
- A command-line flag is proof that the agent received confirmation, not a substitute for it.

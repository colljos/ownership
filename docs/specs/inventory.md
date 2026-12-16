# Inventory (stock and its bridges)

## What `-i website_sale` installs

- **No inventory at all.** Its dependency closure never reaches `stock`: `addons/website_sale/__manifest__.py` depends on `sale` and `delivery` among others, and `addons/sale/__manifest__.py` and `addons/delivery/__manifest__.py` do not depend on `stock`. The shop database built as in `README.md` therefore has no warehouses, pickings or serial numbers.
- Installing `stock` changes that in a cascade: `stock_account` (`addons/stock_account/__manifest__.py`, auto-installs with `account`), then `sale_stock` (`addons/sale_stock/__manifest__.py`), then `stock_delivery` (`addons/stock_delivery/__manifest__.py`, auto-installs on `sale_stock` + `delivery`), then `website_sale_stock` (`addons/website_sale_stock/__manifest__.py`).
- An addon of ours that needs inventory must declare it: depend on `website_sale_stock` if it touches the shop's stock behaviour, rather than relying on auto-install (`addons/website_sale_stock/__manifest__.py`).

## Stock quantities without `stock`

- `is_storable` ("Track Inventory") is defined in `product`, not `stock` (`addons/product/models/product_template.py`); it is forced off for non-`consu` types by `_compute_is_storable`.
- Without `stock`, `product.product.qty_available` is a stored, company-dependent float; `free_qty` is derived from it in `_compute_quantities` (`addons/product/models/product_product.py`).
- Without `stock`, posting and un-posting invoices, bills and refunds moves that number: `_update_qty_available` (`addons/account/models/account_move.py`). `stock_account`, which comes with `stock`, overrides it to do nothing (`addons/stock_account/models/account_move.py`).
- With `stock`, `qty_available` is computed from quants (`addons/stock/models/product.py`). The install hook turns the stored numbers into inventory adjustments and uninstall writes them back: `_create_inventory_adjustment`, `_save_current_inventory` (`addons/stock/__init__.py`).

## Marking goods as tracked

- Goods are `type='consu'` + `is_storable=True`; `tracking` is `False` (by quantity), `'lot'` or `'serial'` (`addons/stock/models/product.py`).
- `store_by` (`untracked`/`quantity`/`lot`/`serial`) is the UI field; its inverse `_set_store_by` writes both `is_storable` and `tracking` (`addons/stock/models/product.py`).
- For one-unit-per-serial refurbished devices use `tracking='serial'`; the `store_by` form field is shown only to `stock.group_production_lot` (`addons/stock/views/product_views.xml`).
- Turning `is_storable` on for a product with history creates and applies inventory adjustments via `_reset_inventory` (`addons/stock/models/product.py`).
- Setting `qty_available` on create only applies to storable, untracked templates (`addons/stock/models/product.py`); to give tracked units their serials, use a receipt or a quant with a `lot_id` (`addons/stock/models/stock_quant.py`).
- Serial sequence per product: `lot_sequence_id`, `serial_prefix_format`; default XML id `stock.sequence_production_lots` (`addons/stock/data/stock_sequence_data.xml`).

## Key models

| Model | Notes | File |
|---|---|---|
| `stock.warehouse` | `reception_steps`, `delivery_steps` (`ship_only`, `pick_ship`, `pick_pack_ship`); generates locations, picking types, routes | `addons/stock/models/stock_warehouse.py` |
| `stock.location` | `usage`: supplier, view, internal, customer, inventory, production, transit; putaway via `_get_putaway_strategy` | `addons/stock/models/stock_location.py` |
| `stock.route` | Lives in the location file, not its own | `addons/stock/models/stock_location.py` |
| `stock.rule` | Pull/push rules and procurement entry point `run` | `addons/stock/models/stock_rule.py` |
| `stock.picking.type` | Operation type; `use_create_lots`, `use_existing_lots`, `reservation_method`, `create_backorder` | `addons/stock/models/stock_picking_type.py` |
| `stock.picking` | `state` is computed from moves (`_compute_state`) | `addons/stock/models/stock_picking.py` |
| `stock.move` | Demand `product_uom_qty`, done/reserved `quantity`, `picked`, unit `uom_id`, chains `move_orig_ids`/`move_dest_ids` | `addons/stock/models/stock_move.py` |
| `stock.move.line` | Detail: `lot_id`, `lot_name`, `quantity`, locations, packages | `addons/stock/models/stock_move_line.py` |
| `stock.quant` | On-hand and reserved per product/location/lot/package/owner | `addons/stock/models/stock_quant.py` |
| `stock.lot` | Lot or serial; name unique per product and company; `lot_properties` | `addons/stock/models/stock_lot.py` |
| `stock.reference` | Links moves to source documents; `sale_stock` adds `sale_ids` | `addons/stock/models/stock_reference.py` |
| `stock.package` | Packages | `addons/stock/models/stock_package.py` |

## XML ids

- `stock.warehouse0` (code `WH`), `stock.stock_location_suppliers`, `stock.stock_location_customers`, `stock.stock_location_inter_company` (`addons/stock/data/stock_data.xml`).
- Assigned at install by `_update_xmlids`: `stock.stock_location_stock`, `stock.picking_type_in`, `stock.picking_type_out`, `stock.picking_type_internal` (`addons/stock/data/stock_data.xml`).
- `stock.route_warehouse0_mto` (Replenish on Order) ships archived (`addons/stock/data/stock_data.xml`).
- Removal strategies `stock.removal_fifo`, `stock.removal_lifo`, `stock.removal_closest`, `stock.removal_least_packages` (`addons/stock/data/stock_data.xml`).

## Confirmed sale to delivery

1. `_action_confirm` calls `order_line._action_launch_stock_rule()` before `super()` (`addons/sale_stock/models/sale_order.py`).
2. Lines are skipped unless the order is in `sale`, unlocked and the product is `consu` (storable or not); context `skip_procurement` disables it (`addons/sale_stock/models/sale_order_line.py`).
3. It creates a `stock.reference` if the order has none, builds values in `_prepare_procurement_values` (destination is the shipping partner's `property_stock_customer`) and calls `stock.rule.run` (`addons/sale_stock/models/sale_order_line.py`).
4. `_get_rule` picks by line routes, packaging routes, product and category routes, then warehouse routes, walking up the destination location; if none is found, `run` raises `UserError` (`addons/stock/models/stock_rule.py`).
5. `_run_pull` creates moves with sudo and confirms them; `_action_confirm` assigns pickings and reserves when eligible (`addons/stock/models/stock_rule.py`, `addons/stock/models/stock_move.py`).
6. Creating or raising a line on a confirmed order re-runs the rules; cancelling the order cancels its non-done pickings (`addons/sale_stock/models/sale_order_line.py`, `addons/sale_stock/models/sale_order.py`).
7. `qty_delivered` comes from done moves (`qty_delivered_method='stock_move'`), net of returns flagged `to_refund` (`addons/sale_stock/models/sale_order_line.py`).

- The order's `warehouse_id` comes from the `ir.default`, else the salesperson's default warehouse (`addons/sale_stock/models/sale_order.py`); web orders take `website.warehouse_id` first (`addons/website_sale_stock/models/sale_order.py`).
- `picking_policy` `direct`/`one` sets the picking's `move_type` (`addons/sale_stock/models/stock.py`).

## Validating, reserving, serials

- `button_validate` confirms drafts, runs `_sanity_check`, then `_pre_action_done_hook` (may return a wizard action instead of `True`, such as backorder), then `_action_done` (`addons/stock/models/stock_picking.py`). Tests and code must handle a non-`True` return.
- Tracked products need `lot_id` or `lot_name` when the operation type uses lots; `lot_name` creates or matches a lot at `_action_done` only if the type has `use_create_lots` (`addons/stock/models/stock_move_line.py`).
- Reservation is `stock.move._action_assign`; non-storable goods, and source locations that bypass reservation, skip it (`_should_bypass_reservation`) (`addons/stock/models/stock_move.py`).
- While editing, duplicate or misplaced serials only produce onchange warnings (`_check_serial_number`). When moves are done, `check_quantity` raises `ValidationError` if a serial would exceed one unit in a location (`addons/stock/models/stock_quant.py`, `addons/stock/models/stock_move.py`).
- The serial a customer receives is chosen at reservation or picking, via removal strategy and `_gather` (`addons/stock/models/stock_quant.py`); the sale line has routes but no lot field (`addons/sale_stock/models/sale_order_line.py`).
- Change stock with inventory mode (`inventory_quantity` then `action_apply_inventory`), which records moves; `_update_available_quantity` is the low-level writer (`addons/stock/models/stock_quant.py`).

## Web shop

- `allow_out_of_stock_order` defaults to **True** and lives in `website_sale`: set it False (on a storable product), or a unique refurbished device can be oversold (`addons/website_sale/models/product_template.py`).
- Sold-out and cart limits are `_is_sold_out` and `_get_max_quantity` (`addons/website_sale/models/product_product.py`).
- `website_sale_stock` overrides `_get_free_qty` to read `free_qty` for a warehouse (`addons/website_sale_stock/models/product_product.py`); with no `website.warehouse_id`, all warehouses count (`addons/website_sale_stock/models/sale_order.py`).
- It also adds pickup locations and blocks picking confirmation or validation without a matching pickup address (`addons/website_sale_stock/models/stock_picking.py`).
- Carriers, tracking numbers and `send_to_shipper` on pickings come from `stock_delivery` (`addons/stock_delivery/models/stock_picking.py`).

## Valuation

- `stock_account` adds FIFO, `lot_valuated` (per-serial cost) and category `property_cost_method` (`addons/stock_account/models/product.py`).
- Moves carry `is_in`, `is_out` and `is_valued`; value is set by `_set_value` (`addons/stock_account/models/stock_move.py`).

## Access

- Visible groups: `stock.group_stock_user`, `stock.group_stock_manager` (admin and root are members) (`addons/stock/security/stock_security.xml`).
- Feature groups: `stock.group_production_lot`, `stock.group_stock_multi_locations`, `stock.group_stock_multi_warehouses`, `stock.group_adv_location`, `stock.group_tracking_lot` (`addons/stock/security/stock_security.xml`); all but the multi-warehouse one have a settings toggle (`addons/stock/models/res_config_settings.py`).
- A second warehouse in a company switches on the multi-warehouse and multi-location groups automatically (`addons/stock/models/stock_warehouse.py`).
- Access is one `ir.access.csv` per module (`id,name,model_id,group_id/id,operation,domain`); rows with no group are restrictions such as multi-company (`addons/stock/security/ir.access.csv`, `odoo/addons/base/models/ir_access.py`).
- Every internal user can read quants and has full CRUD on `stock.move.line`; stock users cannot delete quants (`addons/stock/security/ir.access.csv`).
- `sale_stock` gives salespeople pickings and moves, stock users read/write on sale orders, and portal users read on their own pickings (`addons/sale_stock/security/ir.access.csv`).

## Extension points (inherit in our addon)

| Want | Override | File |
|---|---|---|
| Extra data from sale line to move | `_prepare_procurement_values` on the line, plus `_get_custom_move_fields` on `stock.rule` | `addons/sale_stock/models/sale_order_line.py`, `addons/sale_stock/models/stock.py` |
| Change rule or move values | `_get_rule`, `_get_stock_move_values` | `addons/stock/models/stock_rule.py` |
| Grouping of moves into pickings | `_key_assign_picking`, `_get_new_picking_values` | `addons/stock/models/stock_move.py` |
| Keep moves from merging | `_prepare_merge_moves_distinct_fields` | `addons/stock/models/stock_move.py` |
| Checks or wizard before validation | `_sanity_check`, `_pre_action_done_hook` | `addons/stock/models/stock_picking.py` |
| Which unit gets reserved | `_get_removal_strategy_order`, `_gather` | `addons/stock/models/stock_quant.py` |
| Per-serial data (grade, battery health) | `_inherit = 'stock.lot'` | `addons/stock/models/stock_lot.py` |
| Returns | `_prepare_return_move_default_values`, `_create_return` | `addons/sale_stock/models/stock.py` |
| Portal return requests | controller | `addons/sale_stock/controllers/return_order.py` |

## Gotchas

- Older-version habits fail here: there is no procurement group model (use `stock.reference`, `addons/stock/models/stock_reference.py`), the move unit is `uom_id` and done quantity is `quantity` with a `picked` flag (`addons/stock/models/stock_move.py`).
- Installing `sale_stock` on a database with confirmed orders creates deliveries for those not fully delivered (`addons/sale_stock/__init__.py`).
- A confirmed line's quantity cannot go below what was delivered; create a return (`addons/sale_stock/models/sale_order_line.py`).
- Orderpoints, reservation retries and quant cleanup run from the scheduler, `_run_scheduler_tasks` (`addons/stock/models/stock_rule.py`), cron `stock.ir_cron_scheduler_action` (`addons/stock/data/stock_sequence_data.xml`).

## Tests

Follow the "Test" section of [AGENTS.md](../../AGENTS.md), with these modules in place of `take_ownership`.

- Stock alone: install `stock`, run `--test-tags /stock` (`addons/stock/tests/common.py`).
- Sales and shop bridges: install `website_sale_stock`, run `--test-tags /sale_stock,/website_sale_stock` (`addons/website_sale_stock/__manifest__.py`).
- Base classes: `TestStockCommon` (`addons/stock/tests/common.py`), `TestSaleStockCommon` (`addons/sale_stock/tests/common.py`), `WebsiteSaleStockCommon` (`addons/website_sale_stock/tests/common.py`).
- Good starting points: `addons/stock/tests/test_move.py`, `addons/stock/tests/test_stock_lot.py`, `addons/sale_stock/tests/test_sale_stock.py`, `addons/website_sale_stock/tests/test_website_sale_stock_checkout.py`.
- Some tests are browser tours (`start_tour`), so the browser requirements in [AGENTS.md](../../AGENTS.md) apply (`addons/website_sale_stock/tests/test_website_sale_stock_product_combo.py`).

# Sales: quotations and orders

Products are covered in `docs/specs/products.md` and invoicing in `docs/specs/invoicing.md`; inventory, web shop and web client each have their own file in `docs/specs/`. Put Take Ownership changes in our own addon (`addons/take_ownership`) that inherits these modules; leave Odoo's own modules unchanged.

## Modules

- `addons/sale/__manifest__.py`: core models, quote report, portal, menus. Depends on `sales_team`, `account_payment`, `utm`.
- `addons/sale_management/__manifest__.py`: the "Sales" application. Adds quotation templates and optional sections, and activates the menu. Depends on `sale` and `digest`.
- `addons/sales_team/security/sales_team_security.xml`: salesperson groups. Teams are `crm.team`, in `addons/sales_team/models/crm_team.py`.
- `addons/sale_stock/__manifest__.py` auto-installs with `sale` and `stock_account`: confirmation creates deliveries.
- `addons/sale_pdf_quote_builder/__manifest__.py`, `addons/sale_margin/__manifest__.py` and `addons/sale_edi_ubl/__manifest__.py` are auto-installing extras that change the PDF, order margins and EDI.
- `addons/sale_loyalty/__manifest__.py`, `addons/sale_crm/__manifest__.py` and `addons/sale_sms/__manifest__.py` are bridges that auto-install once their dependencies are present.
- `addons/sale_service/__manifest__.py`, `addons/sale_product_matrix/__manifest__.py` and `addons/delivery/__manifest__.py` are not auto-installed by their own manifest (another module may depend on them).

## Key models and files

- `addons/sale/models/sale_order.py`: `sale.order`. Inherits `portal.mixin`, `product.catalog.mixin`, `utm.mixin`, mail mixins and `account.document.import.mixin`.
- `addons/sale/models/sale_order_line.py`: `sale.order.line`. `display_type` is `line_section`, `line_subsection` or `line_note`; false means a priced line.
- `addons/sale_management/models/sale_order_template.py` and `addons/sale_management/models/sale_order_template_line.py`: `sale.order.template` and its lines; a template's `template_type` is `quotation` or `section`.
- `addons/sale/wizard/sale_order_discount.py` (global or line discount), `addons/sale/wizard/mass_cancel_orders.py`, `addons/sale/wizard/res_config_settings.py` (settings).
- `addons/sale/report/sale_report.py`: `sale.report`, the SQL analysis model. It builds its query in `_table_sql` and `_select_dict`; add columns by extending these.
- `addons/sale/controllers/product_configurator.py` and `addons/sale/controllers/combo_configurator.py`: JSON routes behind the variant and combo dialogs (front-end code is in `addons/sale/static/src/js`).

## States and flags

- `SALE_ORDER_STATE` in `addons/sale/models/sale_order.py`: `draft` (Quotation), `sent`, `sale` (Sales Order), `cancel`. There is no `done` state; locking is the boolean `locked`.
- `type_name` in `addons/sale/models/sale_order.py` is "Quotation" for draft, sent and cancel, otherwise "Sales Order". Quotes and orders are the same model.
- `action_quotation_send` in `addons/sale/models/sale_order.py` opens the composer; posting with context `mark_so_as_sent` moves draft to sent (`message_post`).
- `action_cancel` in `addons/sale/models/sale_order.py` refuses locked orders, then `_action_cancel` cancels draft invoices. `action_draft` returns `cancel`/`sent` to `draft` and clears the signature.
- Deleting is allowed only in `draft` or `cancel` (`_unlink_except_draft_or_cancel` in `addons/sale/models/sale_order.py`).
- `invoicing_closed` with `action_close_invoicing` / `action_reopen_order` marks a confirmed order as done invoicing (`addons/sale/models/sale_order.py`).
- A constraint requires `date_order` on confirmed orders; `date_order` is overwritten with now at confirmation (`_prepare_confirmation_values` in `addons/sale/models/sale_order.py`).

## Confirmation and what it triggers

`action_confirm` in `addons/sale/models/sale_order.py` runs in this order:

1. `_confirmation_error_message` (state must be `draft` or `sent`), then analytic distribution validation (`addons/sale/models/sale_order.py`).
2. `write(_prepare_confirmation_values())`, so `state` is already `sale` in later hooks (`addons/sale/models/sale_order.py`).
3. `_action_confirm`, an empty hook in `sale`. Override this for side effects and call `super()` (`addons/sale/models/sale_order.py`).
4. `action_lock` if the "Lock Confirmed Sales" feature `sale.group_auto_done_setting` is on (`addons/sale/models/sale_order.py`).
5. Confirmation email only when context `send_email` is set (`addons/sale/models/sale_order.py`). The form's Confirm button does not set it (`addons/sale/views/sale_order_views.xml`).

Overrides to check before changing this flow:

- `addons/sale_stock/models/sale_order.py`: `_action_confirm` calls `_action_launch_stock_rule` (in `addons/sale_stock/models/sale_order_line.py`) for `consu` products; `_action_cancel` cancels open pickings.
- `addons/sale_management/models/sale_order.py`: the template's `mail_template_id` replaces the confirmation mail and is sent even on backend confirm.
- `addons/sale_purchase/models/sale_order.py`, `addons/sale_project/models/sale_order.py` and `addons/sale_edi_ubl/models/sale_order.py` extend `_action_confirm`.
- `addons/website_sale/models/sale_order.py`, `addons/sale_loyalty/models/sale_order.py`, `addons/sale_crm/models/sale_order.py`, `addons/sale_management/models/sale_order.py` and `addons/sale_project/models/sale_order.py` override `action_confirm` itself.

Ways an order gets confirmed:

- Backend button (`action_confirm` in `addons/sale/views/sale_order_views.xml`).
- Portal signature: `portal_quote_accept` in `addons/sale/controllers/portal.py` calls `_validate_order` (confirm with email) unless payment is still required.
- Online payment: `_check_amount_and_confirm_order` in `addons/sale/models/payment_transaction.py` confirms when `_is_confirmation_amount_reached`, and only for a transaction linked to exactly one order.
- With `sale_automatic_invoice`, a done transaction also creates invoices for its confirmed orders (`_invoice_sale_orders` in `addons/sale/models/payment_transaction.py`), which post-processing then posts (`addons/account_payment/models/payment_transaction.py`).
- Status emails go through `_send_order_notification_mail`; with `sale.async_emails` they are queued for the cron `sale.send_pending_emails_cron`, which that parameter switches on (`addons/sale/models/sale_order.py`, `addons/sale/data/ir_cron.xml`, `addons/sale/const.py`).

## Pricing, pricelists, taxes

- `pricelist_id` defaults from the partner's `property_product_pricelist`, recomputed only in `draft`; writing it on a confirmed order raises (`addons/sale/models/sale_order.py`).
- Changing the pricelist on the form reprices through the onchange calling `_recompute_prices`. A plain ORM write does not: line computes deliberately do not depend on `pricelist_id` (`addons/sale/models/sale_order.py`).
- `_compute_price_unit` depends on product, UoM and quantity. It keeps manual prices (`price_unit` differs from `technical_price_unit`) unless `force_price_recomputation`, and skips invoiced, down payment and global discount lines (`addons/sale/models/sale_order_line.py`).
- When creating lines with `price_unit`, `technical_price_unit` is copied from it, so the price counts as computed and can be replaced by a later recompute (`_add_precomputed_values` in `addons/sale/models/sale_order_line.py`).
- Price hooks: `_get_display_price`, `_get_pricelist_price`, `_get_pricelist_price_before_discount`, `_get_pricelist_kwargs`, `_get_product_price_context` (`addons/sale/models/sale_order_line.py`).
- A separate `discount` appears only if `sale.group_discount_per_so_line` is on and the rule `is_plain_discount`; otherwise the reduction is inside `price_unit` (`addons/sale/models/product_pricelist_item.py`, `_compute_discount` in `addons/sale/models/sale_order_line.py`).
- `tax_ids` come from the product's `taxes_id`, mapped by the order's fiscal position; productless lines get the company default sale tax (`_compute_tax_ids` in `addons/sale/models/sale_order_line.py`). `_recompute_taxes` is in `addons/sale/models/sale_order.py`.
- Line amounts and order totals use the `account.tax` base line helpers; extend `_prepare_base_line_for_taxes_computation` rather than summing by hand (`addons/sale/models/sale_order_line.py`, `_compute_amounts` in `addons/sale/models/sale_order.py`).
- `document_tax_mode` (tax excluded or included) defaults from the company's `account_price_include` (`addons/sale/models/sale_order.py`).
- A `combo` product line is priced 0; the price is prorated over its combo item lines, linked by `linked_line_id` (`addons/sale/models/sale_order_line.py`).

## Line guards (common gotchas)

- `_get_protected_fields` in `addons/sale/models/sale_order_line.py` blocks edits to product, price, quantity, taxes, discount and more on locked orders. Extend it for new sensitive fields.
- Confirmed order lines cannot be deleted (sections, notes and uninvoiced down payments excepted); set quantity to 0 (`_check_line_unlink` in `addons/sale/models/sale_order_line.py`).
- `display_type` cannot be changed (except subsection to section), and `product_id` only while `product_updatable` (`write` in `addons/sale/models/sale_order_line.py`).
- SQL constraints require a UoM on priced lines (down payments excepted) and empty product, price and quantity on section and note lines (`addons/sale/models/sale_order_line.py`). Loop code should skip `display_type` lines.
- Changing quantity on a confirmed line logs a chatter message (`_update_line_quantity` in `addons/sale/models/sale_order_line.py`) and, with stock, launches procurement again (`addons/sale_stock/models/sale_order_line.py`).

## Menus, including Products

- Root `sale.sale_menu_root` is inactive in `addons/sale/views/sale_menus.xml`; `addons/sale_management/views/sale_management_menus.xml` and the hooks in `addons/sale_management/__init__.py` activate it.
- Orders (`sale.sale_order_menu`): Quotations (`sale.menu_sale_quotations`), Orders (`sale.menu_sale_order`), Customers (`sale.res_partner_menu`), in `addons/sale/views/sale_menus.xml`.
- **Products is at Sales > Products > Products**: menu `sale.menu_product_template_action` under `sale.product_menu_catalog`, in `addons/sale/views/sale_menus.xml`. Its action `sale.product_template_action` (URL path `products`, filtered to sellable) is in `addons/sale/views/product_views.xml`.
- The same Products menu holds Attributes (needs `product.group_product_variant`) and Pricelists (needs `product.group_product_pricelist`), in `addons/sale/views/sale_menus.xml`.
- Reporting and Configuration are for `sales_team.group_sale_manager`; Settings needs `base.group_system` (`addons/sale/views/sale_menus.xml`). Quotation templates are the Templates item under Configuration > Sales Orders (`addons/sale_management/views/sale_management_menus.xml`).

## Views, portal, PDF

- Main views in `addons/sale/views/sale_order_views.xml`: form `sale.view_order_form`, list `sale.sale_order_tree`, search `sale.view_sales_order_filter`, actions `sale.action_orders` and `sale.action_quotations_with_onboarding`.
- Portal routes in `addons/sale/controllers/portal.py`: `/my/quotes`, `/my/orders`, `/my/orders/<id>` plus `accept`, `decline`, `document`, `download_edi` and `transaction`. The two list pages need a login; the order page is public, checked by `_document_check_access` with an access token.
- Portal templates: `sale.sale_order_portal_template` and `sale.sale_order_portal_content` in `addons/sale/views/sale_portal_templates.xml`. Optional-line editing is added by `addons/sale_management/controllers/portal.py`.
- Sign and pay conditions are `_has_to_be_signed` and `_has_to_be_paid`; defaults come from company settings via `require_signature` and `prepayment_percent` (`addons/sale/models/sale_order.py`).
- PDF actions `sale.action_report_saleorder` and `sale.action_report_pro_forma_invoice` are in `addons/sale/report/ir_actions_report.xml`.
- Layout is `sale.report_saleorder_document` in `addons/sale/report/ir_actions_report_templates.xml`; inherit it and target the `td_*` names. It serves quotes and orders. Lines shown come from `_get_order_lines_to_report` (`addons/sale/models/sale_order.py`).
- Mail templates, including `sale.email_template_edi_sale` and `sale.mail_template_sale_confirmation`, are in `addons/sale/data/mail_template_data.xml`.

## Extension points

- New order field: `_inherit = "sale.order"`, xpath on `sale.view_order_form` (`addons/sale/views/sale_order_views.xml`); to carry it to the invoice, override `_prepare_invoice` (`addons/sale/models/sale_order.py`) or `_prepare_invoice_line` (`addons/sale/models/sale_order_line.py`).
- To carry data to deliveries, override `_prepare_procurement_values` (`addons/sale_stock/models/sale_order_line.py`).
- Block confirmation by extending `_confirmation_error_message`; extend portal editability with `_can_be_edited_on_portal` (`addons/sale/models/sale_order.py`).
- Catalog picker: `_get_product_catalog_domain`, `_get_product_catalog_product_data` and `_is_readonly` (`addons/sale/models/sale_order.py`).

## Security

- Groups `sales_team.group_sale_salesman` (own documents), `group_sale_salesman_all_leads` (all) and `group_sale_manager` (`addons/sales_team/security/sales_team_security.xml`).
- Feature groups (discounts, lock, pro forma, warnings, services and material) are in `addons/sale/security/res_groups.xml`.
- Access rights and record rules are one `ir.access` file per module, columns `group_id/id`, `operation`, `domain`: `addons/sale/security/ir.access.csv`, `addons/sale_management/security/ir.access.csv`. A new model needs its own rows.
- "Own" orders means `user_id` is me or empty; portal users read orders of their commercial partner; a multi-company rule applies to all (`addons/sale/security/ir.access.csv`).
- Portal controllers work on `order_sudo`, so validate anything a public request can pass before writing (`addons/sale/controllers/portal.py`).

## Tests

- Base classes `SaleCommon`, `TestSaleCommon` and `TestTaxCommonSale` are in `addons/sale/tests/common.py`; template fixtures are in `addons/sale_management/tests/common.py`. Tag classes `@tagged("post_install", "-at_install")` as in `addons/sale/tests/test_sale_order.py`.
- Start points: `addons/sale/tests/test_sale_order.py`, `addons/sale/tests/test_sale_prices.py`, `addons/sale/tests/test_access_rights.py`, `addons/sale/tests/test_payment_flow.py`, `addons/sale_stock/tests/test_sale_stock.py`.
- Browser tours are in `addons/sale/static/tests/tours` and Hoot unit tests such as `addons/sale/static/tests/sale_product_field.test.js`; see [Web client and theming](web_client.md).

Run tests as in the [Test section of AGENTS.md](../../AGENTS.md#test), with `-u sale,sale_management --test-tags /sale,/sale_management` for these modules (`addons/sale_management/__manifest__.py`).

- If the scratch database lacks them, install with `-i sale_management` first; narrow with `--test-tags /sale:TestSalePrices` (class in `addons/sale/tests/test_sale_prices.py`).
- For `sale_stock` tests install `stock` too, which auto-installs `sale_stock`, then use `-u sale_stock --test-tags /sale_stock` (`addons/sale_stock/__manifest__.py`, `addons/stock_account/__manifest__.py`).

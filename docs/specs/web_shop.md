# Web shop (`addons/website_sale` on `addons/website`)

Shop changes go in our own addon, `addons/take_ownership`, whose manifest depends on `website_sale` (`addons/take_ownership/__manifest__.py`). It adds the grade and battery health to the product page; see [Take Ownership](take_ownership.md). Leave Odoo's modules unchanged. Comparison and wishlist code is inside `website_sale` itself (`addons/website_sale/controllers/comparison.py`, `addons/website_sale/controllers/wishlist.py`).

## Key files

| What | Where |
|---|---|
| `WebsiteSale`: listing, product page, checkout, payment | `addons/website_sale/controllers/main.py` |
| `Cart`: cart page, add, update | `addons/website_sale/controllers/cart.py` |
| Variant switching RPCs | `addons/website_sale/controllers/variant.py` |
| Delivery step RPCs | `addons/website_sale/controllers/delivery.py` |
| Shop fields and `_get_combination_info` on the template | `addons/website_sale/models/product_template.py` |
| Current cart, pricelist, shop domain, checkout steps | `addons/website_sale/models/website.py` |
| COW and view inheritance per website | `addons/website/models/ir_ui_view.py` |
| Publishing mixins | `addons/website/models/mixins.py` |

## Routes and controllers

- `/shop`, `/shop/page/<page>` and nested category URLs are all served by `WebsiteSale.shop`; `/shop/reload` re-renders it over JSON-RPC (`addons/website_sale/controllers/main.py`).
- The product page is `WebsiteSale.product` at `/shop/<model:product.template>`; category-prefixed and `/shop/product/` URLs get a 301 to `website_url` (`addons/website_sale/controllers/main.py`).
- To add rendering values, override `_prepare_product_values` (product page) or `_get_additional_shop_values` (listing) by subclassing `WebsiteSale` (`addons/website_sale/controllers/main.py`). Example override: `addons/website_sale_collect/controllers/main.py`.
- Shop filtering is built by `_get_shop_domain` and `_get_search_options` (`addons/website_sale/controllers/main.py`) on top of `website.sale_product_domain()`, which adds published-only for non-internal users (`addons/website_sale/models/website.py`).
- Redefine a route method with a bare `@route()` to keep the parent's route arguments, as `portal_address_country_info` does (`addons/website_sale/controllers/main.py`).

## Templates and xpath anchors

| Template XML id | Stable anchors (xpath targets) | File |
|---|---|---|
| `website_sale.products` | `#o_wsale_container`, `aside#products_grid_before`, `#products_grid`, `#o_wsale_products_grid` | `addons/website_sale/templates/shop_page_templates.xml` |
| `website_sale.products_item` (tile) | `hasclass('o_wsale_product_information')`, `hasclass('o_wsale_product_sub')`, `hasclass('product_price')` | `addons/website_sale/templates/product_tile_templates.xml` |
| `website_sale.product_title_and_details` (tile text) | `hasclass('o_wsale_products_item_title')`, `hasclass('o_wsale_product_information_text')` | `addons/website_sale/templates/product_tile_templates.xml` |
| `website_sale.product` | `section#product_detail`, `#product_detail_main`, `#o_wsale_product_details_content`, `t[@name='variant_info']`, `#o_wsale_product_cta_section`, `#product_full_description` | `addons/website_sale/templates/product_page_templates.xml` |
| `website_sale.product_title` | the `h1`, and the `t-field="product.description_ecommerce"` div | `addons/website_sale/templates/product_page_templates.xml` |
| `website_sale.cta_wrapper` | `#o_wsale_cta_wrapper`, `#add_to_cart_wrap`, `#product_option_block` | `addons/website_sale/templates/product_page_templates.xml` |
| `website_sale.product_accordion` | `#more_information_accordion_item` | `addons/website_sale/templates/product_page_templates.xml` |

- `website_sale.products_item` is also rendered by the wishlist, so a tile change shows there too (`addons/website_sale/templates/wishlist_templates.xml`).
- `website_sale.product_title` is called in two branches (purchasable or not). Inheriting it covers both; an xpath on one `t-call` in `website_sale.product` does not (`addons/website_sale/templates/product_page_templates.xml`).
- Many layout options are inheriting templates switched on by `active` (e.g. `website_sale.cta_wrapper_boxed`, `website_sale.accordion_specs_item`). With the boxed CTA, the price block under the title is not rendered, so do not anchor only there (`addons/website_sale/templates/product_page_templates.xml`).
- The "Specifications" table comes from attributes (`website_sale.product_attributes_body`), not from arbitrary product fields (`addons/website_sale/templates/product_page_templates.xml`).
- Checkout ids: `website_sale.cart`, `website_sale.checkout` (the delivery and address step), `website_sale.address`, `website_sale.payment`, `website_sale.confirmation`, in `addons/website_sale/templates/checkout/cart_templates.xml`, `addons/website_sale/templates/checkout/address_templates.xml`, `addons/website_sale/templates/checkout/payment_templates.xml` and `addons/website_sale/templates/checkout/confirmation_templates.xml`.

## Per-website view copies (COW)

- Writing a generic view (no `website_id`) with `website_id` in the context leaves it alone and writes a copy with the same `key` for that website. Child views are copied or re-parented too. `no_cow=True` bypasses this (`addons/website/models/ir_ui_view.py`).
- In a website context, the website-specific view replaces the generic one with the same `key`, even if the copy is inactive (`filter_duplicate`, `_get_inheriting_views` in `addons/website/models/ir_ui_view.py`).
- A module update rewrites a copy only for values still equal to the generic view's old value. An arch edited in the website builder therefore stops receiving updates (`_load_records_write` in `odoo/addons/base/models/ir_ui_view.py`).
- A new inheriting view from our addon is also copied under already-COW'd parents at module load (`_create_all_specific_views`), so its xpath must still match the edited copy (`addons/website/models/ir_ui_view.py`).
- Inherit the generic XML id. Never edit a specific copy from code. To test a toggle, look views up by `key` with `active_test=False` (`addons/website_sale/tests/test_product_page.py`).
- In Python use `website.viewref(...)` or `website.is_view_active(...)`, which resolve the current website's view; `env.ref` returns the generic one (`addons/website/models/website.py`).
- Checkout steps are also per website: `noupdate` generic records (`addons/website_sale/data/website_checkout_step_data.xml`) are copied for each new website, so changing a generic record does not change existing copies (`_create_checkout_steps` in `addons/website_sale/models/website.py`).

## Cart and checkout

- `request.cart` is a lazy, sudoed `sale.order` set on website requests; `website._create_cart()` creates one on first add (`addons/website_sale/models/ir_http.py`, `addons/website_sale/models/website.py`).
- Add and update go through JSON-RPC `/shop/cart/add` and `/shop/cart/update`. Quantities are cast to `int`, and `_is_add_to_cart_allowed` guards adding (`addons/website_sale/controllers/cart.py`).
- The flow is `/shop/cart`, `/shop/address`, `/shop/checkout`, optional `/shop/extra_info`, `/shop/payment`, `/shop/payment/validate`, `/shop/confirmation` (`addons/website_sale/controllers/main.py`).
- Gate a step by extending the `_check_shop_*_completion` methods, run by `validate_checkout_progress` (`addons/website_sale/models/website_checkout_step.py`).
- `website.ecommerce_access` and `account_on_checkout` can force a login (`addons/website_sale/models/website.py`, `addons/website_sale/models/website_checkout_step.py`).

## Publishing and public access

- `product.template` mixes in `website.published.multi.mixin`: `is_published` plus optional `website_id`; `website_published` is relative to the current website (`addons/website_sale/models/product_template.py`, `addons/website/models/mixins.py`).
- Publishing raises `AccessError` without `can_publish`, and archiving unpublishes (`addons/website/models/mixins.py`). The optional out-of-stock feature recomputes `is_published` from stock (`_compute_is_published` in `addons/website_sale/models/product_template.py`).
- Access rules are `ir.access` records (`odoo/addons/base/models/ir_access.py`). A row with a group grants, a row without one restricts. There is no `ir.model.access` or `ir.rule` file here (`addons/website_sale/security/ir.access.csv`).
- The template row for everyone (`base.group_everyone`) is limited to `website_published` and `sale_ok`; the `product.product` row for everyone has no domain (`addons/website_sale/security/ir.access.csv`).
- So a new product field without `groups=` is readable by portal and public users on records they can read. Put `groups="base.group_user"` on internal data, as `standard_price` does (`addons/product/models/product_template.py`).
- A field meant for the shop needs no `sudo()`: render it with `t-field="product.<name>"`. A new related model needs its own public read row (`addons/website_sale/security/ir.access.csv`). `sudo()` for rating averages shows the narrow pattern (`addons/website_sale/templates/product_page_templates.xml`).

## Frontend JS and assets

- Shop JS uses `Interaction` classes (`static selector`, `dynamicContent`) registered in `public.interactions` (`addons/website_sale/static/src/interactions/product_page.js`, base class `addons/web/static/src/public/interaction.js`). Use `this.waitFor` around awaits.
- Extend an interaction with `patch(ProductPage.prototype, ...)` (`addons/website_sale_mrp/static/src/interactions/product_page.js`).
- Bundles: shop JS, SCSS and XML in `web.assets_frontend`; SCSS variables in `web._assets_primary_variables`; builder options in `website.website_builder_assets`; tours in `web.assets_tests`; HOOT tests in `web.assets_unit_tests` (`addons/website_sale/__manifest__.py`).
- `*.edit.*` files load only in the builder iframe and are removed from the builder bundle (`addons/website_sale/__manifest__.py`).
- Add-to-cart from JS goes through the cart service (`addons/website_sale/static/src/js/cart_service.js`).

## Variant switching

- `ProductPage.onChangeVariant` (also triggered once on page load) calls `/website_sale/get_combination_info` then `/website_sale/get_attribute_images`, and patches the DOM in `_onChangeCombination` (`addons/website_sale/static/src/interactions/product_page.js`).
- Server-rendered QWeb does not refresh on a variant change, except the fragments the controller re-renders (`addons/website_sale/controllers/variant.py`). For a per-variant value: (1) add it in `_get_additional_combination_info` (`addons/website_sale/models/product_template.py`), (2) render the initial value in a template from `combination_info` (`addons/website_sale/templates/product_page_templates.xml`), (3) patch `_onChangeCombination` to update the node (`addons/website_sale/static/src/interactions/product_page.js`). Server example: `addons/website_sale_stock/models/product_template.py`.
- Values added there must be JSON serializable; the controller pops record values such as `taxes` and `currency` (`addons/website_sale/controllers/variant.py`).
- When the variant is unchanged the response has `no_product_change` and no carousel, documents or tags HTML (`addons/website_sale/controllers/variant.py`).
- A template-level field (same for all variants) needs none of this (`addons/website_sale/templates/product_page_templates.xml`).

## Tests

Follow the "Test" section of [AGENTS.md](../../AGENTS.md). For `website_sale`'s own tests, install it in the scratch database in place of `take_ownership` and change `--test-tags`.

- Python tests are in `addons/website_sale/tests/`; reuse `WebsiteSaleCommon` and `MockRequest` (`addons/website_sale/tests/common.py`). HTTP tests are tagged `post_install`, `-at_install` (`addons/website_sale/tests/test_product_page.py`).
- Tours: register in `web_tour.tours` (`addons/website_sale/static/tests/tours/basic_shop_flow.js`, helpers in `addons/website_sale/static/src/js/tours/tour_utils.js`) and run with `self.start_tour` (`addons/website_sale/tests/test_sale_process.py`).
- Tags: `/website_sale` for the module, `/website_sale:TestWebsiteSaleProductPage` for one class (`addons/website_sale/tests/test_product_page.py`).
- HOOT tests only: `"/web:WebSuite.test_unit_desktop[@website_sale]"`; the suites are launched by `WebSuite` (`addons/web/tests/test_js.py`), and shop unit tests are in `addons/website_sale/static/tests/interactions/` and `addons/website_sale/static/tests/builder/`.

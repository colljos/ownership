# Take Ownership addon

`addons/take_ownership` holds all the shop's changes: a condition grade and battery health on products, the back office brand and ten sample devices. Odoo's own modules are unchanged (`README.md`). Its manifest depends on `website_sale`, which brings in `product`, `sale` and `delivery` (`addons/website_sale/__manifest__.py`).

## Layout

| Path | What it holds |
|---|---|
| `addons/take_ownership/__manifest__.py` | Dependencies, data, demo and assets |
| `addons/take_ownership/models/product_template.py` | The two fields |
| `addons/take_ownership/views/product_views.xml` | Back office form, list, kanban and search |
| `addons/take_ownership/views/website_sale_templates.xml` | Shop product page |
| `addons/take_ownership/static/src/` | Grade badge widget, brand SCSS and fonts |
| `addons/take_ownership/demo/` | Sample devices and archiving of Odoo's demo products |
| `addons/take_ownership/static/img/` | Device photos and their `CREDITS.md` |
| `addons/take_ownership/tests/` | Python tests |

## Fields

Both are on `product.template`, so all variants share them and they can be read from a variant (`addons/take_ownership/models/product_template.py`).

| Field | Type | Rules |
|---|---|---|
| `condition_grade` | Selection: `a` A (like new), `b` B (light wear), `c` C (visible wear), `parts` Parts (for repair) | No default, `copy=False` (`addons/take_ownership/models/product_template.py`) |
| `battery_health` | Integer percentage | Optional, `copy=False`, constrained to 0-100; 0 means blank (`addons/take_ownership/models/product_template.py`) |

- The grade is required for Goods (`type == 'consu'`) in the product forms only. There is no database or Python requirement, so imports, quick create and code can make goods without a grade (`addons/take_ownership/views/product_views.xml`).
- Services and combos show neither field, and changing the type away from Goods clears both (`addons/take_ownership/models/product_template.py`).
- The same model in another grade is a separate product; duplicating one leaves both fields blank (`addons/take_ownership/models/product_template.py`).
- Public visitors can read both fields, because neither sets `groups=` (`addons/take_ownership/models/product_template.py`).

## Back office views

All are inheriting views in `addons/take_ownership/views/product_views.xml`.

| Inherits (`product.` prefix) | Adds |
|---|---|
| `product_template_form_view` | Grade with badge; battery number input, plus a progress bar when above 0 (`addons/product/views/product_views.xml`) |
| `product_product_view_form_normalized` | The same two inputs, since this form does not inherit the base one (`addons/product/views/product_views.xml`) |
| `product_template_tree_view` | Grade badge and battery progress bar; the Sales and web shop lists derive from it (`addons/product/views/product_template_views.xml`) |
| `product_template_kanban_view` | Grade badge on the card (`addons/product/views/product_template_views.xml`) |
| `product_template_search_view` | A filter per grade and Group By grade; the variant search derives from it (`addons/product/views/product_views.xml`) |

- The badge is our own field widget, `to_grade_badge`, because the stock `badge` widget cannot give the four values the brand colors (`addons/web/static/src/views/fields/badge/badge_field.js`).
- Badge colors: A Sea Green, B Marigold and C Coral with Midnight text, Parts Cerulean with white text (`.claude/skills/brand/SKILL.md`).
- Battery health uses the stock `progressbar` widget, hidden while the value is 0 (`addons/web/static/src/views/fields/progress_bar/progress_bar_field.js`).

## Web shop

`addons/take_ownership/views/website_sale_templates.xml` inherits `website_sale.product_title`, which both purchasable and unpurchasable pages call (`addons/website_sale/templates/product_page_templates.xml`).

- It shows "Grade" with the full label and, when above 0, "Battery health" with the percentage, as plain text. The shop theme is unchanged (`addons/take_ownership/views/website_sale_templates.xml`).
- Both are template fields, so switching variant needs no JavaScript (`addons/take_ownership/views/website_sale_templates.xml`).

## Back office brand

The assets load into `web.assets_backend` and `web.assets_backend_lazy` only, so the website, portal, login page and reports keep their look (`addons/take_ownership/__manifest__.py`). The loading rules are in [Web client and theming](web_client.md).

- A variables file loaded before Odoo's sets a Midnight navbar, Sea Green primary with Midnight button text, darkened link and heading colors, page background `#F0F4F5`, and Cerulean, Marigold and Raspberry for information, warning and danger (`addons/take_ownership/static/src/scss/primary_variables.scss`).
- Panels are rounded with no outline, and there are no one-edge borders or gradients (`.claude/skills/brand/SKILL.md`).
- Instrument Sans, Instrument Serif and JetBrains Mono ship as font files (Latin and Latin Extended) with `@font-face`; numbers and identifiers use JetBrains Mono (`addons/take_ownership/static/src/fonts`).
- The font files stay out of the asset bundles, so the manifest lists the SCSS files and widget folder instead of globbing `static/src` (`addons/take_ownership/__manifest__.py`).
- There is no dark mode, because Community never turns it on (`addons/web/models/ir_http.py`).

## Sample data

The sample data is listed under `demo` in the manifest, so it loads only in a database created with demo data (`addons/take_ownership/__manifest__.py`, `odoo/tools/config.py`).

- Ten published Goods, one per photo, each with a grade and a price, in internal and eCommerce categories Laptops, Phones, Tablets and Accessories. The charger has no battery figure; AirPods Pro may have one (`addons/take_ownership/demo`, `docs/photos/CREDITS.md`).
- Photos and `CREDITS.md` are copied into the addon (`addons/take_ownership/static/img`).
- The demo products of `product`, `sale`, `delivery` and `website_sale` are archived by external id, which unpublishes them (`addons/take_ownership/demo`, `addons/website/models/mixins.py`).
- Archiving writes `active` on the templates. `action_archive` on variants would refuse the items of the demo combos (`addons/product/models/product_product.py`).
- Products behind delivery methods stay active: Standard delivery, The Poste and Local Delivery (`addons/delivery/data/delivery_data.xml`, `addons/delivery/data/delivery_demo.xml`).
- `website_sale`'s Donation product is ordinary data used by a shop snippet, not a demo product, so it stays active and unpublished (`addons/website_sale/data/donation_data.xml`).
- Demo products of modules installed later are not archived (`addons/take_ownership/demo`).

## Tests

Run them as in the [Test section of AGENTS.md](../../AGENTS.md#test).

- They cover the fields and constraint, form requirements, inheriting views, the shop page, the sample data, the archived demo products and the compiled back office stylesheet (`addons/take_ownership/tests`).
- The grade badge's Hoot test is run by a Python test (`addons/take_ownership/tests/test_js.py`, `addons/take_ownership/static/tests/grade_badge.test.js`).
- Tests that need sample records need a scratch database created with `--with-demo` (`odoo/tools/config.py`).

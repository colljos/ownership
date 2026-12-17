# Plan: Take Ownership

Builds [intent.md](intent.md) as designed in [the addon's spec](../../specs/take_ownership.md).

## Files that change

All code is new, under `addons/take_ownership/`. No Odoo module changes.

| File | Content |
|---|---|
| `__init__.py`, `__manifest__.py` | Version `1.0`, LGPL-3, depends `website_sale`, data, demo and assets |
| `models/__init__.py`, `models/product_template.py` | `condition_grade`, `battery_health`, the 0-100 `models.Constraint`, onchange on `type` |
| `views/product_views.xml` | Inherits the template form, normalized variant form, list, kanban and search |
| `views/website_sale_templates.xml` | Inherits `website_sale.product_title` |
| `static/src/views/fields/grade_badge/` | `to_grade_badge` widget: JS, XML, SCSS |
| `static/src/scss/primary_variables.scss` | Brand variables, loaded before Odoo's |
| `static/src/scss/backend.scss`, `static/src/scss/fonts.scss` | Panels, headings, `@font-face`, monospace numbers |
| `static/src/fonts/` | Instrument Sans, Instrument Serif, JetBrains Mono (`.woff2`) with their OFL licence files |
| `static/img/` | The ten photos and `CREDITS.md`, copied from `docs/photos/` |
| `demo/categories.xml` | Internal and eCommerce categories: Laptops, Phones, Tablets, Accessories |
| `demo/products.xml` | Ten published devices with grade, battery, price and photo, `noupdate` |
| `demo/archive_demo_products.xml` | `write` of `active = False` on 36 demo templates, by external id |
| `tests/__init__.py`, `tests/test_*.py` | Python tests |
| `static/tests/grade_badge.test.js` | Hoot test of the widget |

Outside the addon:

| File | Content |
|---|---|
| `docs/specs/modules.md` | Regenerated with `docs/scripts/list_modules.py` |
| `docs/specs/take_ownership.md`, `docs/specs/web_client.md` | Corrected where the build differs from the design |
| `docs/changes/take-ownership/screenshots/` | The screenshots listed under Proof |

The 36 archived templates are the 33 from `product` demo data (all but Local Delivery), plus Deposit and Chair floor protection from `sale` and Warranty from `website_sale`.

## Order of work

Each step ends with its check passing before the next starts.

1. **Baseline.** Before the addon exists, run the `/product`, `/sale` and `/website_sale` tests in a scratch database with demo data and keep the results.
2. **Skeleton and fields.** Manifest, model and field tests. Check: the addon installs in `ownership_test` and the field tests pass.
3. **Views.** Form, variant quick-create form, list, kanban and search, using the stock `badge` widget for now. Add `type` as an invisible field to the normalized form, which lacks it. Check: view tests pass.
4. **Grade badge.** Widget and Hoot test, then swap it into the views. Check: Hoot test passes and is not skipped.
5. **Sample data.** Photos, categories, devices and archiving. Check: a fresh scratch database shows the ten devices in the shop and none of the archived products.
6. **Shop page.** Template and HTTP test.
7. **Brand.** Download fonts, then variables, then the remaining SCSS. Check in the browser that the styles compiled.
8. **Regression.** Rerun step 1's tests with the addon installed and compare.
9. **Shop database.** Install with `-i take_ownership`, using port 8070.
10. **Screenshots and docs.** Take the screenshots, regenerate `modules.md`, correct the specs and run `docs/scripts/check_paths.py`.

## Risks

| Risk | What we do |
|---|---|
| A required grade in the form breaks Odoo's own tests and tours that create Goods through a form | Step 8 finds them. If any fail, we report them and you decide whether the requirement stays in the view. |
| Odoo tests that use demo products fail once those are archived | Step 8, compared with the baseline |
| Archiving hits the demo combos | Write `active` on templates, not `action_archive`; a test covers it |
| Installing on the shop database archives 36 products there | It is what the intent asks. Unarchiving restores them but does not republish them in the shop. |
| A server is already running on port 8069 | Leave it running and use 8070. It needs a restart to show the addon, which is yours to do. |
| SCSS order: a variable defined too late does nothing, and a compile error leaves the back office unstyled | Check computed colors and fonts in the browser, and the server log |
| Browser tests are skipped silently without `websocket-client` | Run with `uv run --with websocket-client` and search the log for `skipped` |
| The font download needs network access | If it fails, stop and ask rather than link to Google Fonts |
| Product pages have no visible credit for the CC BY-SA photos | Not solved by this plan. Publishing the shop publicly needs a credit line first. |

## Proof

### Tests

Run as in the [Test section of AGENTS.md](../../../AGENTS.md#test), with demo data.

| Test | Shows |
|---|---|
| Fields | Grade values, no default, both fields blank on a copy, battery outside 0-100 rejected, variant reads the template's values |
| Type change | Changing Goods to Service clears both fields |
| Form | A Goods product cannot be saved without a grade; a service can, and shows neither field |
| Views | Form, variant form, list, kanban and search contain the fields; the Sales and web shop lists inherit the columns |
| Filter and group | Each grade filter returns the right devices; grouping by grade works |
| Shop page (HTTP) | A public visitor sees grade and battery; the charger's page shows no battery line |
| Sample data | Ten published devices in four categories, each with a photo and grade |
| Archiving | The listed demo products are inactive and unpublished; delivery method products stay active |
| Grade badge (Hoot) | Each value renders its label and color class; blank renders nothing |
| Regression | `/product`, `/sale` and `/website_sale` results match the baseline; the one known `/product` failure in `AGENTS.md` is expected |

The run must end with `0 failed`, a test count above zero and no skipped tests of ours.

### Screenshots

Taken with Playwright from the shop database, saved in `screenshots/`.

| File | Shows |
|---|---|
| `01-product-form.png` | Phone form: photo, grade badge, battery bar, Midnight navbar |
| `02-product-form-charger.png` | Form with a grade and no battery bar |
| `03-product-list.png` | Ten devices with badges and bars |
| `04-product-kanban.png` | Cards with photos and badges |
| `05-filter-grade.png` | List filtered to one grade |
| `06-group-grade.png` | List grouped by grade |
| `07-shop-list.png` | Shop showing only our devices |
| `08-shop-product.png` | Product page with grade and battery health |
| `09-backoffice-home.png` | Another back office screen in the brand: colors, buttons and fonts |

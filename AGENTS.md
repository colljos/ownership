# AGENTS.md

Odoo 20.0 Community (`odoo/release.py`), forked for Take Ownership, a shop that sells refurbished laptops, phones and tablets (`README.md`).

## Where to look

- How Odoo is built, with a link to each area file: [docs/spec.md](docs/spec.md).
- One line per module in `addons/`: [docs/specs/modules.md](docs/specs/modules.md).
- House rules for addon code are skills in `.claude/skills/odoo-guidelines/SKILL.md`, `.claude/skills/odoo-web-guidelines/SKILL.md`, `.claude/skills/odoo-security/SKILL.md`, `.claude/skills/odoo-review/SKILL.md` and `.claude/skills/odoo-git/SKILL.md`; the shop's colors and fonts are in `.claude/skills/brand/SKILL.md`.

## Rules

- Our changes go in our own addons in `addons/`, such as `addons/take_ownership`. Odoo's own modules, everything else in `addons/` and all of `odoo/`, stay unchanged (`README.md`).
- Extend Odoo by inheriting models, views, templates and assets from our addon, never by editing the original file ([how inheritance works](docs/spec.md)).
- Don't open a pull request: this repo belongs to Odoo's network of forks on GitHub (`README.md`).

## Set up

You need git, uv and PostgreSQL 16 or later, with a database user `odoo` that can create databases; on a Mac that is `createuser --createdb odoo` (`README.md`). Python must be 3.12 to 3.14 (`odoo/release.py`).

The config file `odoo.conf` sits in the repo root and is not committed (`.gitignore`):

```
[options]
db_name = ownership
db_user = odoo
data_dir = .odoo-data
```

On Windows, also add `db_password = odoo` and `db_template = template1` (`README.md`).

Install the packages, then create the shop's database with the web shop and demo data, which takes a few minutes (`README.md`):

```
uv venv --python 3.12
uv pip install -r requirements.txt
uv run python odoo-bin -c odoo.conf -i website_sale --with-demo --stop-after-init
```

## Run

Run this as a **background task** of your agent harness, without `&` or `nohup`; then open http://localhost:8069 and sign in as `admin` / `admin` (`README.md`):

```
uv run python odoo-bin -c odoo.conf
```

- Stop the server by stopping that background task. Ctrl+C is the equivalent for a person at a terminal (`README.md`).
- If port 8069 is already in use, the server there is probably the user's: leave it running and add `--http-port=8070` to yours (`odoo/tools/config.py`).
- Python changes need a restart, and XML or CSV changes need a module update. `--dev=xml` reads views from source files (`odoo/tools/config.py`). `--dev=reload` restarts on code changes only if `watchdog` (or `inotify` on Linux) is installed, and `requirements.txt` lists neither; without it the server just logs a warning (`odoo/service/server.py`).

## Update

Install our addon once with `-i`, then apply later changes with `-u` (`README.md`):

```
uv run python odoo-bin -c odoo.conf -i take_ownership --stop-after-init
uv run python odoo-bin -c odoo.conf -u take_ownership --stop-after-init
```

The addon `addons/take_ownership` is not on the `main` branch; it arrives with the change described in `README.md`.

## Test

Tests write to the database they run in, so use a scratch one with `-d` rather than the shop's. Create it once with the module under test (`odoo/tools/config.py`):

```
uv run python odoo-bin -c odoo.conf -d ownership_test -i take_ownership --with-demo --stop-after-init
```

Then update and run that module's tests:

```
uv run --with websocket-client python odoo-bin -c odoo.conf -d ownership_test --http-port=8070 -u take_ownership --test-tags /take_ownership --stop-after-init
```

- `--test-tags` turns tests on by itself and accepts `/module`, `/module:Class` and `/module:Class.method` (`odoo/tools/config.py`, `odoo/tests/tag_selector.py`).
- Tours and other browser tests need Chrome and the `websocket-client` package, which `requirements.txt` does not list. Without it they are **skipped**, and the run still reports `0 failed` and exits 0 (`odoo/tests/common.py`). `uv run --with websocket-client` adds it for one run.
- Read the log for `skipped`, `ERROR` and the `of N tests` summary; `of 0 tests` means nothing matched (`odoo/tests/result.py`).
- On a clean checkout, `/product` has one failing test with demo data, `test_import_create_product_demo_xls` for `product.pricelist` (`addons/product/tests/test_import_files.py`).
- Delete a scratch database and its filestore with `uv run python odoo-bin db -c odoo.conf drop ownership_test` (`odoo/cli/db.py`).

## Mistakes to avoid if you learned an older Odoo

### Running and testing

- Manifest `version` "18.0.x.y.z" copied from an old addon -> use `x.y`, `x.y.z` or `20.0.x.y.z`; another series silently becomes `installable: False` (warning only). `odoo/modules/module.py`
- Assuming demo data loads by default (or using `--without-demo=all` to stop it) -> demo is off; pass `--with-demo` when creating the database if tests or screens need it. `odoo/tools/config.py`, `odoo/cli/db.py`
- Running on Python 3.8-3.11 or PostgreSQL 12-15 -> minimum is Python 3.12 and PostgreSQL 16. `odoo/release.py`
- Writing QUnit JS tests -> write Hoot tests (`@odoo/hoot` plus `@web/../tests/web_test_helpers`) in the `web.assets_unit_tests` bundle; tours go in `web.assets_tests`. `addons/web/static/tests/env.test.js`, `addons/crm/__manifest__.py`
- Expecting the server to be reachable from other hosts or containers out of the box -> `--http-interface` defaults to `127.0.0.1`. `odoo/tools/config.py`

### Python/ORM

- `_sql_constraints = [...]` -> `_name_uniq = models.Constraint("UNIQUE(name)", "msg")`, and `models.Index` for indexes; the old attribute only logs a warning and is not applied. `odoo/orm/model_classes.py`, `addons/crm/models/crm_lead.py`
- `name_get()` -> define `_compute_display_name`, and `_search_display_name` (not `_name_search`) for searching. `odoo/orm/models.py`
- `from odoo.osv import expression` -> `odoo.osv` does not exist; use `from odoo.fields import Domain` with `&`, `|`, `Domain.AND`, `Domain.OR`. `odoo/orm/domains.py`, `addons/crm/models/crm_team.py`
- `read_group(domain, fields, groupby, lazy=...)` returning dicts -> `_read_group(domain, groupby, aggregates)` returns tuples (`read_group` is its RPC form); UI-style dicts come from `formatted_read_group`. `odoo/orm/models.py`, `addons/web/models/models.py`
- `check_access_rights()` / `check_access_rule()` -> `check_access(op)` or `has_access(op)`; `_check_access` is deprecated too. `odoo/orm/models.py`
- `self._cr`, `self._uid`, `self._context` -> `self.env.cr`, `self.env.uid`, `self.env.context`. `odoo/orm/models.py`, `odoo/upgrade_code/18.5-00-deprecated-properties.py`
- `ir.config_parameter.get_param()` / `set_param()` -> typed `get_str`, `get_bool`, `get_int`, `get_float` and matching `set_*`. `odoo/addons/base/models/ir_config_parameter.py`
- `self.env.registry.clear_cache()` / `clear_caches()` -> `self.env.transaction.invalidate_ormcache()`. `odoo/orm/environments.py`, `odoo/upgrade_code/19.4-00-ormcache-on-transaction.py`
- `tools.ormcache` -> `from odoo.api import ormcache` (or `@api.ormcache`); the old import is deprecated. `odoo/tools/__init__.py`, `odoo/api/__init__.py`
- `from odoo import registry` -> not exported; use `from odoo.modules.registry import Registry`. `odoo/init.py`, `odoo/cli/module.py`
- `@route(type='json')` -> `type='jsonrpc'`; `json` is a deprecated alias. `odoo/http/routing_map.py`
- Passing base64 strings around for `Binary`/`Image` values in Python -> the ORM value is a `BinaryValue` (e.g. `BinaryBytes(data)`); a `str` is decoded as base64 (meant for RPC input) and plain `bytes` raise `TypeError`. `odoo/orm/fields_binary.py`

### Security

- Creating `ir.model.access.csv` -> create `ir.access.csv` in the addon's security folder with columns `id,name,model_id,group_id/id,operation,domain` (`model_id` is the dotted model name, `operation` a subset like `crud` or `r`) and list it in the manifest. `odoo/addons/base/security/ir.access.csv`, `odoo/addons/base/models/ir_access.py`
- Writing `ir.rule` record rules -> there is no separate rule model; put the `domain` on the `ir.access` line. `odoo/addons/base/models/ir_access.py`, `odoo/upgrade_code/19.4-00-ir-access.py`
- Assuming old global/group rule semantics -> lines with a group are permissions (OR-ed), lines without a group are restrictions (AND-ed); a restriction alone grants nothing. `odoo/orm/models.py`
- `groups_id` on users, menus, views, actions -> `group_ids`; `res.users.all_group_ids` includes implied groups and `res.groups.users` is `user_ids`. `odoo/addons/base/models/res_users.py`, `odoo/addons/base/models/res_groups.py`, `odoo/addons/base/models/ir_ui_menu.py`, `odoo/addons/base/models/ir_ui_view.py`, `odoo/addons/base/models/ir_actions.py`
- `category_id` on `res.groups` -> create a `res.groups.privilege` (which has `category_id`) and set `privilege_id` on the group. `odoo/addons/base/security/base_groups.xml`

### XML views and data

- `<tree>`, `view_mode="tree,form"` -> `<list>`, `list,form` (also in xpaths and view refs). `odoo/addons/base/rng/list_view.rng`, `odoo/upgrade_code/17.5-01-tree-to-list.py`
- `attrs="{...}"` and `states=` -> inline expressions: `invisible="state != 'draft'"`, `readonly=`, `required=`, `column_invisible=`; the old attributes raise on validation. `odoo/addons/base/models/ir_ui_view.py`
- `<group expand="0" string="Group By">` in search views -> bare `<group>` (give filters names); the search RNG rejects `expand` and `string` on `group`. `odoo/addons/base/rng/common.rng`, `addons/crm/views/crm_lead_views.xml`
- `<i class="fa fa-user"/>`, `icon="fa-star"` -> Material Symbols: `<i class="oi" data-icon="person"/>`, `icon="star"` (`icon_class="oi-filled"` for filled). `odoo/upgrade_code/19.5-00-material-symbols-icons.py`, `addons/crm/views/crm_lead_views.xml`
- Kanban `<t t-name="kanban-box">` with `oe_kanban_*` markup -> `<t t-name="card">`. `addons/web/static/src/views/card/card_arch_parser.js`, `addons/crm/views/crm_lead_views.xml`
- `<div class="oe_chatter">` with message/follower fields -> `<chatter/>`. `addons/mail/static/src/chatter/web/form_compiler.js`, `addons/crm/views/crm_lead_views.xml`
- Settings views built from `app_settings_block` / `o_setting_box` divs -> `<app>`, `<block title="...">`, `<setting help="...">`. `addons/crm/views/res_config_settings_views.xml`
- `<field type="base64" file="..."/>` -> `type="bytes"`; `base64` is deprecated. `odoo/tools/convert.py`, `odoo/upgrade_code/19.3-00-base64-in-xml.py`
- Passing QWeb template arguments with `<t t-set>` inside `t-call` -> pass them as attributes on the `t-call` node (`name="expr"`, `name.f="text"`, `name.translate="text"`). `odoo/addons/base/models/ir_qweb.py`, `odoo/upgrade_code/19.1-00-t-call.py`
- `start_month` / `end_year` etc. on date search filters -> removed and rejected by the RNG; keep `date="field"` (optionally `default_period`). `odoo/upgrade_code/20.0-00-search-date-filters.py`, `odoo/addons/base/rng/common.rng`

### Web client JS/SCSS

- Owl 2 `useState`, `useRef`, `reactive` from `@odoo/owl` -> Owl 3: `proxy` / `signal`, with `t-ref` bound to a signal (`t-ref="this.rootRef"`). `addons/web/static/lib/owl/owl.js`, `addons/web/static/src/views/kanban/kanban_renderer.js`
- Bare `state.x` / `onClick` in component templates -> prefix component members with `this.`. `addons/web/static/src/views/kanban/kanban_renderer.xml`, `odoo/upgrade_code/owl3-migration.py`
- `static props = {...}` -> `props = useProps({...})` with `t` type validators. `addons/web/static/src/views/kanban/kanban_record.js`, `addons/web/static/src/webclient/settings_form_view/settings/settings_page.js`
- `t-esc` in Owl templates -> `t-out` (`t-esc` is deprecated in Owl 3). `addons/web/static/lib/owl/owl.js`
- Using `@web/owl2/utils` hooks (`useLayoutEffect`, `useSubEnv`, `render`) in new code because existing files do -> it is a migration shim; use native Owl 3. `addons/web/static/src/owl2/owl3_compatibility_layer.js`, `addons/web/static/src/owl2/utils.js`

### Data model

- `res.partner.mobile`, `title`, `company_type`, `company_name` -> these fields are gone (use `phone`; a company is a parent partner), and `is_company` is computed from the commercial entity and VAT. `odoo/addons/base/models/res_partner.py`
- Product `type="product"` or `detailed_type` for stockable goods -> `type` is `consu` / `service` / `combo`; stock tracking is `type="consu"` plus `is_storable=True`. `addons/product/models/product_template.py`, `addons/stock/models/product.py`
- `uom.category`, `uom_po_id` -> units are linked by `relative_uom_id` and `relative_factor`; extra packagings are `product.template.uom_ids`. `addons/uom/models/uom_uom.py`, `addons/product/models/product_template.py`
- `product_uom` / `tax_id` on order lines and moves -> `sale.order.line.product_uom_id` and `tax_ids`; `stock.move.uom_id`. `addons/sale/models/sale_order_line.py`, `addons/stock/models/stock_move.py`

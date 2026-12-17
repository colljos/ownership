# Web client and theming

The back office lives in `addons/web/`. Change it from our own addon (`addons/take_ownership`), never in place; brand values are in `.claude/skills/brand/SKILL.md`.

## Versions and facts that differ from older Odoo

- Owl is 3.0.0-alpha (`addons/web/static/lib/owl/owl.js`), with an Owl 2 bridge in `addons/web/static/src/owl2/owl3_compatibility_layer.js`.
- Static `props` / `defaultProps` throw (`addons/web/static/src/owl2/owl3_compatibility_layer.js`). Declare `props = useProps({...})` with `t` validators, as in `addons/web/static/src/views/fields/badge/badge_field.js`.
- Templates read component members through `this.`, and refs are `signal.ref()` bound by `t-ref="this.root"` (`addons/web/static/src/views/fields/progress_bar/progress_bar_field.xml`).
- New code avoids the bridge hooks (`useEnv`, `useSubEnv`, `useLayoutEffect`, `onWillRender`, `render()`), per `.claude/skills/odoo-web-guidelines/guidelines/javascript.md`.
- `env.debug` and `env.isSmall` were removed and throw: use `DebugModePlugin` and `useService("ui").isSmall` (`addons/web/static/src/env.js`).
- Icons are ligature fonts, `<i class="oi" data-icon="delete">`: Material Symbols, plus `odoo_ui_icons` for names starting `oi_` (`addons/web/static/src/webclient/icons.scss`).
- The Material Symbols fonts are subsets built from `addons/web/tooling/icons/icons_wishlist.txt` by `addons/web/tooling/icons/generate_icons.py`; an unlisted name has no glyph. Known names are in `addons/web/icons.py`.
- Every icon needs `role="img"` plus `aria-hidden` or a label (`.claude/skills/odoo-web-guidelines/guidelines/templates.md`).

## Boot and structure

- Boot: `addons/web/static/src/main.js` calls `startWebClient` in `addons/web/static/src/start.js`, which uses `mountComponent` from `addons/web/static/src/env.js`.
- The HTML shell in `addons/web/views/webclient_templates.xml` loads `web.assets_web` JS, CSS by color scheme, and a print bundle. Its context comes from `webclient_rendering_context` in `addons/web/models/ir_http.py`.
- `WebClient` renders `NavBar`, `ActionContainer` and `MainComponentsContainer` (`addons/web/static/src/webclient/webclient.js`, `addons/web/static/src/webclient/webclient.xml`).
- The navbar draws apps, menus and `systray` registry items (`addons/web/static/src/webclient/navbar/navbar.js`, `addons/web/static/src/webclient/navbar/navbar.xml`).
- Actions run through `ActionPlugin.doAction`, also exposed as the `action` service (`addons/web/static/src/webclient/actions/action_plugin.js`).
- A client action is an entry in the `actions` registry whose key is the `ir.actions.client` tag; it can be a function or a component (`addons/web/static/src/webclient/actions/client_actions.js`, `addons/web/static/src/webclient/actions/action_plugin.js`).

## Registries, services, patching

- `registry.category(name).add(key, value, {sequence, force})`; default sequence 50, duplicate keys throw without `force` (`addons/web/static/src/core/registry.js`).
- Common categories are `fields`, `views`, `view_widgets`, `actions`, `systray`, `main_components`, `services`, `formatters`; see for example `addons/web/static/src/views/fields/badge/badge_field.js` and `addons/web/static/src/views/list/list_view.js`.
- Two service systems coexist. New-style services are Owl `Plugin` classes added with `services.add` (`addons/web/static/src/core/services.js`). Legacy `{dependencies, start}` objects in the `services` registry are started afterwards by `addons/web/static/src/core/legacy_service_starter.js`.
- Some services have both forms, for example `notification` (`addons/web/static/src/core/notifications/notification_plugin.js`). Components can still call `useService` (`addons/web/static/src/core/utils/hooks.js`).
- `patch(obj, extension)` returns an unpatch function and supports `super`; patch `Class.prototype` for instance methods (`addons/web/static/src/core/utils/patch.js`).
- Prefer a registry entry, subclass or `js_class` over `patch`. The guideline accepts patching outside Odoo itself, which includes our addon (`.claude/skills/odoo-web-guidelines/guidelines/javascript.md`).

## Templates

- Extend in place with `t-inherit="web.X" t-inherit-mode="extension"`; `primary` creates a new named copy, as in `addons/web/static/src/webclient/settings_form_view/settings_form_view.xml` (mode handling: `odoo/addons/base/models/assetsbundle.py`).
- Duplicate template names throw, so prefix ours with the module name (`addons/web/static/src/core/templates.js`).

## Views and field widgets

- A view is a descriptor (`Controller`, `Renderer`, `ArchParser`, `Model`, `props`) in the `views` registry: `addons/web/static/src/views/form/form_view.js`, `addons/web/static/src/views/list/list_view.js`, `addons/web/static/src/views/kanban/kanban_view.js`.
- To customise one screen, spread a descriptor, register it under a new key and set `js_class` on the arch (`addons/web/static/src/views/view.js`).
- Graph and pivot are lazy. A key not yet registered makes `addons/web/static/src/views/view.js` load `web.assets_backend_lazy` (or its `_dark` variant), so graph/pivot extensions belong there (`addons/web/__manifest__.py`).
- Kanban arch requires `<t t-name="card">` (`addons/web/static/src/views/card/card_arch_parser.js`). `highlight_color` and `<progressbar field colors sum_field help>` are parsed in `addons/web/static/src/views/kanban/kanban_arch_parser.js`; `colors` must be valid JSON.
- A field widget is `{component, supportedTypes, supportedOptions, extractProps, fieldDependencies}` added to `fields` (`addons/web/static/src/views/fields/badge/badge_field.js`).
- `widget="badge"` (selection, many2one, char): `options="{'color_field': 'int_field'}"` wins over `decoration-*`; no match gives `text-bg-300`, and an empty value renders nothing (`addons/web/static/src/views/fields/badge/badge_field.js`, `addons/web/static/src/views/fields/badge/badge_field.xml`).
- `widget="progressbar"` (integer, float): `options="{'max_value': 'field'}"`, the `title` attribute and `decoration-*` (becomes `bg-*`). Without a max field it is a percentage of 100 (`addons/web/static/src/views/fields/progress_bar/progress_bar_field.js`).
- Badge palette colors are `$o-colors-bg-subtle` and siblings (`addons/web/static/src/scss/primary_variables.scss`, `addons/web/static/src/core/badge/badge.scss`).

## Asset bundles

- `web.assets_backend` is the back office; `web.assets_web` adds boot files; `web.assets_web_dark` adds `*.dark.scss`; `web.assets_frontend` serves website and portal (`addons/web/__manifest__.py`).
- Variable sub-bundles are `web._assets_primary_variables` (`primary_variables.scss`, then every `*.variables.scss` in web) and `web._assets_secondary_variables` (`addons/web/__manifest__.py`).
- Manifest operations: plain string appends, plus `prepend`, `after`, `before`, `replace`, `remove`, `include` (`odoo/addons/base/models/ir_asset.py`).
- Order is: `ir.asset` records with sequence below 16, manifests in dependency order, then other records. A path already listed is not added twice; a missing `before`/`after`/`remove` target raises (`odoo/addons/base/models/ir_asset.py`).
- `prepend` goes to the start of the current (sub-)bundle, not of the outer one (`odoo/addons/base/models/ir_asset.py`).

## SCSS variable chain

Order inside `web.assets_backend` (`addons/web/__manifest__.py`):

1. Bootstrap functions and mixins, then Odoo `functions.scss` and `utils.scss` (`addons/web/__manifest__.py`).
2. Primary variables: `$o-*` defaults (`addons/web/static/src/scss/primary_variables.scss`), navbar ones (`addons/web/static/src/webclient/navbar/navbar.variables.scss`).
3. Secondary variables, including `$o-webclient-background-color` (`addons/web/static/src/scss/secondary_variables.scss`).
4. Bootstrap mapping: `$primary: $o-brand-primary`, `$body-bg`, fonts (`addons/web/static/src/scss/bootstrap_overridden.scss`), then `addons/web/static/src/scss/pre_variables.scss` and Bootstrap.

Nearly everything is `!default`, so **the first definition wins**: our file must load before `addons/web/static/src/scss/primary_variables.scss`. A `!default` assignment loaded after it does nothing.

- Community primary is `#71639e` (`$o-community-color`); `$o-action` and links derive from `$o-brand-primary` (`addons/web/static/src/scss/primary_variables.scss`).
- The navbar uses `$o-brand-odoo`, not `$o-brand-primary`, via `$o-navbar-background` (`addons/web/static/src/webclient/navbar/navbar.variables.scss`).
- Primary button text is hard-coded white in `$o-btns-bs-override`. For Midnight text, predefine the whole `primary` entry, since the merge is shallow (`addons/web/static/src/scss/primary_variables.scss`).

## Overriding the theme (back office only)

Our addon brands the back office this way; what it sets is in [Take Ownership](take_ownership.md). The pattern for its manifest (`addons/take_ownership/__manifest__.py`):

```python
_vars = ('before', 'web/static/src/scss/primary_variables.scss',
         'take_ownership/static/src/scss/primary_variables.scss')
'assets': {
    'web.assets_backend': [_vars,
                           'take_ownership/static/src/scss/fonts.scss',
                           'take_ownership/static/src/scss/backend.scss',
                           'take_ownership/static/src/views/**/*'],
    'web.assets_backend_lazy': [_vars],
}
```

`_vars` is shorthand here: a manifest is read as one literal, so write the tuple out in both bundles (`odoo/modules/module.py`).

- `remove` drops every occurrence of a path, including one added by `before`, so do not glob the variables file and then remove it (`odoo/addons/base/models/ir_asset.py`).
- Do not glob `static/src/**/*` when it holds fonts. A `.woff2` caught by a bundle is a binary asset, `url()` references to it are rewritten to a bundle URL, and all binaries of one bundle get the same URL (`odoo/addons/base/models/assetsbundle.py`).
- A stylesheet that fails to compile fails no ordinary test, so check the compiled bundle in one (`addons/take_ownership/tests/test_assets.py`).

The main settings in our variables file, loaded before Odoo's (names from `addons/web/static/src/scss/primary_variables.scss`, `addons/web/static/src/webclient/navbar/navbar.variables.scss` and `addons/web/static/src/scss/secondary_variables.scss`):

```scss
$o-brand-primary: #06D6A0;
$o-brand-odoo: #073B4C;          // optional: $o-navbar-background alone colors the navbar
$o-navbar-background: #073B4C;
$o-main-text-color: #073B4C;
$o-main-link-color: darken(#06D6A0, 25%); // brand: darken for small text
$o-webclient-background-color: #F0F4F5;
```

- The file cannot use Odoo variables such as `$o-white`, which are not defined yet at that point; Odoo's `o-` SCSS functions are (`addons/web/__manifest__.py`).
- A `*.dark.scss` file added later must be removed from the light bundle, or it leaks into light mode (`addons/web/__manifest__.py`).
- To theme website, portal and reports too, put the `before` in `web._assets_primary_variables` instead: that sub-bundle is included by frontend and report bundles (`addons/web/__manifest__.py`). The website has its own palette on top (`addons/website/__manifest__.py`).
- The browser `theme-color` meta and PWA manifest colors are hard-coded and ignore SCSS (`addons/web/views/webclient_templates.xml`, `addons/web/controllers/webmanifest.py`).

## Fonts

- Defaults are system stacks: override `$o-font-family-sans-serif`, `$o-headings-font-family` and `$o-font-family-monospace`, keeping the `o-add-unicode-support-font((...))` wrapper (`addons/web/static/src/scss/primary_variables.scss`, `addons/web/static/src/scss/utils.scss`).
- `$o-font-family-monospace` is only used in a few places, so style codes and numbers with our own class too (`addons/web/static/src/core/tooltip/tooltip.scss`, `addons/web/static/src/search/control_panel/control_panel.scss`).
- Ship Instrument Sans, Instrument Serif and JetBrains Mono as files in our addon with `@font-face`, not Google Fonts URLs (`.claude/skills/odoo-web-guidelines/guidelines/assets.md`).

## Dark mode

- Community never turns it on: `color_scheme()` returns `"light"` (`addons/web/models/ir_http.py`). Enabling it needs an `ir.http` override in our addon plus a user preference or cookie of our own.
- JS (chart colors, lazy bundle choice) reads the `color_scheme` cookie, not that method, so set both consistently (`addons/web/static/src/views/view.js`, `addons/web/static/src/views/graph/graph_renderer.js`).
- There is no community dark palette, only a few component `*.dark.scss` files such as `addons/web/static/src/core/datetime/datetime_picker.dark.scss`; page, panel (`$o-view-background-color`) and gray scale values are ours to define (`addons/web/static/src/scss/primary_variables.scss`).
- Dark variable overrides must precede the light file: in `web.assets_web_dark` (and `web.assets_backend_lazy_dark`) use `before` with our light variables file as target, so the dark `!default` or plain values win (`odoo/addons/base/models/ir_asset.py`, `addons/web/__manifest__.py`).

## Tests

- Hoot unit tests go in our `static/tests/` as `*.test.js`, added to `web.assets_unit_tests`; source from `web.assets_backend` is already in the test setup bundle (`addons/web/__manifest__.py`).
- Helpers: import from `@web/../tests/web_test_helpers`, defined in `addons/web/static/tests/web_test_helpers.js`. Examples: `addons/web/static/tests/views/fields/badge_field.test.js`.
- Follow the time-freezing and absence-check rules in `.claude/skills/odoo-web-guidelines/guidelines/tests.md`; `.only` and `.debug` fail `HootSuite.test_check_suite`, which belongs to `web`'s tests, not ours (`addons/web/tests/test_js.py`).
- Tours register in `web_tour.tours`, ship in `web.assets_tests` and need a Python `HttpCase` calling `start_tour` (`addons/web/static/tests/tours/test_user_group_settings_tour.js`, `addons/web/tests/test_res_users.py`).
- Interactive run: open `/web/tests` while logged in (`addons/web/controllers/webclient.py`).
- CLI: follow the "Test" section of [AGENTS.md](../../AGENTS.md), including its browser requirements and log checks.
- The tag's module part picks which addon's Hoot tests `WebSuite` and `MobileWebSuite` run; `/web` runs the large core suite (`addons/web/tests/test_js.py`, `odoo/tests/tag_selector.py`).
- One core Hoot suite: use `--test-tags '/web:WebSuite[@web/views/fields]'` in that run, with `web` in place of the updated module (`addons/web/tests/test_js.py`, [AGENTS.md](../../AGENTS.md)).

# Products

The base module is `addons/product/__manifest__.py` (depends `base`, `mail`, `uom`). Our changes go in `addons/take_ownership`; never edit Odoo's modules. Sales orders, stock, web shop pages and theming are covered by their own files in `docs/specs`.

## Models

| Model | Role | File |
|---|---|---|
| `product.template` | The product: name, price, category, type, images | `addons/product/models/product_template.py` |
| `product.product` | The variant that is sold and stocked; `_inherits` the template | `addons/product/models/product_product.py` |
| `product.attribute` | Attribute; `create_variant` is `always`, `dynamic` or `no_variant` | `addons/product/models/product_attribute.py` |
| `product.attribute.value` | Global values of an attribute | `addons/product/models/product_attribute_value.py` |
| `product.template.attribute.line` | Which attribute and values a template uses | `addons/product/models/product_template_attribute_line.py` |
| `product.template.attribute.value` | Per-template value, holds `price_extra` | `addons/product/models/product_template_attribute_value.py` |
| `product.category` | Internal tree; holds `product_properties_definition` | `addons/product/models/product_category.py` |
| `product.tag` | Tags; variants add `additional_product_tag_ids` | `addons/product/models/product_tag.py` |
| `product.pricelist` | Price list and rule resolution | `addons/product/models/product_pricelist.py` |
| `product.pricelist.item` | One price rule | `addons/product/models/product_pricelist_item.py` |

## Templates vs variants

- A field on the template is readable and writable from a variant through `_inherits`. A field on the variant is not visible on the template unless you add a compute and inverse there (`addons/product/models/product_product.py`).
- Mirrored fields `standard_price`, `weight` and `volume` use `_compute_template_field_from_variant_field` and `_set_product_variant_field`; `barcode` and `default_code` have their own compute and inverse, which act only on single-variant templates. A new mirrored field must also be listed in `_get_related_fields_variant_template`, or a value passed to `create` can be lost (`addons/product/models/product_template.py`).
- `_create_variant_ids` runs on create and when `attribute_line_ids` is written. It can create new variants and delete or archive old ones, so data stored on a variant is not carried over by default (only `extra_uom_ids` is) (`addons/product/models/product_template.py`).
- `create_product_product=False` in the context suppresses variant creation; creating a `product.product` sets it itself (`addons/product/models/product_product.py`).
- Variant `lst_price` is stored, computed from `list_price + price_extra`, and can be overridden by hand (on a single-variant product with no configurable attributes, that writes `list_price` instead). A change of `list_price` recomputes it over the override. Variant extra price is derived as `lst_price - list_price` (`addons/product/models/product_product.py`).
- Archiving the last active variant archives the template. Deleting a template's last variant (archived ones counted) also deletes the template unless it has dynamic attributes (`addons/product/models/product_product.py`).

## Categories, properties, images

- `categ_id` is optional. The web shop's customer-facing categories are a different field, `public_categ_ids` (`addons/website_sale/models/product_template.py`).
- `product_properties` gives user-defined fields per category without code. Use a real field for anything the code or web shop relies on (`addons/product/models/product_template.py`).
- Template images come from `image.mixin`: set `image_1920`, and the smaller sizes follow (`odoo/addons/base/models/image_mixin.py`).
- On a variant, `image_1920` falls back to the template; its own image is `image_variant_1920`. Writing `image_1920` on a variant may write to the template (`_set_template_field`) (`addons/product/models/product_product.py`).
- Extra gallery images are `product_template_image_ids`, added by the web shop (`addons/website_sale/models/product_template.py`).

## Pricelists

- Call `_get_product_price` or `_get_product_price_rule`. Rule search is `_get_applicable_rules_domain`, and the first rule passing `_is_applicable_for` wins (`addons/product/models/product_pricelist.py`).
- Precedence is the rule `_order`: `applied_on, min_quantity desc, categ_id desc, id desc` (variant before template before category before global) (`addons/product/models/product_pricelist_item.py`).
- Price math is `_compute_price` and `_compute_base_price` (`addons/product/models/product_pricelist_item.py`); the base value comes from `_price_compute` on the template or variant (`addons/product/models/product_template.py`, `addons/product/models/product_product.py`).
- Pricelist UI needs group `product.group_product_pricelist`, variant UI `product.group_product_variant` (`addons/product/security/product_security.xml`).

## View XML ids to inherit (all prefixed `product.`)

| XML id | What it is | File |
|---|---|---|
| `product_template_form_view` | Base form; parent of both forms below, so a field added here shows on templates and variants | `addons/product/views/product_views.xml` |
| `product_template_only_form_view` | Template form (Attributes & Variants tab, `default_code`, `barcode`) | `addons/product/views/product_template_views.xml` |
| `product_normal_form_view` | Variant form | `addons/product/views/product_views.xml` |
| `product_product_view_form_normalized` | Standalone minimal variant form; does not inherit the base form | `addons/product/views/product_views.xml` |
| `product_template_tree_view` | Template list; sellable and purchasable lists derive from it | `addons/product/views/product_template_views.xml` |
| `product_product_tree_view` | Variant list | `addons/product/views/product_views.xml` |
| `product_template_kanban_view` | Template kanban | `addons/product/views/product_template_views.xml` |
| `product_kanban_view` | Variant kanban | `addons/product/views/product_views.xml` |
| `product_template_search_view` | Template search | `addons/product/views/product_views.xml` |
| `product_search_form_view` | Variant search; primary child of template search that replaces `name`, `product_tag_ids`, `attribute_line_ids` | `addons/product/views/product_views.xml` |
| `product_view_kanban_catalog`, `product_view_search_catalog` | "Add from catalog" screens on orders | `addons/product/views/product_views.xml` |

- Stable form anchors are `group_general`, `group_standard_price`, the `general_information` page and the `categ_id` field (`addons/product/views/product_views.xml`).
- The `sales` page is `invisible="1 or not sale_ok"` in the base; `sale` removes the `1`. A field placed there is hidden without `sale` (`addons/sale/views/product_views.xml`).
- The Sales app's product list is `account.product_template_list_view_sellable_inherit`, derived from the base list (`addons/account/views/product_view.xml`).
- The web shop's product action uses primary list and kanban views ordered by `website_sequence`, derived from the base ones (`addons/website_sale/views/product_views.xml`).

## Adding a field from our addon

Our addon already adds `condition_grade` and `battery_health` to the template; see [Take Ownership](take_ownership.md) (`addons/take_ownership/models/product_template.py`).

Put it on `product.template` unless it really differs per variant. In `addons/take_ownership`, depend on `website_sale` if the shop shows the field (`addons/website_sale/__manifest__.py`).

```python
class ProductTemplate(models.Model):
    _inherit = "product.template"

    x_field = fields.Integer()
```

```xml
<record id="product_template_form_view" model="ir.ui.view">
    <field name="name">product.template.form.inherit.take_ownership</field>
    <field name="model">product.template</field>
    <field name="inherit_id" ref="product.product_template_form_view"/>
    <field name="arch" type="xml">
        <field name="categ_id" position="after">
            <field name="x_field"/>
        </field>
    </field>
</record>
```

- Declare the XML file under `data` in the manifest and import the model file from the package `__init__.py` files, following the layout of `addons/product/__manifest__.py` and `addons/product/models/__init__.py`.
- A field on an existing model needs no new access rows. A new model does, in the `ir.access.csv` format (columns `id,name,model_id,group_id/id,operation,domain`, which also carries record rules) (`addons/product/security/ir.access.csv`).
- Public visitors can read variants, and published saleable templates, so restrict internal-only fields with `groups=`, as `standard_price` does (`addons/website_sale/security/ir.access.csv`, `addons/product/models/product_template.py`).
- `copy` duplicates most stored fields by default (not one2manys unless they set `copy=True`); set `copy=False` for unit-specific data such as a measured figure (`odoo/orm/fields.py`, `odoo/orm/fields_relational.py`).

## How it reaches sales and the web shop

- `sale` extends the template (e.g. `invoice_policy`, `optional_product_ids`) (`addons/sale/models/product_template.py`).
- Order line descriptions are built by `_get_sale_order_line_multiline_description_sale`, the override point for showing a product attribute on quotes. It calls `get_product_multiline_description_sale` only when the product has a `description_sale` (`addons/sale/models/sale_order_line.py`, `addons/product/models/product_product.py`).
- The shop product page gets price and variant data from `_get_combination_info`; shop search is configured in `_search_get_detail` (`addons/website_sale/models/product_template.py`).
- Page rendering values come from `_prepare_product_values` (`addons/website_sale/controllers/main.py`).
- `website_sale` adds an eCommerce page to the base form (publish, categories, ribbon, media) (`addons/website_sale/views/product_views.xml`).

## Other gotchas

- `is_storable` and the quantity fields are declared in `product` itself; `stock` overrides their behaviour (`addons/product/models/product_template.py`, `addons/stock/models/product.py`).
- `standard_price` is company-dependent on the variant and needs `base.group_user` (`addons/product/models/product_product.py`).
- Barcodes are checked for uniqueness per company across templates and variants (`addons/product/models/product_template.py`).
- A product used in a combo cannot be archived (`addons/product/models/product_template.py`).
- An attribute's `create_variant` cannot change once products use it (`addons/product/models/product_attribute.py`).

## Demo data

- Core records: default categories in `addons/product/data/product_data.xml`, attributes such as `product.pa_brand` and `product.pa_color` in `addons/product/data/product_attribute_data.xml`.
- Demo products are in `addons/product/data/product_demo.xml` (with `_demo_configure_variants` in `addons/product/models/product_template.py`), demo attribute values in `addons/product/data/product_attribute_demo.xml`.

## Tests

Run tests as in the [Test section of AGENTS.md](../../AGENTS.md#test), putting the module under test in `-u` and `--test-tags` (`-i` if the scratch database lacks it):

- For product changes that module is `product` with tag `/product`; after changing product views also add `sale` and `website_sale` to both options, because post-install tests only cover modules installed or updated by that run (`odoo/service/server.py`).
- Reuse `ProductCommon`: it runs as a product manager, archives all pricelists, and offers `_enable_pricelists` and `_enable_variants` (`addons/product/tests/common.py`).
- Variant behaviour is covered in `addons/product/tests/test_variants.py`, pricing in `addons/product/tests/test_product_pricelist.py`; new test files must be imported as in `addons/product/tests/__init__.py`.
- JS mock models such as `addons/product/static/tests/mock_server/mock_models/product_template.js` stand in for the server; extend them if a JS test loads a view with a new field (`addons/product/static/tests/product_test_helpers.js`).

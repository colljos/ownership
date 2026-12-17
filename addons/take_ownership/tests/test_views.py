from lxml import etree

from odoo.tests import Form, tagged
from odoo.tests.common import TransactionCase

GRADE_FILTERS = {'grade_a': 'a', 'grade_b': 'b', 'grade_c': 'c', 'grade_parts': 'parts'}


@tagged('post_install', '-at_install')
class TestViews(TransactionCase):

    def _arch(self, model, view_xmlid, view_type):
        view = self.env.ref(view_xmlid)
        arch = self.env[model].get_view(view.id, view_type)['arch']
        return etree.fromstring(arch)

    def _assert_fields(self, model, view_xmlid, view_type, field_names):
        arch = self._arch(model, view_xmlid, view_type)
        for name in field_names:
            self.assertTrue(
                arch.xpath(f'//field[@name="{name}"]'),
                f"{name} is missing from {view_xmlid}",
            )

    def test_views_contain_fields(self):
        both = ['condition_grade', 'battery_health']
        self._assert_fields('product.template', 'product.product_template_only_form_view', 'form', both)
        self._assert_fields('product.product', 'product.product_normal_form_view', 'form', both)
        self._assert_fields('product.product', 'product.product_product_view_form_normalized', 'form', both)
        self._assert_fields('product.template', 'product.product_template_tree_view', 'list', both)
        self._assert_fields('product.template', 'product.product_template_kanban_view', 'kanban', ['condition_grade'])

    def test_sales_and_shop_lists_inherit_columns(self):
        for xmlid in ('account.product_template_list_view_sellable_inherit', 'website_sale.product_template_view_tree_website_sale'):
            self._assert_fields('product.template', xmlid, 'list', ['condition_grade', 'battery_health'])

    def test_search_views_have_grade_filters(self):
        for model, xmlid in (
            ('product.template', 'product.product_template_search_view'),
            ('product.product', 'product.product_search_form_view'),
        ):
            arch = self._arch(model, xmlid, 'search')
            names = arch.xpath('//filter/@name')
            for name in [*GRADE_FILTERS, 'group_by_condition_grade']:
                self.assertIn(name, names)

    def test_filter_and_group_by_grade(self):
        products = self.env['product.template'].create([
            {'name': f"Device {grade}", 'type': 'consu', 'condition_grade': grade}
            for grade in GRADE_FILTERS.values()
        ])
        arch = self._arch('product.template', 'product.product_template_search_view', 'search')
        in_test = [('id', 'in', products.ids)]
        for name, grade in GRADE_FILTERS.items():
            [domain] = arch.xpath(f'//filter[@name="{name}"]/@domain')
            found = self.env['product.template'].search(in_test + eval(domain))
            self.assertEqual(found.mapped('condition_grade'), [grade])
        groups = self.env['product.template']._read_group(in_test, ['condition_grade'], ['__count'])
        self.assertEqual(dict(groups), dict.fromkeys(GRADE_FILTERS.values(), 1))

    def test_goods_form_requires_grade(self):
        form = Form(self.env['product.template'])
        form.name = "No grade"
        form.type = 'consu'
        with self.assertRaisesRegex(AssertionError, 'condition_grade'):
            form.save()
        form.condition_grade = 'a'
        self.assertEqual(form.save().condition_grade, 'a')

    def test_variant_form_requires_grade(self):
        view = 'product.product_product_view_form_normalized'
        form = Form(self.env['product.product'], view=view)
        form.name = "No grade"
        with self.assertRaisesRegex(AssertionError, 'condition_grade'):
            form.save()
        form.condition_grade = 'c'
        self.assertEqual(form.save().condition_grade, 'c')

    def test_service_form_has_neither_field(self):
        form = Form(self.env['product.template'])
        form.name = "Repair"
        form.type = 'service'
        for name in ('condition_grade', 'battery_health'):
            with self.assertRaisesRegex(AssertionError, 'invisible'):
                setattr(form, name, False)
        self.assertFalse(form.save().condition_grade)

    def test_changing_to_service_clears_fields(self):
        product = self.env['product.template'].create({
            'name': "Phone", 'type': 'consu', 'condition_grade': 'a', 'battery_health': 90,
        })
        with Form(product) as form:
            form.type = 'service'
        self.assertFalse(product.condition_grade)
        self.assertFalse(product.battery_health)

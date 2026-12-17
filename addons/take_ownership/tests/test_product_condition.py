from psycopg2 import IntegrityError

from odoo.tests import tagged
from odoo.tests.common import TransactionCase
from odoo.tools import mute_logger


@tagged('post_install', '-at_install')
class TestProductCondition(TransactionCase):

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.phone = cls.env['product.template'].create({
            'name': "Test Phone",
            'type': 'consu',
            'condition_grade': 'b',
            'battery_health': 87,
        })

    def test_grade_values(self):
        selection = self.env['product.template']._fields['condition_grade'].selection
        self.assertEqual(list(selection), [
            ('a', "A (like new)"),
            ('b', "B (light wear)"),
            ('c', "C (visible wear)"),
            ('parts', "Parts (for repair)"),
        ])

    def test_no_default(self):
        product = self.env['product.template'].create({'name': "Blank", 'type': 'consu'})
        self.assertFalse(product.condition_grade)
        self.assertFalse(product.battery_health)

    def test_blank_on_copy(self):
        copy = self.phone.copy()
        self.assertFalse(copy.condition_grade)
        self.assertFalse(copy.battery_health)

    def test_battery_bounds_accepted(self):
        for value in (0, 100):
            self.phone.battery_health = value
            self.phone.flush_recordset()

    @mute_logger('odoo.sql_db')
    def test_battery_out_of_range_rejected(self):
        for value in (-1, 101):
            with self.assertRaises(IntegrityError), self.env.cr.savepoint():
                self.phone.battery_health = value
                self.phone.flush_recordset()

    def test_variant_reads_template_values(self):
        variant = self.phone.product_variant_id
        self.assertEqual(variant.condition_grade, 'b')
        self.assertEqual(variant.battery_health, 87)

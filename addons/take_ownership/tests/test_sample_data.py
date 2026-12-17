from odoo.tests import tagged
from odoo.tests.common import TransactionCase

# External id of each sample device -> (category, grade, has a battery figure)
DEVICES = {
    'macbook_air_m1': ('Laptops', 'a', True),
    'thinkpad_t14': ('Laptops', 'b', True),
    'dell_xps_13': ('Laptops', 'c', True),
    'iphone_13_pro': ('Phones', 'a', True),
    'pixel_6': ('Phones', 'b', True),
    'fairphone_4': ('Phones', 'parts', True),
    'ipad_9': ('Tablets', 'b', True),
    'galaxy_tab_s8_ultra': ('Tablets', 'a', True),
    'usb_c_charger_20w': ('Accessories', 'a', False),
    'airpods_pro': ('Accessories', 'c', True),
}

ARCHIVED = [
    *(f'product.{name}_product_template' for name in (
        'consu_delivery_01', 'consu_delivery_02', 'consu_delivery_03',
        'desk_organizer', 'desk_pad', 'expense_hotel', 'expense_product',
        'monitor_stand', 'office_combo', 'product_delivery_01',
        'product_delivery_02', 'product_order_01', 'product_product_1',
        'product_product_10', 'product_product_12', 'product_product_13',
        'product_product_16', 'product_product_2', 'product_product_20',
        'product_product_22', 'product_product_24', 'product_product_27',
        'product_product_3', 'product_product_5', 'product_product_6',
        'product_product_7', 'product_product_8', 'product_product_9',
        'product_product_furniture',
    )),
    'product.product_product_4_product_template',
    'product.product_product_11_product_template',
    'product.product_template_acoustic_bloc_screens',
    'product.product_template_dining_table',
    'sale.advance_product_0_product_template',
    'sale.product_product_1_product_template',
    'website_sale.product_product_1_product_template',
]

DELIVERY = [
    'delivery.product_product_delivery',
    'delivery.product_product_delivery_poste',
    'product.product_product_local_delivery',
]


@tagged('post_install', '-at_install')
class TestSampleData(TransactionCase):

    def setUp(self):
        super().setUp()
        if not self.env.ref('take_ownership.product_template_macbook_air_m1', raise_if_not_found=False):
            self.skipTest("Needs a database with demo data")

    def test_devices(self):
        for name, (category, grade, has_battery) in DEVICES.items():
            with self.subTest(name):
                product = self.env.ref(f'take_ownership.product_template_{name}')
                self.assertTrue(product.active)
                self.assertTrue(product.is_published)
                self.assertTrue(product.image_1920)
                self.assertEqual(product.type, 'consu')
                self.assertEqual(product.categ_id.name, category)
                self.assertEqual(product.public_categ_ids.mapped('name'), [category])
                self.assertEqual(product.condition_grade, grade)
                self.assertEqual(bool(product.battery_health), has_battery)
                self.assertTrue(product.list_price)

    def test_demo_products_archived_and_unpublished(self):
        self.assertEqual(len(ARCHIVED), 36)
        for xmlid in ARCHIVED:
            with self.subTest(xmlid):
                product = self.env.ref(xmlid)
                self.assertFalse(product.active)
                self.assertFalse(product.is_published)

    def test_delivery_products_stay_active(self):
        for xmlid in DELIVERY:
            with self.subTest(xmlid):
                self.assertTrue(self.env.ref(xmlid).active)

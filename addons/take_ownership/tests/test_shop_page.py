from lxml import html

from odoo.tests import tagged
from odoo.tests.common import HttpCase


@tagged('post_install', '-at_install')
class TestShopPage(HttpCase):

    def _condition_text(self, values):
        product = self.env['product.template'].create({
            'type': 'consu', 'is_published': True, **values,
        })
        # A public visitor: the session is never authenticated.
        response = self.url_open(product.website_url)
        self.assertEqual(response.status_code, 200)
        page = html.fromstring(response.content)
        self.assertIn(product.name, page.text_content())
        blocks = page.find_class('o_take_ownership_condition')
        return " ".join(blocks[0].text_content().split()) if blocks else ""

    def test_visitor_sees_grade_and_battery(self):
        text = self._condition_text({
            'name': "Shop Test Phone", 'condition_grade': 'b', 'battery_health': 87,
        })
        self.assertEqual(text, "Grade: B (light wear) Battery health: 87%")

    def test_no_battery_line_when_blank(self):
        text = self._condition_text({'name': "Shop Test Charger", 'condition_grade': 'a'})
        self.assertEqual(text, "Grade: A (like new)")

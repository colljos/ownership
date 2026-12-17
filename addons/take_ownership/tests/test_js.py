from odoo.tests import tagged

from odoo.addons.web.tests.test_js import HootCommon, unit_test_error_checker


@tagged('post_install', '-at_install')
class TestHoot(HootCommon):

    def test_grade_badge(self):
        suite = self._generate_hash('@take_ownership')
        self.browser_js(
            f'/web/tests?headless&loglevel=2&preset=desktop&timeout=15000&id={suite}',
            "", "", login='admin', timeout=1800,
            success_signal="[HOOT] Test suite succeeded",
            error_checker=unit_test_error_checker,
        )

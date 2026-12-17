from odoo.tests import tagged
from odoo.tests.common import TransactionCase

FONT_FILES = [
    f'/take_ownership/static/src/fonts/{name}.woff2'
    for name in (
        'InstrumentSans-normal-latin', 'InstrumentSerif-normal-latin',
        'JetBrainsMono-normal-latin',
    )
]


@tagged('post_install', '-at_install')
class TestAssets(TransactionCase):

    def test_back_office_stylesheet_compiles_with_the_brand(self):
        # A SCSS error or a rewritten font URL fails no other test.
        bundle = self.env['ir.qweb']._get_asset_bundle('web.assets_web', js=False)
        css = bundle.css().raw.content.decode()
        self.assertFalse(bundle.css_errors)
        self.assertIn('#073b4c', css.lower())
        for url in FONT_FILES:
            self.assertIn(url, css)

{
    'name': 'Take Ownership',
    'version': '1.0',
    'category': 'Sales',
    'summary': 'Condition grades, battery health and the shop brand',
    'author': 'Take Ownership',
    'license': 'LGPL-3',
    'depends': ['website_sale'],
    'data': [
        'views/product_views.xml',
        'views/website_sale_templates.xml',
    ],
    'demo': [
        'demo/categories.xml',
        'demo/products.xml',
        'demo/archive_demo_products.xml',
    ],
    'assets': {
        'web.assets_backend': [
            ('before', 'web/static/src/scss/primary_variables.scss',
             'take_ownership/static/src/scss/primary_variables.scss'),
            # Listed one by one: a glob over static/src would also pick up the
            # fonts as binary assets, which all get the same bundle URL.
            'take_ownership/static/src/scss/fonts.scss',
            'take_ownership/static/src/scss/backend.scss',
            'take_ownership/static/src/views/**/*',
        ],
        'web.assets_backend_lazy': [
            ('before', 'web/static/src/scss/primary_variables.scss',
             'take_ownership/static/src/scss/primary_variables.scss'),
        ],
        'web.assets_unit_tests': [
            'take_ownership/static/tests/**/*',
        ],
    },
}

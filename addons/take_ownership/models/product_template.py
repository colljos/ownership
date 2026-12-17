from odoo import api, fields, models


class ProductTemplate(models.Model):
    _inherit = 'product.template'

    condition_grade = fields.Selection(
        selection=[
            ('a', "A (like new)"),
            ('b', "B (light wear)"),
            ('c', "C (visible wear)"),
            ('parts', "Parts (for repair)"),
        ],
        string="Grade",
        copy=False,
    )
    battery_health = fields.Integer(
        string="Battery Health",
        help="Percentage of the original capacity. Leave at 0 if not known.",
        aggregator=None,
        copy=False,
    )

    _battery_health_range = models.Constraint(
        'CHECK(battery_health >= 0 AND battery_health <= 100)',
        "Battery health must be between 0 and 100.",
    )

    @api.onchange('type')
    def _onchange_type_clear_condition(self):
        if self.type != 'consu':
            self.condition_grade = False
            self.battery_health = 0

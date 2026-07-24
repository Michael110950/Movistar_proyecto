from odoo import models, fields


class TelecomCustomerInherit(models.Model):
    _inherit = 'telecom.customer'

    plan_actual_id = fields.Many2one('telecom.plan', string='Plan actual')
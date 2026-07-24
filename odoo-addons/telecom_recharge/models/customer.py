from odoo import models, fields


class TelecomCustomerRechargeInherit(models.Model):
    _inherit = 'telecom.customer'

    saldo = fields.Float(string='Saldo', default=0.0, digits=(10, 2))

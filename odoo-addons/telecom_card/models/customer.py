from odoo import models, fields


class TelecomCustomerCardInherit(models.Model):
    _inherit = 'telecom.customer'

    tarjeta_ultimos4 = fields.Char(string='Tarjeta (últimos 4 dígitos)', size=4)
    tarjeta_titular = fields.Char(string='Titular de la tarjeta')
    tarjeta_vencimiento = fields.Char(string='Vencimiento (MM/AA)')

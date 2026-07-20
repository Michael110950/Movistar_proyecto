from odoo import models, fields


class TelecomInvoiceInherit(models.Model):
    _inherit = 'telecom.invoice'

    payment_ids = fields.One2many('telecom.payment', 'factura_id', string='Pagos')
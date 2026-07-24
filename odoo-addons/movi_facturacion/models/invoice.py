from odoo import models, fields, api


class TelecomInvoice(models.Model):
    _name = 'telecom.invoice'
    _description = 'Factura de plan móvil'
    _order = 'fecha desc'
    _rec_name = 'numero'

    numero = fields.Char(string='Número', readonly=True, copy=False, default='Nuevo')
    cliente_id = fields.Many2one('telecom.customer', string='Cliente', required=True)
    plan_id = fields.Many2one('telecom.plan', string='Plan', required=True)
    fecha = fields.Date(string='Fecha', default=fields.Date.context_today, required=True)
    subtotal = fields.Float(string='Subtotal', compute='_compute_totales', store=True, digits=(10, 2))
    iva = fields.Float(string='IVA (15%)', compute='_compute_totales', store=True, digits=(10, 2))
    total = fields.Float(string='Total', compute='_compute_totales', store=True, digits=(10, 2))
    estado = fields.Selection([
        ('borrador', 'Borrador'),
        ('emitida', 'Emitida'),
        ('pagada', 'Pagada'),
        ('anulada', 'Anulada'),
    ], string='Estado', default='borrador', required=True)

    @api.depends('plan_id')
    def _compute_totales(self):
        for record in self:
            subtotal = record.plan_id.precio if record.plan_id else 0.0
            record.subtotal = subtotal
            record.iva = subtotal * 0.15
            record.total = subtotal + record.iva

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get('numero', 'Nuevo') == 'Nuevo':
                vals['numero'] = self.env['ir.sequence'].next_by_code('telecom.invoice') or 'Nuevo'
        return super().create(vals_list)
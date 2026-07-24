from odoo import models, fields, api
from odoo.exceptions import ValidationError


class TelecomDeviceOrder(models.Model):
    _name = 'telecom.device.order'
    _description = 'Compra de celular'
    _order = 'fecha desc'
    _rec_name = 'numero'

    numero = fields.Char(string='Número', readonly=True, copy=False, default='Nuevo')
    cliente_id = fields.Many2one('telecom.customer', string='Cliente', required=True)
    device_id = fields.Many2one('telecom.device', string='Celular', required=True)
    precio_unitario = fields.Float(string='Precio unitario', digits=(10, 2))
    subtotal = fields.Float(string='Subtotal', compute='_compute_totales', store=True, digits=(10, 2))
    iva = fields.Float(string='IVA (15%)', compute='_compute_totales', store=True, digits=(10, 2))
    total = fields.Float(string='Total', compute='_compute_totales', store=True, digits=(10, 2))
    metodo_pago = fields.Selection([
        ('efectivo', 'Efectivo'),
        ('tarjeta', 'Tarjeta'),
        ('transferencia', 'Transferencia'),
    ], string='Método de pago', required=True)
    referencia_transferencia = fields.Char(string='N° de comprobante')
    fecha = fields.Date(string='Fecha', default=fields.Date.context_today, required=True)
    estado = fields.Selection([
        ('pendiente', 'Pendiente'),
        ('pagado', 'Pagado'),
        ('cancelado', 'Cancelado'),
    ], string='Estado', default='pendiente', required=True)

    @api.depends('precio_unitario')
    def _compute_totales(self):
        for record in self:
            subtotal = record.precio_unitario or 0.0
            record.subtotal = subtotal
            record.iva = subtotal * 0.15
            record.total = subtotal + record.iva

    @api.constrains('metodo_pago', 'referencia_transferencia', 'cliente_id')
    def _check_metodo_pago(self):
        for record in self:
            if record.metodo_pago == 'tarjeta' and not record.cliente_id.tarjeta_ultimos4:
                raise ValidationError('Este cliente no tiene una tarjeta guardada.')
            if record.metodo_pago == 'transferencia' and (not record.referencia_transferencia or len(record.referencia_transferencia) < 6):
                raise ValidationError('Ingresa un número de comprobante de al menos 6 caracteres para pagos por transferencia.')

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get('numero', 'Nuevo') == 'Nuevo':
                vals['numero'] = self.env['ir.sequence'].next_by_code('telecom.device.order') or 'Nuevo'

            device = self.env['telecom.device'].browse(vals.get('device_id'))
            if not vals.get('precio_unitario'):
                vals['precio_unitario'] = device.precio
            if device.cantidad < 1:
                raise ValidationError(f'No hay stock disponible de {device.nombre}.')

            vals['estado'] = 'pagado' if vals.get('metodo_pago') == 'tarjeta' else 'pendiente'

        records = super().create(vals_list)
        for record in records:
            record.device_id.cantidad -= 1
        return records

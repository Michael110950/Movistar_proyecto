from odoo import models, fields, api
from odoo.exceptions import ValidationError


class TelecomRecharge(models.Model):
    _name = 'telecom.recharge'
    _description = 'Recarga de saldo'
    _order = 'fecha desc'
    _rec_name = 'numero'

    numero = fields.Char(string='Número', readonly=True, copy=False, default='Nuevo')
    cliente_id = fields.Many2one('telecom.customer', string='Cliente', required=True)
    monto = fields.Float(string='Monto', required=True, digits=(10, 2))
    metodo_pago = fields.Selection([
        ('efectivo', 'Efectivo'),
        ('tarjeta', 'Tarjeta'),
        ('transferencia', 'Transferencia'),
    ], string='Método de pago', required=True)
    referencia_transferencia = fields.Char(string='N° de comprobante')
    fecha = fields.Date(string='Fecha', default=fields.Date.context_today, required=True)
    estado = fields.Selection([
        ('pendiente', 'Pendiente'),
        ('confirmada', 'Confirmada'),
    ], string='Estado', default='pendiente', required=True)

    _sql_constraints = [
        ('monto_positivo', 'CHECK(monto > 0)', 'El monto de recarga debe ser mayor a 0.'),
    ]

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
                vals['numero'] = self.env['ir.sequence'].next_by_code('telecom.recharge') or 'Nuevo'
            vals['estado'] = 'confirmada' if vals.get('metodo_pago') == 'tarjeta' else 'pendiente'
        records = super().create(vals_list)
        for record in records:
            if record.estado == 'confirmada':
                record.cliente_id.saldo += record.monto
        return records

    def write(self, vals):
        previamente_pendientes = self.filtered(lambda r: r.estado == 'pendiente')
        result = super().write(vals)
        if vals.get('estado') == 'confirmada':
            for record in previamente_pendientes:
                if record.estado == 'confirmada':
                    record.cliente_id.saldo += record.monto
        return result

from odoo import models, fields, api
from odoo.exceptions import ValidationError


class TelecomPayment(models.Model):
    _name = 'telecom.payment'
    _description = 'Pago de factura'
    _order = 'fecha desc'

    factura_id = fields.Many2one('telecom.invoice', string='Factura', required=True)
    metodo = fields.Selection([
        ('efectivo', 'Efectivo'),
        ('tarjeta', 'Tarjeta'),
        ('transferencia', 'Transferencia'),
    ], string='Método', required=True)
    fecha = fields.Date(string='Fecha', default=fields.Date.context_today, required=True)
    monto = fields.Float(string='Monto', required=True, digits=(10, 2))
    estado = fields.Selection([
        ('pendiente', 'Pendiente'),
        ('confirmado', 'Confirmado'),
    ], string='Estado', default='pendiente', required=True)
    referencia_transferencia = fields.Char(string='N° de comprobante')

    _sql_constraints = [
        ('monto_positivo', 'CHECK(monto > 0)', 'El monto debe ser mayor a 0.'),
    ]

    @api.constrains('monto', 'factura_id')
    def _check_monto_no_excede(self):
        for record in self:
            if not record.factura_id:
                continue
            pagos = self.search([
                ('factura_id', '=', record.factura_id.id),
                ('id', '!=', record.id),
            ])
            total_pagado = sum(pagos.mapped('monto')) + record.monto
            if total_pagado > record.factura_id.total + 0.01:
                raise ValidationError(
                    'El monto excede el total pendiente de la factura. '
                    f'Total factura: {record.factura_id.total:.2f}, ya pagado + este pago: {total_pagado:.2f}'
                )

    @api.constrains('metodo', 'referencia_transferencia', 'factura_id')
    def _check_metodo_pago(self):
        for record in self:
            if record.metodo == 'tarjeta' and not record.factura_id.cliente_id.tarjeta_ultimos4:
                raise ValidationError('Este cliente no tiene una tarjeta guardada.')
            if record.metodo == 'transferencia' and (not record.referencia_transferencia or len(record.referencia_transferencia) < 6):
                raise ValidationError('Ingresa un número de comprobante de al menos 6 caracteres para pagos por transferencia.')

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            vals['estado'] = 'confirmado' if vals.get('metodo') == 'tarjeta' else 'pendiente'
        records = super().create(vals_list)
        records._actualizar_estado_factura()
        return records

    def write(self, vals):
        result = super().write(vals)
        if 'estado' in vals:
            self._actualizar_estado_factura()
        return result

    def _actualizar_estado_factura(self):
        facturas = self.mapped('factura_id')
        for factura in facturas:
            total_confirmado = sum(p.monto for p in factura.payment_ids if p.estado == 'confirmado')
            if total_confirmado >= factura.total - 0.01 and factura.estado != 'anulada':
                factura.estado = 'pagada'

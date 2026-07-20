from odoo import models, fields, api


class TelecomTicket(models.Model):
    _name = 'telecom.ticket'
    _description = 'Ticket de soporte'
    _order = 'fecha desc'
    _rec_name = 'numero'

    numero = fields.Char(string='Número', readonly=True, copy=False, default='Nuevo')
    cliente_id = fields.Many2one('telecom.customer', string='Cliente', required=True)
    categoria = fields.Selection([
        ('tecnico', 'Problema técnico'),
        ('facturacion', 'Facturación'),
        ('sim', 'SIM / Línea'),
        ('plan', 'Cambio de plan'),
        ('otro', 'Otro'),
    ], string='Categoría', required=True)
    descripcion = fields.Text(string='Descripción', required=True)
    prioridad = fields.Selection([
        ('baja', 'Baja'),
        ('media', 'Media'),
        ('alta', 'Alta'),
        ('urgente', 'Urgente'),
    ], string='Prioridad', default='media', required=True)
    estado = fields.Selection([
        ('nuevo', 'Nuevo'),
        ('en_proceso', 'En proceso'),
        ('resuelto', 'Resuelto'),
        ('cerrado', 'Cerrado'),
    ], string='Estado', default='nuevo', required=True)
    fecha = fields.Datetime(string='Fecha', default=fields.Datetime.now, required=True)

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get('numero', 'Nuevo') == 'Nuevo':
                vals['numero'] = self.env['ir.sequence'].next_by_code('telecom.ticket') or 'Nuevo'
        return super().create(vals_list)
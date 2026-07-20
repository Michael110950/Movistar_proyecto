from odoo import models, fields, api
from odoo.exceptions import ValidationError


class TelecomEquipment(models.Model):
    _name = 'telecom.equipment'
    _description = 'Equipo de inventario'
    _order = 'nombre'

    nombre = fields.Char(string='Nombre', required=True)
    tipo = fields.Selection([
        ('router', 'Router'),
        ('antena', 'Antena'),
        ('switch', 'Switch'),
        ('modem', 'Modem'),
        ('otro', 'Otro'),
    ], string='Tipo', required=True)
    cantidad = fields.Integer(string='Cantidad disponible', default=0, required=True)
    stock_minimo = fields.Integer(string='Stock mínimo', default=5)
    alerta_stock = fields.Boolean(string='Bajo stock mínimo', compute='_compute_alerta_stock', store=True)

    _sql_constraints = [
        ('cantidad_no_negativa', 'CHECK(cantidad >= 0)', 'La cantidad no puede ser negativa.'),
    ]

    @api.depends('cantidad', 'stock_minimo')
    def _compute_alerta_stock(self):
        for record in self:
            record.alerta_stock = record.cantidad <= record.stock_minimo

    @api.constrains('cantidad')
    def _check_cantidad(self):
        for record in self:
            if record.cantidad < 0:
                raise ValidationError('La cantidad no puede ser negativa.')
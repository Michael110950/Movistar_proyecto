from odoo import models, fields, api
from odoo.exceptions import ValidationError


class TelecomPlan(models.Model):
    _name = 'telecom.plan'
    _description = 'Plan móvil'
    _rec_name = 'nombre'
    _order = 'precio asc'

    nombre = fields.Char(string='Nombre', required=True)
    precio = fields.Float(string='Precio', required=True, digits=(10, 2))
    gb = fields.Float(string='GB de datos', required=True)
    minutos = fields.Integer(string='Minutos', required=True)
    sms = fields.Integer(string='SMS', required=True)
    velocidad = fields.Selection([
        ('3g', '3G'),
        ('4g', '4G'),
        ('4g_plus', '4G+'),
        ('5g', '5G'),
    ], string='Velocidad', default='4g', required=True)
    estado = fields.Selection([
        ('activo', 'Activo'),
        ('inactivo', 'Inactivo'),
    ], string='Estado', default='activo', required=True)

    _sql_constraints = [
        ('nombre_unique', 'unique(nombre)', 'Ya existe un plan con este nombre.'),
        ('precio_positivo', 'CHECK(precio > 0)', 'El precio debe ser mayor a 0.'),
    ]

    @api.constrains('gb', 'minutos', 'sms')
    def _check_valores_no_negativos(self):
        for record in self:
            if record.gb < 0 or record.minutos < 0 or record.sms < 0:
                raise ValidationError('GB, minutos y SMS no pueden ser negativos.')
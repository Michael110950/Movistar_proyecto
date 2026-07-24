from odoo import models, fields


class TelecomDevice(models.Model):
    _name = 'telecom.device'
    _description = 'Celular en stock'
    _rec_name = 'nombre'
    _order = 'marca, nombre'

    nombre = fields.Char(string='Modelo', required=True, help='Ej: iPhone 15 128GB')
    marca = fields.Char(string='Marca', required=True)
    precio = fields.Float(string='Precio', required=True, digits=(10, 2))
    cantidad = fields.Integer(string='Stock disponible', default=0, required=True)
    estado = fields.Selection([
        ('activo', 'Activo'),
        ('inactivo', 'Inactivo'),
    ], string='Estado', default='activo', required=True)
    imagen = fields.Image(string='Foto', max_width=1024, max_height=1024)

    _sql_constraints = [
        ('precio_positivo', 'CHECK(precio > 0)', 'El precio debe ser mayor a 0.'),
        ('cantidad_no_negativa', 'CHECK(cantidad >= 0)', 'El stock no puede ser negativo.'),
    ]
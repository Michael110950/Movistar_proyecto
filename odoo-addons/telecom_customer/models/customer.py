from odoo import models, fields, api
from odoo.exceptions import ValidationError
import re


class TelecomCustomer(models.Model):
    _name = 'telecom.customer'
    _description = 'Cliente de la operadora móvil'
    _rec_name = 'nombre_completo'

    nombre = fields.Char(string='Nombre', required=True)
    apellido = fields.Char(string='Apellido', required=True)
    nombre_completo = fields.Char(string='Nombre completo', compute='_compute_nombre_completo', store=True)
    cedula = fields.Char(string='Cédula', required=True)
    correo = fields.Char(string='Correo')
    telefono = fields.Char(string='Teléfono')
    direccion = fields.Char(string='Dirección')
    estado = fields.Selection([
        ('activo', 'Activo'),
        ('inactivo', 'Inactivo'),
        ('suspendido', 'Suspendido'),
    ], string='Estado', default='activo', required=True)

    _sql_constraints = [
        ('cedula_unique', 'unique(cedula)', 'Ya existe un cliente con esta cédula.')
    ]

    @api.depends('nombre', 'apellido')
    def _compute_nombre_completo(self):
        for record in self:
            record.nombre_completo = f"{record.nombre or ''} {record.apellido or ''}".strip()

    @api.constrains('cedula')
    def _check_cedula(self):
        for record in self:
            if record.cedula and not re.match(r'^\d{10}$', record.cedula):
                raise ValidationError('La cédula debe tener exactamente 10 dígitos numéricos.')
            
    @api.constrains('cedula')
    def _check_cedula(self):
        for record in self:
            if record.cedula and not re.match(r'^\d{10}$', record.cedula):
                raise ValidationError('La cédula debe tener exactamente 10 dígitos numéricos.')

    @api.constrains('telefono')
    def _check_telefono(self):
        for record in self:
            if record.telefono and not re.match(r'^\d{10}$', record.telefono):
                raise ValidationError('El teléfono debe tener exactamente 10 dígitos numéricos.')        
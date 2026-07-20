from odoo import models, fields, api
from odoo.exceptions import ValidationError
import re


class TelecomSim(models.Model):
    _name = 'telecom.sim'
    _description = 'Tarjeta SIM'
    _rec_name = 'iccid'

    iccid = fields.Char(string='ICCID', required=True)
    imsi = fields.Char(string='IMSI', required=True)
    pin = fields.Char(string='PIN', groups='telecom_core.group_telecom_admin')
    puk = fields.Char(string='PUK', groups='telecom_core.group_telecom_admin')
    estado = fields.Selection([
        ('stock', 'En stock'),
        ('activa', 'Activa'),
        ('suspendida', 'Suspendida'),
        ('baja', 'Dada de baja'),
    ], string='Estado', default='stock', required=True)
    cliente_id = fields.Many2one('telecom.customer', string='Cliente')
    plan_id = fields.Many2one('telecom.plan', string='Plan')

    _sql_constraints = [
        ('iccid_unique', 'unique(iccid)', 'Ya existe una SIM con este ICCID.'),
        ('imsi_unique', 'unique(imsi)', 'Ya existe una SIM con este IMSI.'),
    ]

    @api.constrains('iccid')
    def _check_iccid(self):
        for record in self:
            if record.iccid and not re.match(r'^\d{3}$', record.iccid):
                raise ValidationError('El ICCID debe tener 3 dígitos numéricos.')

    @api.constrains('cliente_id', 'plan_id', 'estado')
    def _check_asignacion(self):
        for record in self:
            if record.estado == 'activa' and not record.cliente_id:
                raise ValidationError('Una SIM activa debe tener un cliente asignado.')
            if record.estado == 'activa' and not record.plan_id:
                raise ValidationError('Una SIM activa debe tener un plan asignado.')
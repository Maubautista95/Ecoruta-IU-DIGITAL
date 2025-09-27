from odoo import models, fields

class Reciclador(models.Model):

    _name = 'ecoruta.reciclador'
    _description = 'Reciclador'
    _order = 'name'

    name = fields.Char(string='Name', required=True)
    
    direccion = fields.Char(string='Dirección')
    
    telefono = fields.Char(string='Teléfono')
    
    email = fields.Char(string='Email')
    
    tipo_identificacion = fields.Selection([
        ('cedula', 'Cédula'),
        ('NIT', 'NIT'),
        ('RUT', 'RUT'),
        ('passport', 'Pasaporte')
    ], string='Tipo de Identificación', default='cedula', required=True)

    numero_identificacion = fields.Char(string='Número de Identificación', required=True)
    
    cuenta_usuario_reciclador = fields.Many2one(
        'res.users',
        string='Cuenta de Usuario Relacionada',
        help='Cuenta de usuario de Odoo asociada a este reciclador',
        ondelete='set null',
        index=True,
    )

    _sql_constraints = [
        ('numero_identificacion_unique', 'unique(numero_identificacion)', 'El número de identificación debe ser único.'),
    ]
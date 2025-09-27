from odoo import models, fields

class Cliente(models.Model):

    _name = 'ecoruta.cliente'
    _description = 'Cliente de Rutas de Recolección de Reciclaje'

    name = fields.Char(string='Nombre', required=True)
    email = fields.Char(string='Correo Electrónico')
    phone = fields.Char(string='Teléfono')
    direccion = fields.Char(string='Dirección')
    ciudad = fields.Char(string='Ciudad')
    codigo_postal = fields.Char(string='Código Postal')
    activo = fields.Boolean(string='Activo', default=True)
    fecha_registro = fields.Date(string='Fecha de Registro', default=fields.Date.today)
    cuenta_usuario_cliente = fields.Many2one(
        'res.users',
        string='Cuenta de Usuario Relacionada',
        help='Cuenta de usuario de Odoo asociada a este cliente',
        ondelete='set null',
        index=True,
    )
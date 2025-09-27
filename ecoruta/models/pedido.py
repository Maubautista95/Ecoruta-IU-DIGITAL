from odoo import models, fields

class PedidoReciclaje(models.Model):
    _name = 'ecoruta.pedido'
    _description = 'Pedido de Reciclaje'
    _order = 'fecha_pedido desc'

    cliente_id = fields.Many2one(
        'ecoruta.cliente',
        string='Cliente',
        required=True
    )

    reciclador_id = fields.Many2one(
        'ecoruta.reciclador',
        string='Reciclador'
    )

    fecha_pedido = fields.Datetime(
        string='Fecha del Pedido',
        default=fields.Datetime.now
    )

    fecha_inicio_recoleccion = fields.Datetime(
        string='Fecha de Inicio de Recolección',
        required=True
    )

    direccion_recoleccion = fields.Char(
        string='Dirección de Recolección',
        related='cliente_id.direccion',
        readonly=True,
        store=True
    )

    #Celular cliente

    celular_cliente = fields.Char(
        string='Celular cliente',
        related='cliente_id.phone',
        readonly=True,
        store=True
    )

    #Celular reciclador

    celular_reciclador = fields.Char(
        string='Celular reciclador',
        related='reciclador_id.telefono',
        readonly=True,
        store=True
    )

    cantidad_kg = fields.Float(
        string='Cantidad aproximada (kg)',
        required=True
    )

    material_tipo = fields.Selection(
        [            
            ('plastico', 'Plástico'),
            ('papel', 'Papel'),
            ('vidrio', 'Vidrio'),
            ('metal', 'Metal'),
            ('quimico', 'Químico'),
            ('organico', 'Orgánico'),
        ],
        string='Tipo de Material',
        required=True
    )

    franja_horaria = fields.Selection(
        [
            ('manana', 'Mañana'),
            ('tarde', 'Tarde'),
            ('noche', 'Noche'),
        ],
        string='Franja Horaria',
        required=True
    )

    estado = fields.Selection(
        [
            ('nuevo', 'Nuevo'),
            ('en_proceso', 'En Proceso'),
            ('completado', 'Completado'),
            ('cancelado', 'Cancelado')
        ],
        string='Estado',
        default='nuevo'
    )
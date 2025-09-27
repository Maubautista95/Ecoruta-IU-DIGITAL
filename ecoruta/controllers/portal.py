from odoo import http
from odoo.http import request
from odoo.exceptions import AccessError, UserError, ValidationError

STEP = 10

class EcorutaPortal(http.Controller):

    @http.route(['/my/ecoruta_orders', '/my/ecoruta_orders/page/<int:page>'], type='http', auth='user', website=True)
    def ecoruta_orders(self, page=1, created=False, **kw):
        user = request.env.user
        Pedido = request.env['ecoruta.pedido']

        # Mostrar pedidos del usuario si es cliente y/o reciclador
        domain = ['|',
                  ('cliente_id.cuenta_usuario_cliente', '=', user.id),
                  ('reciclador_id.cuenta_usuario_reciclador', '=', user.id)]

        total = Pedido.search_count(domain)
        pager = request.website.pager(url='/my/ecoruta_orders', total=total, page=page, step=STEP)

        orders = Pedido.search(domain, order='fecha_pedido desc', limit=STEP, offset=pager['offset'])

        # Read "created" from query string so ?created=1 works
        created = bool(request.params.get('created')) or bool(created)

        values = {
            'orders': orders,
            'pager': pager,
            'created': created,
        }
        # Render the complex list template (renamed to portal_ecoruta_orders_list)
        return request.render('ecoruta.portal_ecoruta_orders_list', values)

    # Formulario de creación (GET) y creación (POST)
    @http.route('/my/ecoruta_orders/new', type='http', auth='user', website=True, methods=['GET', 'POST'])
    def ecoruta_order_new(self, **post):
        user = request.env.user
        Cliente = request.env['ecoruta.cliente'].sudo()
        Reciclador = request.env['ecoruta.reciclador'].sudo()

        # Encontrar el cliente vinculado al usuario
        cliente = Cliente.search([('cuenta_usuario_cliente', '=', user.id)], limit=1)
        if not cliente:
            # Si el usuario no está vinculado a un cliente, no puede crear
            return request.render('ecoruta.portal_msg', {
                'title': 'No puedes crear pedidos',
                'message': 'Tu usuario no está vinculado a un cliente.',
            })

        # Provide list of recyclers to the form (clients can optionally choose one)
        recycladores = Reciclador.search([], order='id')

        if request.httprequest.method == 'POST':
            # Validar campos mínimos
            material = post.get('material_tipo')
            franja = post.get('franja_horaria')
            reciclador_id = post.get('reciclador_id')  # optional

            if not material or not franja:
                return request.render('ecoruta.portal_order_new', {
                    'error': 'Debes seleccionar el tipo de material y la franja horaria.',
                    'material_tipo': material,
                    'franja_horaria': franja,
                    'recycladores': recycladores,
                    'reciclador_id': reciclador_id,
                })

            vals = {
                'cliente_id': cliente.id,
                'material_tipo': material,
                'franja_horaria': franja,
                # reciclador_id no se asigna aquí (se asignará luego)
            }

            # If client selected a reciclador, validate and attach it
            if reciclador_id:
                try:
                    rid = int(reciclador_id)
                except (TypeError, ValueError):
                    rid = None
                if rid:
                    rec = Reciclador.search([('id', '=', rid)], limit=1)
                    if rec:
                        vals['reciclador_id'] = rec.id

            try:
                # No usar sudo: confiamos en ACL + reglas para permitir crear sólo para su cliente
                request.env['ecoruta.pedido'].create(vals)
            except (AccessError, UserError, ValidationError) as e:
                return request.render('ecoruta.portal_order_new', {
                    'error': str(e),
                    'material_tipo': material,
                    'franja_horaria': franja,
                    'recycladores': recycladores,
                    'reciclador_id': reciclador_id,
                })

            # Redirigir a la lista con indicador de creado
            return request.redirect('/my/ecoruta_orders?created=1')

        # GET: mostrar formulario (include recyclers)
        return request.render('ecoruta.portal_order_new', {
            'recycladores': recycladores,
        })

    # Finalizar pedido (cliente o reciclador)
    @http.route('/my/ecoruta_orders/<int:order_id>/complete', type='http', auth='user', website=True, methods=['POST'])
    def ecoruta_order_complete(self, order_id, **post):
        user = request.env.user
        Pedido = request.env['ecoruta.pedido']

        order = Pedido.sudo().browse(order_id)  # sudo para localizar; luego se valida acceso con search
        if not order.exists():
            return request.not_found()

        # Verificar que el usuario tenga derecho (cliente o reciclador)
        can_write = bool(Pedido.search_count([
            ('id', '=', order_id),
            '|',
            ('cliente_id.cuenta_usuario_cliente', '=', user.id),
            ('reciclador_id.cuenta_usuario_reciclador', '=', user.id),
        ]))
        if not can_write:
            return request.render('ecoruta.portal_msg', {
                'title': 'Acceso denegado',
                'message': 'No tienes permisos para finalizar este pedido.',
            })

        if order.estado in ('completado', 'cancelado'):
            return request.redirect('/my/ecoruta_orders')

        # Opcional: exigir reciclador asignado para completar
        if not order.reciclador_id:
            return request.render('ecoruta.portal_msg', {
                'title': 'No se puede completar',
                'message': 'Debes tener un reciclador asignado antes de completar el pedido.',
            })

        # Escribir sin sudo (ACL + regla permitirán si corresponde)
        Pedido.browse(order_id).write({'estado': 'completado'})
        return request.redirect('/my/ecoruta_orders')

    # --- New: recyclers can see available unassigned orders and claim them ---

    @http.route('/my/ecoruta_orders/available', type='http', auth='user', website=True)
    def ecoruta_available_orders(self, **kw):
        user = request.env.user
        Reciclador = request.env['ecoruta.reciclador']
        Pedido = request.env['ecoruta.pedido']

        reciclador = Reciclador.search([('cuenta_usuario_reciclador', '=', user.id)], limit=1)
        if not reciclador:
            return request.render('ecoruta.portal_msg', {
                'title': 'Acceso denegado',
                'message': 'No eres reciclador.',
            })

        # Check that all the recycler's orders are in 'completado' before allowing to claim new ones
        pending_count = Pedido.search_count([('reciclador_id', '=', reciclador.id), ('estado', '!=', 'completado')])
        if pending_count:
            return request.render('ecoruta.portal_msg', {
                'title': 'No disponible',
                'message': 'Debes completar tus pedidos antes de tomar nuevos.',
            })

        orders = Pedido.search([('reciclador_id', '=', False)], order='fecha_pedido desc')
        return request.render('ecoruta.portal_ecoruta_available', {
            'orders': orders,
        })

    @http.route('/my/ecoruta_orders/<int:order_id>/claim', type='http', auth='user', website=True, methods=['POST'])
    def ecoruta_order_claim(self, order_id, **post):
        user = request.env.user
        Reciclador = request.env['ecoruta.reciclador']
        Pedido = request.env['ecoruta.pedido']

        reciclador = Reciclador.search([('cuenta_usuario_reciclador', '=', user.id)], limit=1)
        if not reciclador:
            return request.render('ecoruta.portal_msg', {
                'title': 'Acceso denegado',
                'message': 'No eres reciclador.',
            })

        pending_count = Pedido.search_count([('reciclador_id', '=', reciclador.id), ('estado', '!=', 'completado')])
        if pending_count:
            return request.render('ecoruta.portal_msg', {
                'title': 'No disponible',
                'message': 'Debes completar tus pedidos antes de tomar nuevos.',
            })

        order = Pedido.sudo().browse(order_id)
        if not order.exists() or order.reciclador_id:
            return request.redirect('/my/ecoruta_orders/available')

        # Assign and mark as in process
        order.sudo().write({'reciclador_id': reciclador.id, 'estado': 'en_proceso'})
        return request.redirect('/my/ecoruta_orders/available')
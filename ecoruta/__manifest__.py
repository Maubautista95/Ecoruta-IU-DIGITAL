# -*- coding: utf-8 -*-
{
    'name': "ecoruta",

    'summary': "Proyecto de aplicación de rutas de reciclaje -  IU Digital de Antioquia.",

    'description': """
Long description of module's purpose
    """,

    'author': "Mauricio Bautista Developer",
    'website': "https://www.yourcompany.com",

    # Categories can be used to filter modules in modules listing
    # Check https://github.com/odoo/odoo/blob/15.0/odoo/addons/base/data/ir_module_category_data.xml
    # for the full list
    'category': 'Categorizado',
    'version': '0.1',

    # any module necessary for this one to work correctly
    'depends': ['base', 'portal', 'website'],

    # always loaded
    'data': [
        # 'security/ir.model.access.csv',
        "security/ir.model.access.csv",
        'views/cliente_views.xml',
        'views/reciclador_views.xml',
        'views/pedido_views.xml',
        #'views/portal_views.xml',
        'views/ecoruta_menus.xml',
        #'views/portal_inherit.xml',
        'views/ecoruta_portal_templates.xml',
        "views/portal_ecoruta_orders.xml"
    ],
    # only loaded in demonstration mode
    'demo': [
        'demo/demo.xml',
    ],
    'security': [
        "security/ecoruta_security.xml"
    ]
}


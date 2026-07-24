{
    'name': 'Telecom Payment',
    'version': '1.0',
    'summary': 'Registro de pagos de facturas',
    'category': 'Services',
    'author': 'Michael',
    'license': 'LGPL-3',
    'depends': ['telecom_core', 'movi_facturacion'],
    'data': [
        'security/ir.model.access.csv',
        'views/payment_views.xml',
    ],
    'installable': True,
    'application': False,
}
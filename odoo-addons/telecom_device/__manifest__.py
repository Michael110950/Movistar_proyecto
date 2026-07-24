{
    'name': 'Telecom Device',
    'version': '1.0',
    'summary': 'Venta de celulares',
    'category': 'Services',
    'author': 'Michael',
    'license': 'LGPL-3',
    'depends': ['telecom_core', 'telecom_customer'],
    'data': [
        'security/ir.model.access.csv',
        'data/device_order_sequence.xml',
        'views/device_views.xml',
        'views/device_order_views.xml',
    ],
    'installable': True,
    'application': False,
}
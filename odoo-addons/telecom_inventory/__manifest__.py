{
    'name': 'Telecom Inventory',
    'version': '1.0',
    'summary': 'Inventario de equipos',
    'category': 'Services',
    'author': 'Michael',
    'license': 'LGPL-3',
    'depends': ['telecom_core'],
    'data': [
        'security/ir.model.access.csv',
        'views/equipment_views.xml',
    ],
    'installable': True,
    'application': False,
}
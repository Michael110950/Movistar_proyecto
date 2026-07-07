{
    'name': 'Telecom Customer',
    'version': '1.0',
    'summary': 'Gestión de clientes',
    'category': 'Services',
    'author': 'Michael',
    'depends': ['telecom_core'],
    'data': [
        'security/ir.model.access.csv',
        'views/customer_views.xml',
    ],
    'installable': True,
    'application': False,
}
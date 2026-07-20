{
    'name': 'Telecom SIM',
    'version': '1.0',
    'summary': 'Gestión de tarjetas SIM',
    'category': 'Services',
    'author': 'Michael',
    'license': 'LGPL-3',
    'depends': ['telecom_core', 'telecom_customer', 'telecom_plan'],
    'data': [
        'security/ir.model.access.csv',
        'views/sim_views.xml',
    ],
    'installable': True,
    'application': False,
}
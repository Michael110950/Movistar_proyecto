{
    'name': 'Telecom Plan',
    'version': '1.0',
    'summary': 'Gestión de planes móviles',
    'category': 'Services',
    'author': 'Michael',
    'license': 'LGPL-3',
    'depends': ['telecom_core'],
    'data': [
        'security/ir.model.access.csv',
        'views/plan_views.xml',
    ],
    'installable': True,
    'application': False,
}
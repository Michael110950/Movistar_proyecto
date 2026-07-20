{
    'name': 'Telecom Support',
    'version': '1.0',
    'summary': 'tickets',
    'category': 'Services',
    'author': 'Michael',
    'license': 'LGPL-3',
    'depends': ['telecom_core', 'telecom_customer'],
    'data': [
        'security/ir.model.access.csv',
        'data/ticket_sequence.xml',
        'views/ticket_views.xml',
    ],
    'installable': True,
    'application': False,
}
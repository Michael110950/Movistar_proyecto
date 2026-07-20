{
    'name': 'Telecom Billing',
    'version': '1.0',
    'summary': 'Facturación',
    'category': 'Services',
    'author': 'Michael',
    'license': 'LGPL-3',
    'depends': ['telecom_core', 'telecom_customer', 'telecom_plan'],
    'data': [
        'security/ir.model.access.csv',
        'data/invoice_sequence.xml',
        'views/invoice_views.xml',
    ],
    'installable': True,
    'application': False,
}
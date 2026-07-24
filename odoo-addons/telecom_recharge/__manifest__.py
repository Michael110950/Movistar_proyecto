{
    'name': 'Telecom Recharge',
    'version': '1.0',
    'summary': 'Recargas de saldo',
    'category': 'Services',
    'author': 'Michael',
    'license': 'LGPL-3',
    'depends': ['telecom_core', 'telecom_customer'],
    'data': [
        'security/ir.model.access.csv',
        'data/recharge_sequence.xml',
        'views/customer_saldo_view.xml',
        'views/recharge_views.xml',
    ],
    'installable': True,
    'application': False,
}

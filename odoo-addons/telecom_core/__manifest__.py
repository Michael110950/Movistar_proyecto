{
    'name': 'Telecom Core',
    'version': '1.0',
    'summary': 'Módulo base para Movistar',
    'category': 'Services',
    'author': 'Michael',
    'depends': ['base', 'mail'],
    'data': [
        'security/telecom_security.xml',
        'security/ir.model.access.csv',
        'views/telecom_menu.xml',
    ],
    'installable': True,
    'application': True,
}
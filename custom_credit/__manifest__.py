{
    'name': 'Custom Credit-Control',
    'version': '14.0.1.5.0',
    'depends': [
        'account_credit_control',
        'account',
        'sale_financial_risk',
        'sale_management',
    ],
    'data': [
        'security/security.xml',
        'security/ir.model.access.csv',
        'views/sale_view.xml',
    ],
    'installable': True,
}
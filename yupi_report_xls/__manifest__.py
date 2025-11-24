# -*- coding: utf-8 -*-
{
    'name': 'Yupi Report XLS',
    'version': '18.0',
    'summary': """ Yupi_report_xls Summary """,
    'author': '',
    'website': '',
    'category': '',
    'depends': ['base', 'account', 'l10n_latam_base', 'sales_team'],
    "data": [
        "wizard/account_move_xls.xml",
        "security/ir.model.access.csv"
    ],
    'application': True,
    'installable': True,
    'auto_install': False,
    'license': 'LGPL-3',
}

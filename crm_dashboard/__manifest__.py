# -*- coding: utf-8 -*-
{
    'name' : 'CRM Dashboard',
    'version' : '18.0.1.1.1',
    'summary' : 'Custom CRM Dashboard in Odoo 18',
    'sequence' : '0',
    'category' : 'Sales',
    'description' : 'This module creates interactive custom CRM Dashboard ',
    'author' : 'Cybrosys Techno Solutions',
    'website' : 'https://www.cybrosys.com',
    'maintainer' : 'Cybrosys Techno Solutions',
    'support' : 'Cybrosys Techno Solutions',
    'license' : 'LGPL-3',
    "depends": ["base","crm","sale"],
    'data' : [
            'security/security.xml',
            'views/crm_team_views.xml',
            'views/dashboard_menu.xml',
        ],
    'assets': {
       'web.assets_backend': [
           'crm_dashboard/static/src/xml/tile.xml',
           'crm_dashboard/static/src/js/tile.js',
           'crm_dashboard/static/src/xml/chart.xml',
           'crm_dashboard/static/src/js/chart.js',
           'crm_dashboard/static/src/xml/dashboard.xml',
           'crm_dashboard/static/src/js/dashboard.js',
       ],
    },
}

# -*- coding: utf-8 -*-
{
    'name': "TMO Retrofit",

    'summary': """
        Short (1 phrase/line) summary of the module's purpose, used as
        subtitle on modules listing or apps.openerp.com""",

    'description': """
        Long description of module's purpose
    """,

    'author': "Nokia",
    'website': "https://www.nokia.com",

    # Categories can be used to filter modules in modules listing
    # Check https://github.com/odoo/odoo/blob/15.0/odoo/addons/base/data/ir_module_category_data.xml
    # for the full list
    'category': 'Uncategorized',
    'version': '15.0.1.0.6',

    # any module necessary for this one to work correctly
    'depends': ['dd_mea_volume_all','ks_gantt_view_base','dd_sites_gantt_view'],

    # always loaded
    'data': [
        'data/data.xml',
        'data/ndpc_cron.xml',
        'security/security.xml',
        'security/ir.model.access.csv',
        'views/ahloa_swap_view.xml',
        'views/gc_capacity_market_view.xml',
        'views/crane_usage_view.xml',
        'views/crane_usage_summary.xml',
        'views/prerequisites_stages_view.xml',
        'views/project_stage_progress_view.xml',
        'views/pm_tracker.xml',
        'views/swapped_radios.xml',
        'views/go_email_ri_view.xml',
        'views/market_supplier_email_view.xml',
        'views/ndpc_session_mapping_views.xml',
        'views/fast_tracker_view.xml',
        'views/site_priority_list_view.xml',
        'views/nas_nest_queue_view.xml',
        'views/nap_api_back_data_views.xml',
        'views/tmo_ndpc_views.xml',
        'views/gc_tracker_view.xml',
        'views/supplier_swap_tracker_view.xml',
        'views/tmo_dd_alarms_view.xml',
        'views/menu.xml',
    ],
    # only loaded in demonstration mode
    'demo': [
        'demo/demo.xml',
    ],
    'license': 'LGPL-3',
}

from odoo import models, fields

class CraneUsage(models.Model):
    _name = 'crane.usage'
    _description = 'Crane Usage'

    region = fields.Char(string='Region')
    market = fields.Char(string='Market')
    customer_site_code = fields.Char(string='Customer Site Code')
    smp_name = fields.Char(string='SMP Name')
    scoping_package_crane_required = fields.Char(string='Scoping Package Crane Required')

from odoo import models, fields

class CraneUsageSummary(models.Model):
    _name = 'crane.usage.summary'
    _description = 'Crane Usage Summary'

    region = fields.Char(string='Region')
    market = fields.Char(string='Market')
    customer_site_code = fields.Char(string='Customer Site Code')
    count_of_customer_site_code = fields.Integer(string='Count of Customer Site Code')
    crane_used = fields.Integer(string='Crane Used')
    crane_used_instance = fields.Char(string='Crane Used Instance')





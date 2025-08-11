from odoo import models, fields

class GCCapacityMarket(models.Model):
    _name = 'gc.capacity.market'
    _description = 'GC Capacity Market Wise'

    gc_company = fields.Text('GC COMPANY')
    market = fields.Char('Market')
    gc_mail = fields.Text('GC email')
    day_wise_gc_capacity = fields.Integer('Day wise GC capacity (sites)')
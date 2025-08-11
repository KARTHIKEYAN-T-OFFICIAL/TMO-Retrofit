from odoo import models, fields

class SwappedRadios(models.Model):
    _name = 'swapped.radios'
    _description = 'TMO Swapped Radios'

    region = fields.Char(String="Region")
    market = fields.Char(String="Market")
    site_id = fields.Char(String="Site ID")
    prodname = fields.Char(String="ProdName")
    serial_number = fields.Char(String="Serial Number")
    swap_performed_by = fields.Selection([('nokia', 'Nokia'),('tmo', 'TMO')],String="Swap Performed by")
    
    swap_date = fields.Date(String="Swap Date")
    no_of_radios_swapped = fields.Integer(String="No. of radios Swapped")
    
    status = fields.Selection([('completed', 'Completed'),('partial', 'Partial'),('pending', 'Pending')],String="Status")
    
    notes = fields.Text(String="Notes")
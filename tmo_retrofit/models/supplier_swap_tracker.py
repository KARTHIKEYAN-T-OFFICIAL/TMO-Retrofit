from odoo import models, fields

class SupplierSwapTracker(models.Model):
    _name = 'supplier.swap.tracker'
    _description = 'Supplier Swap Tracker'
    _rec_name = 'site_id'

    date = fields.Date(string="Date")
    popi_form_id = fields.Char(string="POPI Form ID")
    requester_id = fields.Char(string="Requester ID")
    region = fields.Char(string="Region")
    market = fields.Char(string="Market")
    site_id = fields.Char(string="Site ID")
    smp_id = fields.Char(string="SMP ID")
    project_smp_name = fields.Char(string="Project (SMP Name)")
    request_type = fields.Char(string="Request type")
    old_installation_gc = fields.Char(string="Old Installation GC")
    new_installation_gc = fields.Char(string="New Installation GC")
    old_integration_gc = fields.Char(string="Old Integration GC")
    new_integration_gc = fields.Char(string="New Integration GC")
    old_po_gr_status = fields.Char(string="Old PO GR status")
    comments = fields.Text(string="Comments")
    resource = fields.Char(string="Resource Name")
from odoo import models, fields

class GCTracker(models.Model):
    _name = 'gc.tracker'
    _description = 'GC Tracker'
    _rec_name = 'site_id'

    s_no = fields.Char(string="S.No")
    region = fields.Char(string="Region")
    market = fields.Char(string="Market")
    site_id = fields.Char(string="Site ID")
    smp_id = fields.Char(string="SMP ID")
    latitude = fields.Char(string="Latitude")
    longitude = fields.Char(string="Longitude")
    address = fields.Char(string="Street Address")
    site_access = fields.Char(string="Site Access")
    access_note = fields.Text(string="Access Notes")
    site_priority = fields.Char(string="Site Priority (P1, P2, P3)")
    entitlement_date = fields.Char(string="Entitlement Ready Date")
    material_pickup_planned_date = fields.Date(string="Material Pickup Planned Date")
    material_pickup_actual_date = fields.Date(string="Material Pickup Actual Date")
    swap_forecast_week = fields.Char(string="Swap Forecast Week")
    gc_name = fields.Char(string="GC Name")
    crew_lead_name = fields.Char(string="Crew Lead Name")
    crew_contact = fields.Char(string="Crew Contact")
    ndpd_access_crew = fields.Selection([('yes','Yes'),('no','No')],string="NDPd Access for Crew (Y/N)")
    ndpd_session_created = fields.Selection([('yes','Yes'),('no','No')],string="NDPc Session Created (Y/N)")
    crane_require = fields.Selection([('yes','Yes'),('no','No')],string="Crane Required (Y/N)")
    crane_available = fields.Selection([('yes','Yes'),('no','No')],string="Crane Availability (Y/N)")
    crane_notes = fields.Text(string="Cranes Notes (if any)")
    asset_tag = fields.Char(string="Asset Tag")
    outage_approve_status = fields.Char(string="Outage approval Status")
    outage_approve_duration = fields.Char(string="Outage approval duration")
    actual_approve_duration = fields.Char(string="Actual Outage Duration")
    swap_completion_status = fields.Selection([('yes', 'Yes'), ('no', 'No')], string="Swap Completion Status (Y/N)")
    swap_completion_date = fields.Date(string="Swap Completion Date")
    site_cancel = fields.Char(string="Site cancellation / Fallback if any")
    scarp_reference = fields.Char(string="Scrap reference")
    notes = fields.Text(string="Notes")
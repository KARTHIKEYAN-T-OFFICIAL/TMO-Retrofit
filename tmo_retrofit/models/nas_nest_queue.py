from odoo import models, fields

class NasNestQueue(models.Model):
    _name = 'nas.nest.queue'
    _description = 'NAS - NEST Queue'

    market = fields.Char(string="Market")
    site_id = fields.Char(string="Site Id")
    technology = fields.Char(string="Technology")
    current_state = fields.Char(string="Current State (Start time in NEST tool) UTC Timezone")
    revert_on = fields.Char(string="Revert On(End time in NEST tool)UTC Timezone")
    nesting_end_timemarket_timezone = fields.Char(string="NESTing End Time Market Timezone")
    requested_maintenance_hours = fields.Char(string="Requested Maintenance Hours")
    record_id = fields.Char(string="Record Id")
    submitter_nest_data_refreshed = fields.Integer(string="Submitter NEST Data Refreshed - Minutes Ago")
    minutes_left_ubtil_nesting_ends = fields.Integer(string="Minutes left until NESTing ends")
    hours_left_until_nesting_ends = fields.Char(string="Hours left until NESTing ends")
    current_status = fields.Char(string="Current Status")
from odoo import models, fields

class SitePriorityList(models.Model):
    _name = 'site.priority.list'
    _description = 'Site Priority List'

    m_area = fields.Char(string="Area")
    m_market = fields.Char(string="Market")
    s_site_code = fields.Char(string="Site Code")
    pj_project_id = fields.Char(string="PJ:Project ID")
    pj_project_name = fields.Char(string="PJ:Project Name")
    pj_general_contractor = fields.Char(string="PJ:General Contractor")
    priority = fields.Char(string="Priority")
    criteria = fields.Char(string="Criteria")
    expected_complete_date = fields.Date(string="Expected complete Date")
    notes = fields.Text(string="Notes")
    remarks = fields.Text(string="Remarks")
    

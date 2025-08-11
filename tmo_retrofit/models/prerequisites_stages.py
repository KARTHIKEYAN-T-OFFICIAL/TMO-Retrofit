from odoo import models, fields, api
import logging
_logger = logging.getLogger(__name__)



class AhloaSwapProjectGantt(models.Model):
    _name = 'ahloa.swap.prerequisites.stages'
    _description = 'Swap prerequisites Stages'


    name = fields.Char('Name')
    sequence = fields.Integer()
    duration_days = fields.Integer('Duration Days')
    new_type = fields.Selection([
    ('entitlement', 'Entitlement'),
    ('bom_bat', 'BOM submitted in BAT'),
    ('gc_assignment', 'GC Assignment'),
    ('site_smp_creation', 'Site/ SMP Creation'),
    ('bom_aims', 'BOM Received in AIMS'),
    ('spo_assignment', 'SPO Assignment to GC'),
    ('pickup_msl', 'Pick up from MSL by GC'),
    ('ndpc_session', 'NDPc Session'),
    ('crane_manlift', 'Crane/ Manlift requirement'),
    ('access_confirmation', 'Access Confirmation by GC'),
    ('outage_approval', 'Outage Approval Requirement'),
    ('ntp', 'NTP'),
    ('cr_in_cqt', 'CR in CQT as required'),
    ('new_wo_cr_number', 'WO/CR Number')
    ], string="Type")
    
    parent_id = fields.Many2one('ahloa.swap.prerequisites.stages')



    
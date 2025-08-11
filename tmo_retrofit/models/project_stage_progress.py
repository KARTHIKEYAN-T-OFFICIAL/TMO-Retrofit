from odoo import models, fields, api
import logging
import json


_logger = logging.getLogger(__name__)




class AhloaSwapProjectStageProgress(models.Model):
    _name = 'ahloa.swap.project.stage.progress'
    _description = 'Swap Project Stage Progress'

    name = fields.Char(related='stage_id.name')
    ahloa_swap_id = fields.Many2one('ahloa.swap','Swap ID')
    project_id = fields.Char(string="Project ID")
    stage_id = fields.Many2one('ahloa.swap.prerequisites.stages',string="Stage")
    completed_date = fields.Datetime(string='Completed')
    start_date = fields.Date()
    end_date = fields.Date()
    progress = fields.Float("Progress")
    status = fields.Selection([('In Progress','In Progress'),('Done','Done')],default='In Progress')
    stage_color = fields.Char()
    parent_id =  fields.Many2one('ahloa.swap.project.stage.progress') 
    sequence= fields.Integer(related="stage_id.sequence", store=True)

    ks_task_link_json = fields.Char(compute="ks_compute_json_data_task_link")
    ks_task_link_ids = fields.One2many(
        comodel_name='ahloa.swap.task.link',
        inverse_name='ahloa_swap_source_task_id',
        string='Ks_task_link_ids')

    def ks_compute_json_data_task_link(self):
        for rec in self:
            ks_task_link_json = []
            for task_link in rec.ks_task_link_ids:
                ks_task_link_json.append(
                    {
                        'id': task_link.id,
                        'source': task_link.ahloa_swap_source_task_id.id,
                        'target': task_link.ahloa_swap_target_task_id.id,
                        'type': '0',
                    }
                )
            rec.ks_task_link_json = json.dumps(ks_task_link_json)


class AhloaSwapKsTaskLink(models.Model):
    _inherit = 'ks.task.link'
    _name = "ahloa.swap.task.link"

    ahloa_swap_source_task_id = fields.Many2one(comodel_name='ahloa.swap.project.stage.progress', string="Source Task")
    ahloa_swap_target_task_id = fields.Many2one(comodel_name='ahloa.swap.project.stage.progress', string='Target Task')

     

   
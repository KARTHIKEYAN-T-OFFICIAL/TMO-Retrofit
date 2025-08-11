from odoo import models, fields, api
import psycopg2
import logging
from datetime import datetime,timedelta, date
from collections import defaultdict
from odoo.exceptions import ValidationError

_logger = logging.getLogger(__name__)

import pyodbc

class AhloaSwap(models.Model):
    _name = 'ahloa.swap'
    _description = 'Swap Project Details'
    _rec_name = 'site_code'

    area = fields.Char(string="Area")
    market = fields.Char(string="Market")
    site_code = fields.Char(string="Site Code")
    project_id = fields.Char(string="Project ID")
    region = fields.Char(string="Region")
    smp_name = fields.Char(string="SMP Name")
    smp_id = fields.Char(string="SMP ID")
    site_class = fields.Char(string="Site Class")
    program_name = fields.Char(string="Program Name")
    material_availability = fields.Date(string="Material Availability (at WH)")
    spo_to_gc = fields.Char(string="SPO to GC (GC Selection & Crew Selection)")
    entitlement = fields.Date(string="Entitlement")
    crane_requirement = fields.Selection([('yes','Yes'),('no','No')],string="Crane Requirement")
    crane_available = fields.Boolean(string="Crane Available")
    crane_available_date = fields.Date(string="Crane Availability Date")
    gsd_pdm_email = fields.Text(string="GSD PDM email")
    gc_email = fields.Text(string="GC email", compute='_compute_gc_email', store=True)
    day_wise_gc_capacity = fields.Integer('Day wise GC capacity (sites)', store=True)
    gc_capacity_mail = fields.Boolean('GC capacity Changed after Mail Notification')
    gc_material_pickup_status = fields.Text('GC Material Pickup Status')
    ntp_availability = fields.Date(string="NTP Availability")
    site_access = fields.Date(string="Site Access")
    ndpc_session = fields.Date(string="NDPC Session")
    site_forecast_date = fields.Date(string="Site Forecast Date")

    outage_approval = fields.Text('Outage Approval')
    suggested_time_for_kickoff_call = fields.Char('Suggested Time for GDC to Conduct Kickoff Call')
    e911_permission_status = fields.Char('E911 Permission Status')
    work_order_number = fields.Char('Work Order #')
    bts_engineer_on_site = fields.Char('BTS Engineer (If on Site)')
    integration_date_go_email = fields.Date('Integration Date Go Email')
    btse_phone_number_on_site = fields.Char('BTSE Phone Number (If on Site)')
    gc_company = fields.Char('GC Company')
    project_scope_of_work = fields.Text('Project / Scope of Work')
    hub_id = fields.Char('HUB ID')
    ptid = fields.Text('PTID')
    gc_crew_lead = fields.Text('GC CREW LEAD')
    gc_crew_lead_phone_no = fields.Text('GC CREW LEAD PHONE NUMBER')
    csr_port_no = fields.Text('CSR PORT NUMBER')
    commission_integ_date = fields.Date('Commissioning & Integration (RTT)')
    go_mail_status = fields.Text('Go Mail readiness status')
    gc_capacity_market_id = fields.Many2one('gc.capacity.market')

    site_list_received_from_tmo = fields.Date('Site List Received From TMO')
    cr_in_cqt_as_required = fields.Char('CR in CQT as required')
     

    @api.model
    def get_ahloa_swap_details_bulk(self):
        all_data = self.search([])
        for record in all_data:
            try:
                record.get_ahloa_swap_details()
                _logger.info(f"Successfully processing record ID {record.id}")
            except Exception as e:
                _logger.warning(f"Error processing record ID {record.id}: {e}")
        
        return {
            'type': 'ir.actions.act_window',
            'name': 'Site Wise progress',
            'res_model': 'ahloa.swap.project.stage.progress',
            'view_mode': 'tree,form,dd_ks_gantt',
            'target': 'current',
            'domain': [],
            'context': {'search_default_group_by_project_id': 1}
        }

    def get_ahloa_swap_details(self):
        for record in self:
            today = datetime.now().date()
            mbt_id = self.env['tmo.ran.mbt.report.central'].search([('pj_project_id','=',record.project_id)])[0]
            stages = self.env['ahloa.swap.prerequisites.stages'].search([])
            if stages:
                for stage in stages:
                    progress_id = self.env['ahloa.swap.project.stage.progress'].search([('ahloa_swap_id','=',record.id),
                                                                                        ('stage_id','=',stage.id)])
                    if not progress_id:
                        progress_id = self.env['ahloa.swap.project.stage.progress'].create({
                            'ahloa_swap_id': record.id,
                            'stage_id':stage.id,
                            'project_id':record.project_id
                        })
                    
                    if record.site_list_received_from_tmo:
                        if progress_id.stage_id.new_type == 'entitlement':
                            parent_progress_id = self.env['ahloa.swap.project.stage.progress'].search([('ahloa_swap_id','=',record.id),
                                                                                        ('stage_id','=',progress_id.stage_id.parent_id.id)])
                            task_link = self.env['ahloa.swap.task.link'].search([('ahloa_swap_source_task_id','=',parent_progress_id.id),
                                                                     ('ahloa_swap_target_task_id','=',progress_id.id)
                                                                     ])
                            if not task_link:
                                self.env['ahloa.swap.task.link'].create({
                                    'ahloa_swap_source_task_id': parent_progress_id.id,
                                    'ahloa_swap_target_task_id': progress_id.id,
                                    'ks_task_link_type': '0',
                                })
                            parent_id = parent_progress_id.id
                            if record.entitlement:
                                progress_id.write({'start_date':record.site_list_received_from_tmo,
                                                'end_date':record.entitlement,
                                                'status':'Done',
                                                'progress': 100,
                                                'stage_color': '#28c397',
                                                'parent_id':parent_id
                                                })
                            else:

                                duration_days = progress_id.stage_id.duration_days
                                end_date = record.site_list_received_from_tmo + timedelta(days=duration_days + 1)
                                if end_date < today:
                                    end_date = today + timedelta(days=duration_days + 1)

                                progress_id.write({'start_date':record.site_list_received_from_tmo,
                                                'end_date': end_date,
                                                'status':'In Progress',
                                                'progress': 0,
                                                'parent_id':parent_id
                                                })
                            self.env.cr.commit()

                        elif progress_id.stage_id.new_type == 'bom_bat':
                            
                            parent_progress_id = self.env['ahloa.swap.project.stage.progress'].search([('ahloa_swap_id','=',record.id),
                                                                                        ('stage_id','=',progress_id.stage_id.parent_id.id)])
                            task_link = self.env['ahloa.swap.task.link'].search([('ahloa_swap_source_task_id','=',parent_progress_id.id),
                                                                     ('ahloa_swap_target_task_id','=',progress_id.id)
                                                                     ])
                            if not task_link:
                                self.env['ahloa.swap.task.link'].create({
                                    'ahloa_swap_source_task_id': parent_progress_id.id,
                                    'ahloa_swap_target_task_id': progress_id.id,
                                    'ks_task_link_type': '0',
                                })
                            parent_id = parent_progress_id.id

                            if mbt_id.pj_a3850_bom_submitted_bat_finish:
                                
                                progress_id.write({'start_date':record.site_list_received_from_tmo,
                                                'end_date':mbt_id.pj_a3850_bom_submitted_bat_finish,
                                                'status':'Done',
                                                'progress': 100,
                                                'stage_color': '#28c397',
                                                'parent_id':parent_id
                                                })
                            else:

                                duration_days = progress_id.stage_id.duration_days

                                end_date = record.site_list_received_from_tmo + timedelta(days=duration_days + 1)
                                if end_date < today:
                                    end_date = today + timedelta(days=duration_days + 1)
                                progress_id.write({'start_date':record.site_list_received_from_tmo,
                                                'end_date': end_date,
                                                'status':'In Progress',
                                                'progress': 0,
                                                'parent_id':parent_id
                                                })
                            self.env.cr.commit()
                        elif progress_id.stage_id.new_type == 'gc_assignment':
                            



                            



                            parent_progress_id = self.env['ahloa.swap.project.stage.progress'].search([('ahloa_swap_id','=',record.id),
                                                                                        ('stage_id','=',progress_id.stage_id.parent_id.id)]) 
                            task_link = self.env['ahloa.swap.task.link'].search([('ahloa_swap_source_task_id','=',parent_progress_id.id),
                                                                     ('ahloa_swap_target_task_id','=',progress_id.id)
                                                                     ])
                            if not task_link:
                                self.env['ahloa.swap.task.link'].create({
                                    'ahloa_swap_source_task_id': parent_progress_id.id,
                                    'ahloa_swap_target_task_id': progress_id.id,
                                    'ks_task_link_type': '0',
                                })
                            parent_id = parent_progress_id.id
                            if record.gc_company:
                                progress_id.write({'start_date': parent_progress_id.end_date,
                                                'end_date': parent_progress_id.end_date,
                                                'status':'Done',
                                                'progress': 100,
                                                'stage_color': '#28c397',
                                                'parent_id':parent_id
                                                })
                            else:

                                duration_days = progress_id.stage_id.duration_days
                                end_date = parent_progress_id.end_date + timedelta(days=duration_days + 1)
                                if end_date < today:
                                    end_date = today + timedelta(days=duration_days + 1)

                                progress_id.write({'start_date': parent_progress_id.end_date,
                                                'end_date': end_date,
                                                'status':'In Progress',
                                                'progress': 0,
                                                'parent_id':parent_id
                                                })
                            self.env.cr.commit()
                        elif progress_id.stage_id.new_type == 'site_smp_creation':
                            

                            parent_progress_id = self.env['ahloa.swap.project.stage.progress'].search([('ahloa_swap_id','=',record.id),
                                                                                        ('stage_id','=',progress_id.stage_id.parent_id.id)])
                            task_link = self.env['ahloa.swap.task.link'].search([('ahloa_swap_source_task_id','=',parent_progress_id.id),
                                                                     ('ahloa_swap_target_task_id','=',progress_id.id)
                                                                     ])
                            if not task_link:
                                self.env['ahloa.swap.task.link'].create({
                                    'ahloa_swap_source_task_id': parent_progress_id.id,
                                    'ahloa_swap_target_task_id': progress_id.id,
                                    'ks_task_link_type': '0',
                                })
                            parent_id = parent_progress_id.id
                            if record.smp_id:
                                progress_id.write({'start_date': parent_progress_id.end_date,
                                                'end_date': parent_progress_id.end_date,
                                                'status':'Done',
                                                'progress': 100,
                                                'stage_color': '#28c397',
                                                'parent_id':parent_id
                                                })
                            else:
                                duration_days = progress_id.stage_id.duration_days
                                end_date = parent_progress_id.end_date + timedelta(days=duration_days + 1)
                                if end_date < today:
                                    end_date = today + timedelta(days=duration_days + 1)
                                progress_id.write({'start_date': parent_progress_id.end_date,
                                                'end_date': end_date,
                                                'status':'In Progress',
                                                'progress': 0,
                                                'parent_id':parent_id
                                                })
                            self.env.cr.commit()    
                        elif progress_id.stage_id.new_type == 'bom_aims':
                            parent_progress_id = self.env['ahloa.swap.project.stage.progress'].search([('ahloa_swap_id','=',record.id),
                                                                                        ('stage_id','=',progress_id.stage_id.parent_id.id)])
                            task_link = self.env['ahloa.swap.task.link'].search([('ahloa_swap_source_task_id','=',parent_progress_id.id),
                                                                     ('ahloa_swap_target_task_id','=',progress_id.id)
                                                                     ])
                            if not task_link:
                                self.env['ahloa.swap.task.link'].create({
                                    'ahloa_swap_source_task_id': parent_progress_id.id,
                                    'ahloa_swap_target_task_id': progress_id.id,
                                    'ks_task_link_type': '0',
                                })
                            parent_id = parent_progress_id.id
                            if mbt_id.pj_a3875_bom_received_aims_finish:
                                progress_id.write({'start_date': parent_progress_id.end_date,
                                                'end_date': mbt_id.pj_a3875_bom_received_aims_finish,
                                                'status':'Done',
                                                'progress': 100,
                                                'stage_color': '#28c397',
                                                'parent_id':parent_id
                                                })
                            else:
                                duration_days = progress_id.stage_id.duration_days
                                end_date = parent_progress_id.end_date + timedelta(days=duration_days + 1)
                                if end_date < today:
                                    end_date = today + timedelta(days=duration_days + 1)
                                progress_id.write({'start_date': parent_progress_id.end_date,
                                                'end_date': end_date,
                                                'status':'In Progress',
                                                'progress': 0,
                                                'parent_id':parent_id
                                                })
                            self.env.cr.commit()
                        elif progress_id.stage_id.new_type == 'spo_assignment':
                            parent_progress_id = self.env['ahloa.swap.project.stage.progress'].search([('ahloa_swap_id','=',record.id),
                                                                                        ('stage_id','=',progress_id.stage_id.parent_id.id)])
                            task_link = self.env['ahloa.swap.task.link'].search([('ahloa_swap_source_task_id','=',parent_progress_id.id),
                                                                     ('ahloa_swap_target_task_id','=',progress_id.id)
                                                                     ])
                            if not task_link:
                                self.env['ahloa.swap.task.link'].create({
                                    'ahloa_swap_source_task_id': parent_progress_id.id,
                                    'ahloa_swap_target_task_id': progress_id.id,
                                    'ks_task_link_type': '0',
                                })
                            parent_id = parent_progress_id.id
                            if record.spo_to_gc:
                                progress_id.write({'start_date': parent_progress_id.end_date,
                                                'end_date': parent_progress_id.end_date,
                                                'status':'Done',
                                                'progress': 100,
                                                'stage_color': '#28c397',
                                                'parent_id':parent_id
                                                })
                            else:
                                duration_days = progress_id.stage_id.duration_days
                                end_date = parent_progress_id.end_date + timedelta(days=duration_days + 1)
                                if end_date < today:
                                    end_date = today + timedelta(days=duration_days + 1)
                                progress_id.write({'start_date': parent_progress_id.end_date,
                                                'end_date': end_date,
                                                'status':'In Progress',
                                                'progress': 0,
                                                'parent_id':parent_id
                                                })
                            self.env.cr.commit()

                        elif progress_id.stage_id.new_type == 'pickup_msl':
                            
                            parent_progress_id = self.env['ahloa.swap.project.stage.progress'].search([('ahloa_swap_id','=',record.id),
                                                                                        ('stage_id','=',progress_id.stage_id.parent_id.id)])
                            task_link = self.env['ahloa.swap.task.link'].search([('ahloa_swap_source_task_id','=',parent_progress_id.id),
                                                                     ('ahloa_swap_target_task_id','=',progress_id.id)
                                                                     ])
                            if not task_link:
                                self.env['ahloa.swap.task.link'].create({
                                    'ahloa_swap_source_task_id': parent_progress_id.id,
                                    'ahloa_swap_target_task_id': progress_id.id,
                                    'ks_task_link_type': '0',
                                })
                            parent_id = parent_progress_id.id
                            if mbt_id.pj_a3925_msl_pickup_finish:
                                progress_id.write({'start_date': parent_progress_id.end_date,
                                                'end_date': mbt_id.pj_a3925_msl_pickup_finish,
                                                'status':'Done',
                                                'progress': 100,
                                                'stage_color': '#28c397',
                                                'parent_id':parent_id
                                                })
                            else:
                                duration_days = progress_id.stage_id.duration_days
                                end_date = parent_progress_id.end_date + timedelta(days=duration_days + 1)
                                if end_date < today:
                                    end_date = today + timedelta(days=duration_days + 1)
                                progress_id.write({'start_date': parent_progress_id.end_date,
                                                'end_date': end_date,
                                                'status':'In Progress',
                                                'progress': 0,
                                                'parent_id':parent_id
                                                })
                            self.env.cr.commit()

                        elif progress_id.stage_id.new_type == 'ndpc_session':
                            parent_progress_id = self.env['ahloa.swap.project.stage.progress'].search([('ahloa_swap_id','=',record.id),
                                                                                        ('stage_id','=',progress_id.stage_id.parent_id.id)])
                            task_link = self.env['ahloa.swap.task.link'].search([('ahloa_swap_source_task_id','=',parent_progress_id.id),
                                                                     ('ahloa_swap_target_task_id','=',progress_id.id)
                                                                     ])
                            if not task_link:
                                self.env['ahloa.swap.task.link'].create({
                                    'ahloa_swap_source_task_id': parent_progress_id.id,
                                    'ahloa_swap_target_task_id': progress_id.id,
                                    'ks_task_link_type': '0',
                                })
                            parent_id = parent_progress_id.id
                            if record.ndpc_session:
                                progress_id.write({'start_date': record.site_list_received_from_tmo,
                                                'end_date': record.ndpc_session,
                                                'status':'Done',
                                                'progress': 100,
                                                'stage_color': '#28c397',
                                                'parent_id':parent_id
                                                })
                            else:
                                duration_days = progress_id.stage_id.duration_days

                                end_date = record.site_list_received_from_tmo + timedelta(days=duration_days + 1)
                                if end_date < today:
                                    end_date = today + timedelta(days=duration_days + 1)

                                progress_id.write({'start_date': record.site_list_received_from_tmo,
                                                'end_date': end_date,
                                                'status':'In Progress',
                                                'progress': 0,
                                                'parent_id':parent_id
                                                })
                            self.env.cr.commit()
                        elif progress_id.stage_id.new_type == 'crane_manlift':
                            parent_progress_id = self.env['ahloa.swap.project.stage.progress'].search([('ahloa_swap_id','=',record.id),
                                                                                        ('stage_id','=',progress_id.stage_id.parent_id.id)])
                            task_link = self.env['ahloa.swap.task.link'].search([('ahloa_swap_source_task_id','=',parent_progress_id.id),
                                                                     ('ahloa_swap_target_task_id','=',progress_id.id)
                                                                     ])
                            if not task_link:
                                self.env['ahloa.swap.task.link'].create({
                                    'ahloa_swap_source_task_id': parent_progress_id.id,
                                    'ahloa_swap_target_task_id': progress_id.id,
                                    'ks_task_link_type': '0',
                                })
                            parent_id = parent_progress_id.id
                            if record.crane_requirement and record.crane_available_date:
                                progress_id.write({'start_date': parent_progress_id.end_date,
                                                'end_date': record.crane_available_date,
                                                'status':'Done',
                                                'progress': 100,
                                                'stage_color': '#28c397',
                                                'parent_id':parent_id
                                                })
                            else:
                                duration_days = progress_id.stage_id.duration_days

                                end_date = parent_progress_id.end_date + timedelta(days=duration_days + 1)
                                print(end_date,today,"Checking the condition")
                                if end_date < today:
                                    end_date = today + timedelta(days=duration_days + 1)

                                progress_id.write({'start_date': parent_progress_id.end_date,
                                                'end_date': end_date,
                                                'status':'In Progress',
                                                'progress': 0,
                                                'parent_id':parent_id
                                                })
                            self.env.cr.commit()
                        elif progress_id.stage_id.new_type == 'access_confirmation':
                            parent_progress_id = self.env['ahloa.swap.project.stage.progress'].search([('ahloa_swap_id','=',record.id),
                                                                                        ('stage_id','=',progress_id.stage_id.parent_id.id)])
                            task_link = self.env['ahloa.swap.task.link'].search([('ahloa_swap_source_task_id','=',parent_progress_id.id),
                                                                     ('ahloa_swap_target_task_id','=',progress_id.id)
                                                                     ])
                            if not task_link:
                                self.env['ahloa.swap.task.link'].create({
                                    'ahloa_swap_source_task_id': parent_progress_id.id,
                                    'ahloa_swap_target_task_id': progress_id.id,
                                    'ks_task_link_type': '0',
                                })
                            parent_id = parent_progress_id.id
                            if record.site_access:
                                progress_id.write({'start_date': parent_progress_id.end_date,
                                                'end_date': record.site_access,
                                                'status':'Done',
                                                'progress': 100,
                                                'stage_color': '#28c397',
                                                'parent_id':parent_id
                                                })
                            else:
                                duration_days = progress_id.stage_id.duration_days
                                end_date = parent_progress_id.end_date + timedelta(days=duration_days + 1)
                                if end_date < today:
                                    end_date = today + timedelta(days=duration_days + 1)
                                progress_id.write({'start_date': parent_progress_id.end_date,
                                                'end_date': end_date,
                                                'status':'In Progress',
                                                'progress': 0,
                                                'parent_id':parent_id
                                                })
                            self.env.cr.commit()
                        elif progress_id.stage_id.new_type == 'outage_approval':
                            parent_progress_id = self.env['ahloa.swap.project.stage.progress'].search([('ahloa_swap_id','=',record.id),
                                                                                        ('stage_id','=',progress_id.stage_id.parent_id.id)])
                            task_link = self.env['ahloa.swap.task.link'].search([('ahloa_swap_source_task_id','=',parent_progress_id.id),
                                                                     ('ahloa_swap_target_task_id','=',progress_id.id)
                                                                     ])
                            if not task_link:
                                self.env['ahloa.swap.task.link'].create({
                                    'ahloa_swap_source_task_id': parent_progress_id.id,
                                    'ahloa_swap_target_task_id': progress_id.id,
                                    'ks_task_link_type': '0',
                                })
                            parent_id = parent_progress_id.id
                            if record.outage_approval:
                                progress_id.write({'start_date': parent_progress_id.end_date,
                                                'end_date': parent_progress_id.end_date,
                                                'status':'Done',
                                                'progress': 100,
                                                'stage_color': '#28c397',
                                                'parent_id':parent_id
                                                })
                            else:
                                duration_days = progress_id.stage_id.duration_days
                                end_date = parent_progress_id.end_date + timedelta(days=duration_days + 1)
                                if end_date < today:
                                    end_date = today + timedelta(days=duration_days + 1)
                                progress_id.write({'start_date': parent_progress_id.end_date,
                                                'end_date': end_date,
                                                'status':'In Progress',
                                                'progress': 0,
                                                'parent_id':parent_id
                                                })
                            self.env.cr.commit()
                        elif progress_id.stage_id.new_type == 'ntp':
                            parent_progress_id = self.env['ahloa.swap.project.stage.progress'].search([('ahloa_swap_id','=',record.id),
                                                                                        ('stage_id','=',progress_id.stage_id.parent_id.id)])
                            task_link = self.env['ahloa.swap.task.link'].search([('ahloa_swap_source_task_id','=',parent_progress_id.id),
                                                                     ('ahloa_swap_target_task_id','=',progress_id.id)
                                                                     ])
                            if not task_link:
                                self.env['ahloa.swap.task.link'].create({
                                    'ahloa_swap_source_task_id': parent_progress_id.id,
                                    'ahloa_swap_target_task_id': progress_id.id,
                                    'ks_task_link_type': '0',
                                })
                            parent_id = parent_progress_id.id
                            if record.ntp_availability:
                                progress_id.write({'start_date': parent_progress_id.end_date,
                                                'end_date': record.ntp_availability,
                                                'status':'Done',
                                                'progress': 100,
                                                'stage_color': '#28c397',
                                                'parent_id':parent_id
                                                })
                            else:
                                duration_days = progress_id.stage_id.duration_days
                                end_date = parent_progress_id.end_date + timedelta(days=duration_days + 1)
                                if end_date < today:
                                    end_date = today + timedelta(days=duration_days + 1)
                                progress_id.write({'start_date': parent_progress_id.end_date,
                                                'end_date': end_date,
                                                'status':'In Progress',
                                                'progress': 0,
                                                'parent_id':parent_id
                                                })
                            self.env.cr.commit()
                        elif progress_id.stage_id.new_type == 'cr_in_cqt':
                            parent_progress_id = self.env['ahloa.swap.project.stage.progress'].search([('ahloa_swap_id','=',record.id),
                                                                                        ('stage_id','=',progress_id.stage_id.parent_id.id)])
                            task_link = self.env['ahloa.swap.task.link'].search([('ahloa_swap_source_task_id','=',parent_progress_id.id),
                                                                     ('ahloa_swap_target_task_id','=',progress_id.id)
                                                                     ])
                            if not task_link:
                                self.env['ahloa.swap.task.link'].create({
                                    'ahloa_swap_source_task_id': parent_progress_id.id,
                                    'ahloa_swap_target_task_id': progress_id.id,
                                    'ks_task_link_type': '0',
                                })
                            parent_id = parent_progress_id.id
                            if record.cr_in_cqt_as_required:
                                progress_id.write({'start_date': parent_progress_id.end_date,
                                                'end_date': parent_progress_id.end_date,
                                                'status':'Done',
                                                'progress': 100,
                                                'stage_color': '#28c397',
                                                'parent_id':parent_id
                                                })
                            else:
                                duration_days = progress_id.stage_id.duration_days
                                end_date = parent_progress_id.end_date + timedelta(days=duration_days + 1)
                                if end_date < today:
                                    end_date = today + timedelta(days=duration_days + 1)
                                progress_id.write({'start_date': parent_progress_id.end_date,
                                                'end_date': end_date,
                                                'status':'In Progress',
                                                'progress': 0,
                                                'parent_id':parent_id
                                                })
                            self.env.cr.commit()
                        elif progress_id.stage_id.new_type == 'new_wo_cr_number':
                            parent_progress_id = self.env['ahloa.swap.project.stage.progress'].search([('ahloa_swap_id','=',record.id),
                                                                                        ('stage_id','=',progress_id.stage_id.parent_id.id)])
                            task_link = self.env['ahloa.swap.task.link'].search([('ahloa_swap_source_task_id','=',parent_progress_id.id),
                                                                     ('ahloa_swap_target_task_id','=',progress_id.id)
                                                                     ])
                            if not task_link:
                                task_link = self.env['ahloa.swap.task.link'].create({
                                    'ahloa_swap_source_task_id': parent_progress_id.id,
                                    'ahloa_swap_target_task_id': progress_id.id,
                                    'ks_task_link_type': '0',
                                })
                            print(task_link.ahloa_swap_source_task_id,task_link.ahloa_swap_target_task_id,"dddddddddfffffffssssssssss")
                            parent_id = parent_progress_id.id
                            if record.work_order_number:
                                progress_id.write({'start_date': parent_progress_id.end_date,
                                                'end_date': parent_progress_id.end_date,
                                                'status':'Done',
                                                'progress': 100,
                                                'stage_color': '#28c397',
                                                'parent_id':parent_id
                                                })
                            else:
                                duration_days = progress_id.stage_id.duration_days
                                end_date = parent_progress_id.end_date + timedelta(days=duration_days + 1)
                                if end_date < today:
                                    end_date = today + timedelta(days=duration_days + 1)
                                progress_id.write({'start_date': parent_progress_id.end_date,
                                                'end_date': end_date,
                                                'status':'In Progress',
                                                'progress': 0,
                                                'parent_id':parent_id
                                                })
                            

                            


            return {
                'type': 'ir.actions.act_window',
                'name': 'Site Stage Progress',
                'res_model': 'ahloa.swap.project.stage.progress',
                'domain': [('ahloa_swap_id', 'in', self.ids)],
                'view_mode': 'dd_ks_gantt,tree,form',
                'target': 'current',
            }

    @api.onchange('day_wise_gc_capacity')
    def _onchange_check_gc_capacity_required(self):
        if self.day_wise_gc_capacity > 0 and not self.gc_capacity_mail:
            return {
                'warning': {
                    'title': "Validation Warning",
                    'message': "Kindly enable **GC capacity Changed after Mail Notification** button\n Once you received any mail like "
                               "'Assigned GC is over utilised for Forcasted Date -  Change GC or Forcast Date'",
                }
            }
    

    @api.depends('gc_company')
    def _compute_gc_email(self):
        for record in self:
            if record.gc_company:
                gc_market_record = self.env['gc.capacity.market'].search([('gc_company', 'ilike', record.gc_company)],limit=1)
                record.gc_email = gc_market_record.gc_mail if gc_market_record else False

    
    def fetch_data_nas_sql_connectivity(self):
        self.sqlserver_db_connectivity()
    
    
    def sqlserver_db_connectivity(self):
        #target_db_obj = self.env.ref('tmo_retrofit.default_db_data_source_tmo_retrofit_ndpd')
        target_db_obj = self.env['nokia_data_ingestion.data_source'].sudo().search([('name','=','NAS SQL Server')])
        try:
            connection_string = (
                f"DRIVER={{ODBC Driver 17 for SQL Server}};"
                f"SERVER={target_db_obj.sql_host},{target_db_obj.sql_port};"
                f"DATABASE={target_db_obj.sql_database};"
                f"UID={target_db_obj.sql_user};"
                f"PWD={target_db_obj.sql_password};"
            )
            connection = pyodbc.connect(connection_string)
            cursor = connection.cursor()
            cursor.execute("SELECT TOP 1 * FROM Email_Delivery_History;") 
            _logger.info(f"NAM Sql Server Output: {cursor.fetchall()}")
            
            return cursor.fetchall()
    
        except Exception as e:
            _logger.error(f"SQL Server connection failed: {e}")
            return None

    
    
    
    
    def postgres_db_connectivity(self):
        
        #select * from insights.v_ndpd_services_sdbgsdglobal vnss
        # where vnss.country ='United States' 
        # and vnss."customer" like '%T-Mo%' 
        # and vnss.insightshot =true
        
        
        # Reference to the database config record
        target_db_obj = self.env.ref('tmo_retrofit.default_db_data_source_tmo_retrofit_ndpd')

        try:
            # Connect to the PostgreSQL database
            connection = psycopg2.connect(
                host=target_db_obj.sql_host,
                port=target_db_obj.sql_port,
                user=target_db_obj.sql_user,
                password=target_db_obj.sql_password,
                dbname=target_db_obj.sql_database,
                #connect_timeout=5  # optional: connection timeout in seconds
            )

            # Optional: Example of executing a query
            #with connection.cursor() as cursor:
                #cursor.execute("select 'SMP_ID','SMP' from insights.v_ndpd_services_sdbgsdglobal limit 10;")
                #print(cursor.fetchone(),"result query******************")

            return connection

        except Exception as e:
            _logger.error(f"PostgreSQL connection failed: {e}")
            return None


    def fetch_data_smp_gr_date_ndpd(self):
        connection = self.postgres_db_connectivity()
        cursor = connection.cursor()

        cursor.execute(f"""
            select 
            distinct
            vnss."SMP_ID",    
            --mt.operationdescription,
            MAX (CASE WHEN vnss.milestoneid=1555 and vnss."Task Name" like '%MS 1555%' THEN m.mtd_sgrdate end) AS "GR Date"
            FROM insights.v_ndpd_services_sdbgsdglobal AS vnss
            JOIN insights.vw_v_sfg_services_sfmoduletaskdetailcombined AS m ON vnss.ismpid = m.mt_projecttasksmpid
            WHERE 
            m.mtd_internalacceptancedate IS NOT null 
            and customer like '%T-Mobile%'
            and vnss."SMP"='AHLOB Modernization'
            and vnss."Task Name" like '%1555%'
            group by 1
        """)
        query_result = cursor.fetchall()

        cursor.close()
        connection.close()

        
        if query_result:
            self.env.cr.execute("DELETE FROM ahloa_swap_smp_gr_date_details;")
            insert_query = """
                INSERT INTO ahloa_swap_smp_gr_date_details (smp_id, gr_date,
                create_date, write_date)
                VALUES (%s, %s, NOW(), NOW())
            """
            self.env.cr.executemany(insert_query, query_result)
            self.env.cr.commit()
                     


    def automatic_fetch_data(self):


        connection = self.postgres_db_connectivity()
        cursor = connection.cursor()
        project_ids = self.env['ahloa.swap'].search([]).mapped('project_id')
        project_ids = list(set(project_ids))
        
        
        tmo_mbt_ids = self.env['tmo.ran.mbt.report.central'].search([('pj_project_id','not in',project_ids)])
        tmo_project_ids = list(set(tmo_mbt_ids.mapped('pj_project_id')))
        
        if tmo_project_ids:
            project_id_tuple = tuple(tmo_project_ids)
            if len(project_id_tuple) == 1:
                project_id_tuple = f"('{project_id_tuple[0]}')"

            cursor.execute(f"""
                SELECT "SMP_ID", "SMP", "T-Mobile Project_ID",
                "ImplementationVendor","Task Name",
                "mt_plannedstarttime","mt_plannedendtime","mt_actualstarttime","mt_actualendtime"
                FROM insights.v_ndpd_services_sdbgsdglobal vnss
                WHERE vnss.country = 'United States' 
                AND vnss.customer LIKE '%T-Mo%' 
                AND vnss.insightshot = true
                AND "T-Mobile Project_ID" IN {project_id_tuple}
            """)
            query_result = cursor.fetchall()

            cursor.close()
            connection.close()

            
            if query_result:
                insert_query = """
                    INSERT INTO ahloa_swap_smp_details (smp_id, smp_name, t_mobile_project_id, 
                    implementationvendor,task_name,mt_plannedstarttime,mt_plannedendtime,mt_actualstarttime,mt_actualendtime,
                    create_date, write_date)
                    VALUES (%s, %s, %s,%s, %s, %s,%s, %s, %s, NOW(), NOW())
                """
                #self.env.cr.execute("DELETE FROM ahloa_swap_smp_details;")
                self.env.cr.executemany(insert_query, query_result)
                self.env.cr.commit()
            
            for tmo_project_id in tmo_project_ids:
                mbt_id = self.env['tmo.ran.mbt.report.central'].search([('pj_project_id','=',tmo_project_id)])[0]   
                
                smp_id = None
                smp_name = None

                smp_details_id = self.env['ahloa.swap.smp.details'].search([('t_mobile_project_id','=',tmo_project_id)])   
                if smp_details_id:
                    smp_id = smp_details_id[0].smp_id
                    smp_name = smp_details_id[0].smp_name

                implementationvendor = None
                implementationvendor_id = self.env['ahloa.swap.smp.details'].search([('t_mobile_project_id','=',tmo_project_id),
                                                                            '|',('task_name','ilike','1555'),('task_name','ilike','1550')
                                                                            ])   
                if implementationvendor_id:
                    implementationvendor = implementationvendor_id[0].implementationvendor


                #select distinct "ImplementationVendor","Task Name" from insights.v_ndpd_services_sdbgsdglobal where "Task Name" ilike '%1550%' or "Task Name" ilike '%1555%' 


                data = {'area':mbt_id.m_area ,
                        'market': mbt_id.m_market,
                        'site_code':mbt_id.s_site_code,
                        'project_id':mbt_id.pj_project_id,
                        'region':mbt_id.rgn_region,
                        'site_class':mbt_id.s_site_class,
                        'program_name':mbt_id.pj_program_name,
                        'smp_id':smp_id,
                        'smp_name':smp_name,
                        'material_availability':mbt_id.pj_a3875_bom_received_aims_finish,
                        'entitlement':mbt_id.pj_a3710_ran_entitlement_finish,
                        'ntp_availability':mbt_id.pj_a4100_construction_ntp_accepted_gc_finish,
                        'site_forecast_date':mbt_id.pj_p4225_construction_start_finish,
                        'gc_company':implementationvendor
                        }
                self.env['ahloa.swap'].create(data)
                self.env.cr.commit()

    def automatic_fetch_material_pick_up(self):
        ahloa_swap_ids = []
        records = self.env['ahloa.swap'].search([])
        for data in records:
            if data.site_forecast_date:
                implementationvendor_id = self.env['ahloa.swap.smp.details'].search(
                    [('t_mobile_project_id', '=', data.project_id),
                     '|', ('task_name', 'ilike', '1555'), ('task_name', 'ilike', '1550')
                     ])
                # print(implementationvendor_id,'implementationvendor_id')
                if implementationvendor_id:
                    actual_start_date = implementationvendor_id[0].mt_actualendtime
                    if not actual_start_date:
                        mbt_record = self.env['tmo.ran.mbt.report.central'].search([('s_site_code','=',data.site_code)],limit=1)
                        if mbt_record and not mbt_record.pj_a3925_msl_pickup_finish:
                            ahloa_swap_ids.append(data.id)

        # print(ahloa_swap_ids,'ahloa_swap_ids')
        final_process_ids = []
        for id in ahloa_swap_ids:
            record = self.env['ahloa.swap'].search([('id','=',id)])
            if record.entitlement and not record.gc_company and record.material_availability and record.site_access:
                # print('11111111111111111111111')
                if record.crane_requirement == 'yes' and record.crane_available_date:
                    final_process_ids.append(record.id)
                if record.crane_requirement == 'no':
                    final_process_ids.append(record.id)
            elif record.entitlement and record.gc_company and record.material_availability and record.site_access and record.gc_capacity_mail != True:
                # print('2222222222222222222222')
                if record.crane_requirement == 'yes' and record.crane_available_date:
                    final_process_ids.append(record.id)
                if record.crane_requirement == 'no':
                    final_process_ids.append(record.id)
            elif record.entitlement and record.gc_company and record.material_availability and record.site_access and record.gc_capacity_mail != False:
                # print('2222222222222222222222')
                if record.crane_requirement == 'yes' and record.crane_available_date:
                    final_process_ids.append(record.id)
                if record.crane_requirement == 'no':
                    final_process_ids.append(record.id)
            elif (record.entitlement and ( record.crane_requirement is False or
                        record.material_availability is False or record.site_access is False)
                    ):
                # print('3333333333333333333')
                if record.gc_company:
                    final_process_ids.append(record.id)
                else:
                    final_process_ids.append(record.id)

        # print(final_process_ids,'final_process_ids')

        gc_capacity_map = {}
        # Fetch all GC records
        all_gc_records = self.env['gc.capacity.market'].search([])
        for gc in all_gc_records:
            key = (gc.gc_company, gc.market)
            gc_capacity_map[key] = gc.day_wise_gc_capacity

        # print(gc_capacity_map, 'Initial gc_capacity_map')

        gc_recom = []
        mail_input = []
        subject = []
        cc = []
        for item in final_process_ids:
            line = self.env['ahloa.swap'].search([('id', '=', item)])
            # print(line.site_forecast_date,'line.site_forecast_date')
            site_forecast_date = line.site_forecast_date
            today = date.today()
            days_difference = (site_forecast_date - today).days
            # print(days_difference,'days_difference')
            gc_record = self.env['gc.capacity.market'].search(
                [('gc_company', 'ilike', line.gc_company), ('market', '=', line.market)])

            if days_difference <= 15 and ( line.crane_requirement is False or
                        line.material_availability is False or line.site_access is False):
                # print('if days_difference <= 15 and line.gc_company:')
                if line.gc_company:
                    subject.append('GC Assigned - Pre-requisites Pending')
                    line.gc_material_pickup_status = 'GC Assignment & Pre-requisites Pending'

                    pj_a3925_msl_pickup = self.env['tmo.ran.mbt.report.central'].search(
                        [('s_site_code', '=', line.site_code)], limit=1)
                    ahloa_details = self.env['ahloa.swap.smp.details'].search(
                        [('t_mobile_project_id', '=', line.project_id),
                         '|', ('task_name', 'ilike', '1555'), ('task_name', 'ilike', '1550')
                         ])
                    if ahloa_details:
                        actual_start_date = ahloa_details[0].mt_actualendtime
                    if subject:
                        mail_input.append({
                            'subject': ','.join(subject),
                            'site_code': line.site_code,
                            'market': line.market,
                            'gsd_pdm_email': line.gsd_pdm_email,
                            'pj_a3925_msl_pickup': pj_a3925_msl_pickup.pj_a3925_msl_pickup_finish or '',
                            'actual_start_date': actual_start_date or '',
                            'gc_company': line.gc_company,
                            'material_availability': line.material_availability or '',
                            'entitlement': line.entitlement,
                            'crane_requirement': line.crane_requirement or '',
                            'crane_available_date': line.crane_available_date or '',
                            'site_access': line.site_access or '',
                            'aging': days_difference,
                        })
                    gc_recom.clear()
                    subject.clear()
                else:
                    subject.append('GC Not Assigned - Pre-requisites Pending')
                    line.gc_material_pickup_status = 'GC Not Assignment & Pre-requisites Pending'

                    assigned = False
                    for key in gc_capacity_map:
                        gc_company_id, market = key
                        if market == line.market and gc_capacity_map[key] > 0:
                            gc_capacity_map[key] -= 1
                            gc_recom.append(gc_company_id)
                            gc_recom.append('- allocate this GC')
                            assigned = True
                            break
                    if not assigned:
                        gc_recom.append('No GC available for this market now')

                    pj_a3925_msl_pickup = self.env['tmo.ran.mbt.report.central'].search(
                        [('s_site_code', '=', line.site_code)], limit=1)
                    ahloa_details = self.env['ahloa.swap.smp.details'].search(
                        [('t_mobile_project_id', '=', line.project_id),
                         '|', ('task_name', 'ilike', '1555'), ('task_name', 'ilike', '1550')
                         ])
                    if ahloa_details:
                        actual_start_date = ahloa_details[0].mt_actualendtime
                    if subject:
                        mail_input.append({
                            'subject': ','.join(subject),
                            'site_code': line.site_code,
                            'market': line.market,
                            'gsd_pdm_email': line.gsd_pdm_email,
                            'pj_a3925_msl_pickup': pj_a3925_msl_pickup.pj_a3925_msl_pickup_finish or '',
                            'actual_start_date': actual_start_date or '',
                            'gc_company': '',
                            'material_availability': line.material_availability or '',
                            'entitlement': line.entitlement,
                            'crane_requirement': line.crane_requirement or '',
                            'crane_available_date': line.crane_available_date or '',
                            'site_access': line.site_access or '',
                            'aging': days_difference,
                            'gc_recom': ','.join(gc_recom),
                        })
                    gc_recom.clear()
                    subject.clear()

            elif 3 <= days_difference <= 7 and line.gc_company and gc_record and gc_record.day_wise_gc_capacity >= line.day_wise_gc_capacity:
                # print('elif 3 <= days_difference <= 7 and line.gc_company:')
                subject.append('Site Ready for Swap - GC can pick up the Material')
                line.gc_material_pickup_status = 'GC Material Pickup Pending - All Pre request Ready'

                pj_a3925_msl_pickup = self.env['tmo.ran.mbt.report.central'].search(
                    [('s_site_code', '=', line.site_code)], limit=1)
                ahloa_details = self.env['ahloa.swap.smp.details'].search(
                    [('t_mobile_project_id', '=', line.project_id),
                     '|', ('task_name', 'ilike', '1555'), ('task_name', 'ilike', '1550')
                     ])
                if ahloa_details:
                    actual_start_date = ahloa_details[0].mt_actualendtime
                if subject:
                    mail_input.append({
                        'subject': ','.join(subject),
                        'site_code': line.site_code,
                        'market': line.market,
                        'gsd_pdm_email': line.gsd_pdm_email,
                        'pj_a3925_msl_pickup': pj_a3925_msl_pickup.pj_a3925_msl_pickup_finish or '',
                        'actual_start_date': actual_start_date or '',
                        'gc_company': line.gc_company,
                        'material_availability': line.material_availability,
                        'entitlement': line.entitlement,
                        'crane_requirement': line.crane_requirement,
                        'crane_available_date': line.crane_available_date or '',
                        'site_access': line.site_access,
                        'aging': days_difference,
                    })
                gc_recom.clear()
                subject.clear()

            elif 3 <= days_difference <= 7 and not line.gc_company:
                # print('elif 3 <= days_difference <= 7 and not line.gc_company:')
                subject.append('GC Assignment Required')
                line.gc_material_pickup_status = 'GC Not Assigned for Material Pickup-  All checkpoints Ready'
                assigned = False
                for key in gc_capacity_map:
                    gc_company_id, market = key
                    if market == line.market and gc_capacity_map[key] > 0:
                        gc_capacity_map[key] -= 1
                        gc_recom.append(gc_company_id)
                        gc_recom.append('- allocate this GC')
                        assigned = True
                        break
                if not assigned:
                    gc_recom.append('No GC available for this market now')

                pj_a3925_msl_pickup = self.env['tmo.ran.mbt.report.central'].search(
                    [('s_site_code', '=', line.site_code)], limit=1)
                ahloa_details = self.env['ahloa.swap.smp.details'].search(
                    [('t_mobile_project_id', '=', line.project_id),
                     '|', ('task_name', 'ilike', '1555'), ('task_name', 'ilike', '1550')
                     ])
                if ahloa_details:
                    actual_start_date = ahloa_details[0].mt_actualendtime
                if subject:
                    mail_input.append({
                        'subject': ','.join(subject),
                        'site_code': line.site_code,
                        'market': line.market,
                        'gsd_pdm_email': line.gsd_pdm_email,
                        'pj_a3925_msl_pickup': pj_a3925_msl_pickup.pj_a3925_msl_pickup_finish or '',
                        'actual_start_date': actual_start_date or '',
                        'gc_company': '',
                        'material_availability': line.material_availability,
                        'entitlement': line.entitlement,
                        'crane_requirement': line.crane_requirement,
                        'crane_available_date': line.crane_available_date or '',
                        'site_access': line.site_access,
                        'aging': days_difference,
                        'gc_recom': ','.join(gc_recom),
                    })
                gc_recom.clear()
                subject.clear()
            elif days_difference <= 3 and not line.gc_company:
                # print('elif days_difference <= 3:')
                subject.append('Change Forecast Date (Forecast date <=3 days and GC not assigned for Material pickup)')
                line.gc_material_pickup_status = 'Change Forecast Data - GC Not Assigned for Material Pickup - forecast date is <=3 days'
                assigned = False
                for key in gc_capacity_map:
                    gc_company_id, market = key
                    if market == line.market and gc_capacity_map[key] > 0:
                        gc_capacity_map[key] -= 1
                        gc_recom.append(gc_company_id)
                        gc_recom.append('- allocate this GC')
                        assigned = True
                        break
                if not assigned:
                    gc_recom.append('No GC available for this market now')

                pj_a3925_msl_pickup = self.env['tmo.ran.mbt.report.central'].search(
                    [('s_site_code', '=', line.site_code)], limit=1)
                ahloa_details = self.env['ahloa.swap.smp.details'].search(
                    [('t_mobile_project_id', '=', line.project_id),
                     '|', ('task_name', 'ilike', '1555'), ('task_name', 'ilike', '1550')
                     ])
                if ahloa_details:
                    actual_start_date = ahloa_details[0].mt_actualendtime
                if subject:
                    mail_input.append({
                        'subject': ','.join(subject),
                        'site_code': line.site_code,
                        'market': line.market,
                        'gsd_pdm_email': line.gsd_pdm_email,
                        'pj_a3925_msl_pickup': pj_a3925_msl_pickup.pj_a3925_msl_pickup_finish or '',
                        'actual_start_date': actual_start_date or '',
                        'gc_company': '',
                        'material_availability': line.material_availability,
                        'entitlement': line.entitlement,
                        'crane_requirement': line.crane_requirement,
                        'crane_available_date': line.crane_available_date or '',
                        'site_access': line.site_access,
                        'aging': days_difference,
                        'gc_recom': ','.join(gc_recom),
                    })
                gc_recom.clear()
                subject.clear()
            elif days_difference >= 1 and line.gc_company:
                if gc_record and gc_record.day_wise_gc_capacity < line.day_wise_gc_capacity and line.gc_capacity_mail != True:
                    # print('elif days_difference >= 1 and line.gc_company:')
                    subject.append('Assigned GC is over utilised for Forcasted Date -  Change GC or Forcast Date')
                    line.gc_material_pickup_status = 'GC Assigned and No bandwidth on forcasted date - Change Forecast date or GC'
                    assigned = False
                    remaining_capacity = line.day_wise_gc_capacity  # Use a temporary variable

                    # First, try to allocate from the requested GC company itself (if available)
                    requested_key = (line.gc_company, line.market)
                    if requested_key in gc_capacity_map and gc_capacity_map[requested_key] > 0:
                        allocated = min(gc_capacity_map[requested_key], remaining_capacity)
                        gc_capacity_map[requested_key] -= allocated
                        remaining_capacity -= allocated
                        gc_recom.append(f'{line.gc_company} allocate {allocated}')
                        if remaining_capacity == 0:
                            assigned = True

                    # If still need capacity, try other companies in the same market
                    if remaining_capacity > 0:
                        for key in gc_capacity_map:
                            gc_company_id, market = key
                            if market == line.market and gc_company_id != line.gc_company and gc_capacity_map[key] > 0:
                                allocated = min(gc_capacity_map[key], remaining_capacity)
                                gc_capacity_map[key] -= allocated
                                remaining_capacity -= allocated
                                gc_recom.append(f'{gc_company_id} allocate {allocated}')
                                assigned = True
                                if remaining_capacity == 0:
                                    break

                    # If still not fully assigned
                    if not assigned or remaining_capacity > 0:
                        gc_recom.append('No GC available for this market now')

                    pj_a3925_msl_pickup = self.env['tmo.ran.mbt.report.central'].search(
                        [('s_site_code', '=', line.site_code)], limit=1)
                    ahloa_details = self.env['ahloa.swap.smp.details'].search(
                        [('t_mobile_project_id', '=', line.project_id),
                         '|', ('task_name', 'ilike', '1555'), ('task_name', 'ilike', '1550')
                         ])
                    if ahloa_details:
                        actual_start_date = ahloa_details[0].mt_actualendtime
                    if subject:
                        mail_input.append({
                            'subject': ','.join(subject),
                            'site_code': line.site_code,
                            'market': line.market,
                            'gsd_pdm_email': line.gsd_pdm_email,
                            'pj_a3925_msl_pickup': pj_a3925_msl_pickup.pj_a3925_msl_pickup_finish or '',
                            'actual_start_date': actual_start_date or '',
                            'gc_company': line.gc_company,
                            'material_availability': line.material_availability,
                            'entitlement': line.entitlement,
                            'crane_requirement': line.crane_requirement,
                            'crane_available_date': line.crane_available_date or '',
                            'site_access': line.site_access,
                            'aging': days_difference,
                            'gc_recom': ','.join(gc_recom),
                        })
                    gc_recom.clear()
                    subject.clear()

            # print(gc_capacity_map, 'Final gc_capacity_map')

        print(mail_input, 'mail_input')

        # Group entries by gsd_pdm_email
        grouped = defaultdict(list)
        for entry in mail_input:
            email = entry.get('gsd_pdm_email')
            subject = entry.get('subject')
            if subject == 'Site Ready for Swap - GC can pick up the Material':
                gc_company = entry.get('gc_company')
                get_gc_mail = self.env['gc.capacity.market'].search([('gc_company','ilike',gc_company)])
                if get_gc_mail.gc_mail:
                    cc.append(get_gc_mail.gc_mail)
            if email and subject:
                grouped[(email, subject)].append(entry)
            # grouped[entry['gsd_pdm_email']].append(entry)

        # Generate emails
        emails = {}
        for (email, subject), sites in grouped.items():
            emails[(email, subject)] = self.build_html_email(email, sites, subject,cc,final_process_ids)

    def build_html_email(self,email, sites,subj,cc,final_process_ids):
        mail_mail = self.env['mail.mail']
        html = f"""
        <html>
        <head>
        <style>
            table {{ border-collapse: collapse; width: 100%; font-family: Arial, sans-serif; }}
            th, td {{ border: 1px solid #ccc; padding: 8px; text-align: left; }}
            th {{ background-color: #f2f2f2; }}
        </style>
        </head>
        <body>
        <p>Dear {email.split('@')[0].replace('.', ' ').title()},</p>
        <p>Please find below the site details assigned under your responsibility:</p>

        <table>
            <tr>
                <th>Site ID</th>
                <th>Market</th>
                <th>GSD PM</th>
                <th>PJ(A 3925) MSL Pickup Date-Finish</th>
                <th>MS 1550 Construction start Actual</th>
                <th>Construction GC</th>
                <th>Material Availability at MSL</th>
                <th>Entitlement</th>
                <th>Crane Requirement</th>
                <th>Crane Availability Date</th>
                <th>Site Access</th>
                <th>Aging from Site Forecast details to today()</th>"""

        # Add inside the same <tr>
        if any(s.get('gc_recom') for s in sites):
            html += "<th>Recommended GC based on capacity Analysis</th>"

        html += "</tr>"  # Close header row properly

        # Data rows
        for s in sites:
            html += f"""
            <tr>
                <td>{s.get('site_code', '')}</td>
                <td>{s.get('market', '')}</td>
                <td>{s.get('gsd_pdm_email', '')}</td>
                <td>{s.get('pj_a3925_msl_pickup', '')}</td>
                <td>{s.get('actual_start_date', '')}</td>
                <td>{s.get('gc_company', '')}</td>
                <td>{s.get('material_availability', '')}</td>
                <td>{s.get('entitlement', '')}</td>
                <td>{s.get('crane_requirement', '')}</td>
                <td>{s.get('crane_available_date', '')}</td>
                <td>{s.get('site_access', '')}</td>
                <td>{s.get('aging', '')}</td>"""

            if any(s.get('gc_recom') for s in sites):
                html += f"<td>{s.get('gc_recom', '') if subj not in ['Site Ready for Swap - GC can pick up the Material','GC Assigned - Pre request site Pending'] else ''}</td>"

            html += "</tr>"

        html += """
        </table>
        <p>Kind regards,<br>Nokia GSD Nerve Center</p>
        </body>
        </html>
        """

        if subj == 'Site Ready for Swap - GC can pick up the Material':
            mail_values = {
                'subject': subj,
                'body_html': html,
                'email_from': 'digitalgsd.osdp@nokia.com',
                'email_to': ','.join(cc),
                'email_cc': email,
                'auto_delete': True,
                'model': 'ahloa.swap',
                'res_id': final_process_ids[0],  # Link to the specific record
                'author_id': self.env.user.partner_id.id  # The current user as author
            }
        else:
            mail_values = {
                'subject': subj,
                'body_html': html,
                'email_from': 'digitalgsd.osdp@nokia.com',
                'email_to': email,
                # 'email_cc': recipient,
                'auto_delete': True,
                'model': 'ahloa.swap',
                'res_id': final_process_ids[0],  # Link to the specific record
                'author_id': self.env.user.partner_id.id  # The current user as author
            }
        # Create the email
        _logger.info("Creating email with values: %s", mail_values)
        mail = mail_mail.create(mail_values)
        self._cr.commit()  # Commit the email to the DB
        _logger.info("Email record created with ID: %s and committed to DB", mail.id)
        # mail.sudo().send()  # Send the email immediately
        # Send the email
        try:
            mail.sudo().send()
            _logger.info("Email with ID %s sent successfully", mail.id)
        except Exception as e:
            _logger.exception("Failed to send email with ID %s: %s", mail.id, str(e))


class AhloaSwapSMPDetails(models.Model):
    _name = 'ahloa.swap.smp.details'
    _description = 'SMP Swap Project Details'


    smp_name = fields.Char(string="SMP Name")
    smp_id = fields.Char(string="SMP ID")
    t_mobile_project_id = fields.Char(string="T Mobile Project ID")
    implementationvendor = fields.Char()
    task_name = fields.Char()
    mt_plannedstarttime = fields.Datetime()
    mt_plannedendtime = fields.Datetime()
    mt_actualstarttime = fields.Datetime()
    mt_actualendtime = fields.Datetime()



class AhloaSwapSMPGRDateDetails(models.Model):
    _name = 'ahloa.swap.smp.gr.date.details'
    _description = 'SMP Swap GR Date Details'


    smp_id = fields.Char(string="SMP ID")
    gr_date = fields.Char()

    











    







    



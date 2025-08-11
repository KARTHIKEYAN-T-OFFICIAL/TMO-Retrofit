from odoo import models, fields, api

class TMOHSESupervision(models.Model):
    _name = 'tmo.hse.supervision'
    _description = 'TMO HSE Supervision'

    project = fields.Char()
    project_activity = fields.Char()
    nokia_market = fields.Char()
    project_task_delivery = fields.Char()
    priority = fields.Char()
    smp_id = fields.Char()
    ndpd_project_id = fields.Char()
    ndpd_module_id = fields.Char()
    ndpd_module_id_str = fields.Char()
    ndpd_project_id_str = fields.Char()
    site_id = fields.Char()
    site_type = fields.Char()
    site_count = fields.Integer()
    region = fields.Char()
    market = fields.Char()
    ndpd_milestone = fields.Char()
    ndpd_remarks = fields.Char()
    ndpd_status = fields.Char()
    shift_name = fields.Char()
    assignee = fields.Char()
    site_assigned_date = fields.Datetime()
    accept_date = fields.Datetime()
    market_request_initiator = fields.Char()
    project_name = fields.Char()
    task_type = fields.Char()
    planned_unplanned = fields.Char()
    activity_received_date = fields.Datetime()
    activity_completed_date = fields.Datetime()
    month = fields.Char()
    work_package = fields.Char()
    duration_time = fields.Char()
    stage = fields.Char()

    tmo_hse_basic_smpname = fields.Char()
    tmo_hse_basic_site_name = fields.Char()
    tmo_hse_basic_gc_name = fields.Char()
    tmo_hse_basic_customer_name = fields.Char('dd.dec.hse.basic.customer.name')
    tmo_gsd_hse_review_check_date = fields.Date()
    tmo_hse_engineer_name = fields.Text()
    tmo_region = fields.Char()
    tmo_market_name = fields.Char()
    tmo_market_cm_name = fields.Text()
    tmo_hse_status = fields.Text()

    tmo_hse_sm_ms13_actual_date = fields.Date()
    tmo_hse_sm_ms15_forecast_date = fields.Date()
    tmo_hse_sm_ms15_actual_date = fields.Date()
    tmo_hse_sm_ms16_actual_date = fields.Date()
    tmo_hse_sm_crew_lead_name = fields.Char()
    tmo_hse_sm_no_of_persons_working_at_site = fields.Integer()
    tmo_hse_sm_check_in_status = fields.Text()
    tmo_hse_sm_check_in_date = fields.Date()
    tmo_hse_sm_day_for_the_site = fields.Integer()
    tmo_hse_sm_checkin_action_status_crew_leadcontact = fields.Text()
    tmo_hse_sm_check_in_escalation_status = fields.Text()
    tmo_hse_sm_ppe_photo_available = fields.Text()
    tmo_hse_sm_ppe_validation = fields.Text()
    tmo_hse_sm_ndpd_aiml_status = fields.Text()
    tmo_hse_sm_ndpc_session_creation_status = fields.Text()
    tmo_hse_sm_ndpc_session_creation_date = fields.Date()
    tmo_hse_sm_jsa_completion_status = fields.Text()

    tmo_hse_fv_each_crew_ptid_status = fields.Text()
    tmo_hse_fv_check_out_date = fields.Date()
    tmo_hse_fv_hazard_lens_utlized = fields.Text()
    tmo_hse_fv_hazard_lens_action_status = fields.Text()
    tmo_hse_fv_hazard_lens_escalation_status = fields.Text()
    tmo_non_compliance_status = fields.Text()
    tmo_non_compliance_category = fields.Text()
    tmo_escalation_l1_to_gc = fields.Text()
    tmo_level_1_status = fields.Text()
    tmo_escalation_l2_to_cm = fields.Text()
    tmo_level_2_status = fields.Text()
    tmo_escalation_l3_to_pm = fields.Text()
    tmo_level_3_status = fields.Text()
    tmo_escalation_l4_pd_all_stakeholders_work_stop_notification = fields.Text()
    tmo_level_4_status = fields.Text()
    tmo_remarks = fields.Text()

    def migrate_tracker_to_supervision(self):
        mbt_records = self.env['tmo.ran.mbt.report.central'].search([])
        if not mbt_records:
            return
        site_codes = mbt_records.mapped('s_site_code')
        tracker_records = self.env['dd.activity.tracker'].search([('project_site_id.name', 'in', site_codes),
                                                    ('project_activity_id.display_name','=','TMO-HSE-Supervision')])
        if tracker_records:
            for data in tracker_records:
                self.env['tmo.hse.supervision'].create({
                    'project': data.project_id.name,
                    'project_activity': data.project_activity_id.display_name,
                    'nokia_market': data.project_nokia_market_id.name,
                    'project_task_delivery': data.project_task_delivery_id.name,
                    'priority': data.priority_id.name,
                    'smp_id': data.smp_id,
                    'site_id': data.project_site_id.name,
                    'site_type': data.project_site_type_id.name,
                    'site_count': data.site_count,
                    'region': data.region_id.name,
                    'market': data.market_id.name,
                    'shift_name': data.shift_id.name,
                    'assignee': data.assignee.name,
                    'site_assigned_date': data.site_assigned_date,
                    'accept_date': data.accept_datetime,
                    'market_request_initiator': data.market_request_initiator,
                    'project_name': data.project_name,
                    'task_type': data.task_type,
                    'planned_unplanned': data.planned_unplanned,
                    'activity_received_date': data.task_received_datetime,
                    'activity_completed_date': data.task_completed_datetime,
                    'month': data.month,
                    'work_package': data.work_package_id.name,
                    'duration_time': data.duration_date,
                    'stage': data.stage_id.name,
                    'tmo_hse_basic_smpname': data.ps_se_dec_hse_basic_smpname,
                    'tmo_hse_basic_site_name': data.ps_se_dec_hse_basic_site_name,
                    'tmo_hse_basic_gc_name': data.ps_se_dec_hse_basic_gc_name,
                    'tmo_hse_basic_customer_name': data.ps_se_dec_hse_basic_customer_name.name,
                    'tmo_gsd_hse_review_check_date': data.ps_se_gsd_hse_review_check_date,
                    'tmo_hse_engineer_name': data.ps_se_hse_engineer_name,
                    'tmo_region': data.ps_se_region,
                    'tmo_market_name': data.ps_se_market_name,
                    'tmo_market_cm_name': data.ps_se_market_cm_name,
                    'tmo_hse_status': data.ps_se_hse_status,
                    'tmo_hse_sm_ms13_actual_date': data.ps_se_dec_hse_sm_ms13_actual_date,
                    'tmo_hse_sm_ms15_forecast_date': data.ps_se_dec_hse_sm_ms15_forecast_date,
                    'tmo_hse_sm_ms15_actual_date': data.ps_se_dec_hse_sm_ms15_actual_date,
                    'tmo_hse_sm_ms16_actual_date': data.ps_se_dec_hse_sm_ms16_actual_date,
                    'tmo_hse_sm_crew_lead_name': data.ps_se_dec_hse_sm_crew_lead_name,
                    'tmo_hse_sm_no_of_persons_working_at_site': data.ps_se_dec_hse_sm_no_of_Persons_working_at_site,
                    'tmo_hse_sm_check_in_status': data.ps_se_dec_hse_sm_check_in_status,
                    'tmo_hse_sm_check_in_date': data.ps_se_dec_hse_sm_check_in_date,
                    'tmo_hse_sm_day_for_the_site': data.ps_se_dec_hse_sm_day_for_the_site,
                    'tmo_hse_sm_checkin_action_status_crew_leadcontact': data.ps_se_dec_hse_sm_checkin_action_status_crew_leadcontact,
                    'tmo_hse_sm_check_in_escalation_status': data.ps_se_dec_hse_sm_check_in_escalation_status,
                    'tmo_hse_sm_ppe_photo_available': data.ps_se_dec_hse_sm_ppe_photo_available,
                    'tmo_hse_sm_ppe_validation': data.ps_se_dec_hse_sm_ppe_validation,
                    'tmo_hse_sm_ndpd_aiml_status': data.ps_se_dec_hse_sm_ndpd_aiml_status,
                    'tmo_hse_sm_ndpc_session_creation_status': data.ps_se_dec_hse_sm_ndpc_session_creation_status,
                    'tmo_hse_sm_ndpc_session_creation_date': data.ps_se_dec_hse_sm_ndpc_session_creation_date,
                    'tmo_hse_sm_jsa_completion_status': data.ps_se_dec_hse_sm_jsa_completion_status,
                    'tmo_hse_fv_each_crew_ptid_status': data.ps_se_dec_hse_fv_each_crew_ptid_status,
                    'tmo_hse_fv_check_out_date': data.ps_se_dec_hse_fv_check_out_date,
                    'tmo_hse_fv_hazard_lens_utlized': data.ps_se_dec_hse_fv_hazard_lens_utlized,
                    'tmo_hse_fv_hazard_lens_action_status': data.ps_se_dec_hse_fv_hazard_lens_action_status,
                    'tmo_hse_fv_hazard_lens_escalation_status': data.ps_se_dec_hse_fv_hazard_lens_escalation_status,
                    'tmo_non_compliance_status': data.ps_se_non_compliance_status,
                    'tmo_non_compliance_category': data.ps_se_non_compliance_category,
                    'tmo_escalation_l1_to_gc': data.ps_se_escalation_l1_to_gc,
                    'tmo_level_1_status': data.ps_se_level_1_status,
                    'tmo_escalation_l2_to_cm': data.ps_se_escalation_l2_to_cm,
                    'tmo_level_2_status': data.ps_se_level_2_status,
                    'tmo_escalation_l3_to_pm': data.ps_se_escalation_l3_to_pm,
                    'tmo_level_3_status': data.ps_se_level_3_status,
                    'tmo_escalation_l4_pd_all_stakeholders_work_stop_notification': data.ps_se_escalation_l4_pd_all_stakeholders_work_stop_notification,
                    'tmo_level_4_status': data.ps_se_level_4_status,
                    'tmo_remarks': data.ps_se_remarks,
                })
                self._cr.commit()

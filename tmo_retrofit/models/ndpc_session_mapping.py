from odoo import models, fields, api
import logging
_logger = logging.getLogger(__name__)


class NDPCSessionMapping(models.Model):
    _name = 'ndpc.session.mapping'
    _description = 'NDPc Session Mapping'

    ndpc_session_id = fields.Char(string="NDPc Session ID")
    ndpc_session_name = fields.Char(string="NDPc Session Name")
    site_id = fields.Char(string="Site ID")
    smp_id = fields.Char(string="SMP ID")

    @api.model
    def run_both_migrations(self):
        try:
            self.migrate_form_answer()
            self.migrate_all_seassons()
            _logger.info("Both migrations completed successfully.")
        except Exception as e:
            _logger.error(f"Migration failed: {e}")

    @api.model
    def migrate_all_seassons(self):
        sourcemodel = self.env['dd.ndpc.all.sessions.report']
        mappingmodel = self.env['ndpc.session.mapping']
        targetmodel = self.env['tmo.ndpc.all.sessions.report']

        # Step 1: Truncate the target model
        targetmodel.search([]).unlink()
        _logger.info("[MIGRATION] Target model truncated.")

        # Step 2: Get valid session titles from mapping
        valid_session_names = set(mappingmodel.search([]).mapped('ndpc_session_name'))
        _logger.info(f"[MIGRATION] Found {len(valid_session_names)} valid session names from mapping.")

        # Step 3: Search source records with matching title
        raw_records = sourcemodel.search([('title', 'in', list(valid_session_names))])
        _logger.info(f"[MIGRATION] Found {len(raw_records)} source records with matching title.")

        inserted_count = 0
        skipped_count = 0

        for rec in raw_records:
            if rec.title not in valid_session_names:
                skipped_count += 1
                continue
            targetmodel.create({
                        'session_id': rec.session_id,
                        'title': rec.title,
                        'owner': rec.owner,
                        'generic_id': rec.generic_id,
                        'created_on': rec.created_on,
                        'last_activity': rec.last_activity,
                        'session_status': rec.session_status,
                        'review_status': rec.review_status,
                        'total': rec.total,
                        'coverage_percentage': rec.coverage_percentage,
                        'approved_percentage': rec.approved_percentage,
                        'rejected_percentage': rec.rejected_percentage,
                        'submitted_percentage': rec.submitted_percentage,
                        'approved_by_owner': rec.approved_by_owner,
                        'rejected_by_owner': rec.rejected_by_owner,
                        'approved_by_reviewer': rec.approved_by_reviewer,
                        'rejected_by_reviewer': rec.rejected_by_reviewer,
                        'approved_by_ai': rec.approved_by_ai,
                        'rejected_by_ai': rec.rejected_by_ai,
                        'submitted': rec.submitted,
                        'no_action': rec.no_action,
                        'pages': rec.pages,
                        'videos': rec.videos,
                        'images': rec.images,
                        'length': rec.length,
                        'days_active': rec.days_active,
                        'name_details': rec.name_details,
                        'sent_from': rec.sent_from,
                        'review_from': rec.review_from,
                        'review_to': rec.review_to,
                        'reviewer': rec.reviewer,
                        'session_details': rec.session_details,
                        'copy_of_id': rec.copy_of_id,
                        'site_id': rec.site_id,
                        'region': rec.region,
                        'market': rec.market,
                        'por': rec.por,
                        'special_project_code': rec.special_project_code,
                        'talonview_product_type': rec.talonview_product_type,
                        'customer': rec.customer,
                    })
            inserted_count += 1


        _logger.info(f"[MIGRATION] Completed. Inserted: {inserted_count}, Skipped: {skipped_count}")

    @api.model
    def migrate_form_answer(self):
        sourcemodel = self.env['dd.ndpc.form.answer.report']
        mappingmodel = self.env['ndpc.session.mapping']
        targetmodel = self.env['tmo.ndpc.form.answer.report']

        # Step 1: Truncate the target model
        targetmodel.search([]).unlink()
        _logger.info("[MIGRATION] Target model truncated.")

        # Step 2: Get valid session titles from mapping
        valid_session_names = set(mappingmodel.search([]).mapped('ndpc_session_name'))
        _logger.info(f"[MIGRATION] Found {len(valid_session_names)} valid session names from mapping.")

        # Step 3: Search source records with matching session_title
        raw_records = sourcemodel.search([('session_title', 'in', list(valid_session_names))])
        _logger.info(f"[MIGRATION] Found {len(raw_records)} source records with matching session_title.")

        inserted_count = 0
        skipped_count = 0

        for rec in raw_records:
            if rec.session_title not in valid_session_names:
                skipped_count += 1
                continue
            targetmodel.create({
                'session_id': rec.session_id,
                'session_owner': rec.session_owner,
                'session_title': rec.session_title,
                'form_id': rec.form_id,
                'form_name': rec.form_name,
                'form_question_id': rec.form_question_id,
                'form_question': rec.form_question,
                'form_tabs': rec.form_tabs,
                'form_answer': rec.form_answer,
                'comments': rec.comments,
                'who_answered_the_question': rec.who_answered_the_question,
                'generic_id': rec.generic_id,
                'form_answer_title': rec.form_answer_title,
                'form_answer_status_time': rec.form_answer_status_time,
                'who_changed_the_status': rec.who_changed_the_status,
                'form_answer_status': rec.form_answer_status,
                'page_url': rec.page_url,
                'page_size': rec.page_size,
                'latitude': rec.latitude,
                'longitude': rec.longitude,
                'customer': rec.customer,
            })
            inserted_count += 1

        _logger.info(f"[MIGRATION] Completed. Inserted: {inserted_count}, Skipped: {skipped_count}")


class TMONDPcAllSessionsReport(models.Model):
    _name = 'tmo.ndpc.all.sessions.report'
    _description = 'NDPc AllSessions Report'

    session_id = fields.Integer()
    title = fields.Char()
    owner = fields.Char()
    generic_id = fields.Integer()
    created_on = fields.Datetime()
    last_activity = fields.Datetime()
    session_status = fields.Char()
    review_status = fields.Char()
    total = fields.Integer()
    coverage_percentage = fields.Float()
    approved_percentage = fields.Float()
    rejected_percentage = fields.Float()
    submitted_percentage = fields.Float()
    approved_by_owner = fields.Integer()
    rejected_by_owner = fields.Integer()
    approved_by_reviewer = fields.Integer()
    rejected_by_reviewer = fields.Integer()
    approved_by_ai = fields.Integer()
    rejected_by_ai = fields.Integer()
    submitted = fields.Integer()
    no_action = fields.Integer()
    pages = fields.Integer()
    videos = fields.Integer()
    images = fields.Integer()
    length = fields.Char()
    days_active = fields.Integer()
    name_details = fields.Char()
    sent_from = fields.Char()
    review_from = fields.Char()
    review_to = fields.Char()
    reviewer = fields.Char()
    session_details = fields.Char()
    copy_of_id = fields.Char()
    site_id = fields.Char(string="SITE ID", help="SITE ID (Example: DA12345A)")
    region = fields.Char()
    market = fields.Char()
    por = fields.Char(string="POR")
    special_project_code = fields.Char()
    talonview_product_type = fields.Char()
    customer = fields.Char()

class TMONDPcFormAnswerReport(models.Model):
    _name = 'tmo.ndpc.form.answer.report'
    _description = 'NDPc Form Answer Report'

    session_id = fields.Integer()
    session_owner = fields.Char()
    session_title = fields.Char()
    form_id = fields.Integer()
    form_name = fields.Char()
    form_question_id = fields.Integer(index=True)
    form_question = fields.Char()
    form_tabs = fields.Char()
    form_answer = fields.Char()
    comments = fields.Char()
    who_answered_the_question = fields.Char()
    generic_id = fields.Integer()
    form_answer_title = fields.Datetime(string="Form Answer Time")
    form_answer_status_time = fields.Datetime(string="Status Change Time")
    who_changed_the_status = fields.Char()
    form_answer_status = fields.Integer(index=True)
    page_url = fields.Char()
    page_size = fields.Float()
    latitude = fields.Float()
    longitude = fields.Float()
    customer = fields.Char()

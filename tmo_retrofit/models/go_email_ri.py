from odoo import models, fields, api
from collections import defaultdict
import logging

_logger = logging.getLogger(__name__)

class GoEmailRI(models.Model):
    _name = 'go.email.ri'
    _description = 'Go Email RI'
    _rec_name = 's_site_code'

    pj_a3925_msl_pickup_finish = fields.Date('PJ(A 3925) MSL Pickup Date-Finish')
    mt_actualstarttime = fields.Date('MS 1899 All Planned technologies Integrated Actual')
    site_forecast_date = fields.Date('Site Forecast details (INTEGRATION DATE )')
    m_market = fields.Char('Market')
    s_site_code = fields.Char('Site Code')
    outage_approval = fields.Date('Outage Approval (Maintenance window Start time and End time)')
    work_order_number = fields.Char('WORK ORDER # - (Required more information & tool Access)')
    smp_id = fields.Char('WORK PACKAGE ( SMP ID)')
    gc_name = fields.Char('GC COMPANY')
    project_scope_of_work = fields.Char('Project / Scope of work')
    aging = fields.Integer('Aging from Site Forecast details to today()')
    email = fields.Char(compute='_compute_email')

    @api.depends('m_market')
    def _compute_email(self):
        for record in self:
            email_rec = self.env['market.supplier.email'].search([('name', 'ilike', record.m_market)], limit=1)
            record.email = email_rec.email if email_rec else False

    def send_email_ri(self):
        grouped = defaultdict(list)
        for record in self:
            if record.m_market:
                grouped[record.m_market].append(record)

        mail_mail = self.env['mail.mail']

        for market, records in grouped.items():
            recipient_email = records[0].email
            if not recipient_email:
                continue  # Skip if no email
            # Extract the part before the @
            local_part = recipient_email.split('@')[0]
            # Remove common suffixes like ".ext" if needed
            cleaned = local_part.replace('.ext', '')
            # Split by dot and capitalize each part
            name_parts = cleaned.split('.')
            full_name = ' '.join(part.capitalize() for part in name_parts)

            table_rows = ""
            for rec in records:
                table_rows += f"""
                <tr>
                <td>{rec.pj_a3925_msl_pickup_finish.strftime('%Y-%m-%d') if rec.pj_a3925_msl_pickup_finish else ''}</td>
                <td>{rec.mt_actualstarttime.strftime('%Y-%m-%d') if rec.mt_actualstarttime else ''}</td>
                <td>{rec.outage_approval if rec.outage_approval else ''}</td>
                <td>{rec.site_forecast_date.strftime('%Y-%m-%d') if rec.site_forecast_date else ''}</td>
                <td>{rec.m_market if rec.m_market else ''}</td>
                <td>{rec.s_site_code if rec.s_site_code else ''}</td>
                <td>{rec.work_order_number if rec.work_order_number else ''}</td>
                <td>{rec.smp_id if rec.smp_id else ''}</td>
                <td>{rec.gc_name if rec.gc_name else ''}</td>
                <td>{rec.project_scope_of_work if rec.project_scope_of_work else ''}</td>
                <td>{rec.aging if rec.aging else ''}</td>
                </tr>"""

            table_html = f"""
                        <table border="1" cellpadding="5" cellspacing="0" style="border-collapse: collapse; width: 50%;">
                            <tr>
                                <th>PJ(A 3925) MSL Pickup Date-Finish</th>
                                <th>MS 1899 All Planned Technologies Integrated Actual</th>
                                <th>Outage Approval (Maintenance window Start time and End time)</th>
                                <th>Site Forecast details (INTEGRATION DATE )</th>
                                <th>Market</th>
                                <th>Site ID</th>
                                <th>WORK ORDER # - (Required more information & tool Access)</th>
                                <th>WORK PACKAGE (SMP ID)</th>
                                <th>GC COMPANY</th>
                                <th>Project/Scope of work</th>
                                <th>Aging from Site Forecast Details to Today()</th>
                            </tr>
                            {table_rows}
                        </table>
                    """

            mail_values = {
                'subject': 'GC Picked up Material - Integration Forcast Pending',
                'body_html': f"""
                                        <p>Dear {full_name},</p>
                                        <p>Kindly find the below summary details,</p>
                                        {table_html}
    
                                        </br>
                                        </br>
                                        <p>Best Regards,<br/>Nokia GSD Nerve Center</p>
                                                                """,
                'email_from': 'digitalgsd.osdp@nokia.com',
                'email_to': recipient_email,
                # 'email_cc': ','.join(recipient),
                'auto_delete': True,
                'model': 'go.email.ri',
                'res_id': records[0].id,  # Link to the specific record
                'author_id': records[0].env.user.partner_id.id  # The current user as author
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

class GoEmailRIFCAvailable(models.Model):
    _name = 'go.email.ri.fc.available'
    _description = 'Go Email RI FC Available'
    _rec_name = 's_site_code'

    pj_a3925_msl_pickup_finish = fields.Date('PJ(A 3925) MSL Pickup Date-Finish')
    mt_actualstarttime = fields.Date('MS 1899 All Planned technologies Integrated Actual')
    outage_approval = fields.Date('Outage Approval (Maintenance window Start time and End time)')
    site_forecast_date = fields.Date('Site Forecast details (INTEGRATION DATE )')
    m_market = fields.Char('Market')
    s_site_code = fields.Char('Site Code')
    work_order_number = fields.Char('WORK ORDER # - (Required more information & tool Access)')
    smp_id = fields.Char('WORK PACKAGE ( SMP ID)')
    gc_name = fields.Char('GC COMPANY')
    project_scope_of_work = fields.Char('Project / Scope of work')
    aging = fields.Integer('Aging from Site Forecast details to today()')
    email = fields.Char(compute='_compute_email')

    @api.depends('m_market')
    def _compute_email(self):
        for record in self:
            email_rec = self.env['market.supplier.email'].search([('name', 'ilike', record.m_market)], limit=1)
            record.email = email_rec.email if email_rec else False

    def send_email_ri(self):
        grouped = defaultdict(list)
        for record in self:
            if record.m_market:
                grouped[record.m_market].append(record)

        mail_mail = self.env['mail.mail']

        for market, records in grouped.items():
            recipient_email = records[0].email
            if not recipient_email:
                continue  # Skip if no email
            # Extract the part before the @
            local_part = recipient_email.split('@')[0]
            # Remove common suffixes like ".ext" if needed
            cleaned = local_part.replace('.ext', '')
            # Split by dot and capitalize each part
            name_parts = cleaned.split('.')
            full_name = ' '.join(part.capitalize() for part in name_parts)

            table_rows = ""
            for rec in records:
                table_rows += f"""
                            <tr>
                <td>{rec.pj_a3925_msl_pickup_finish.strftime('%Y-%m-%d') if rec.pj_a3925_msl_pickup_finish else ''}</td>
                <td>{rec.mt_actualstarttime.strftime('%Y-%m-%d') if rec.mt_actualstarttime else ''}</td>
                <td>{rec.outage_approval if rec.outage_approval else ''}</td>
                <td>{rec.site_forecast_date.strftime('%Y-%m-%d') if rec.site_forecast_date else ''}</td>
                <td>{rec.m_market if rec.m_market else ''}</td>
                <td>{rec.s_site_code if rec.s_site_code else ''}</td>
                <td>{rec.work_order_number if rec.work_order_number else ''}</td>
                <td>{rec.smp_id if rec.smp_id else ''}</td>
                <td>{rec.gc_name if rec.gc_name else ''}</td>
                <td>{rec.project_scope_of_work if rec.project_scope_of_work else ''}</td>
                <td>{rec.aging if rec.aging else ''}</td>
                </tr>
            """

            table_html = f"""
                        <table border="1" cellpadding="5" cellspacing="0" style="border-collapse: collapse; width: 50%;">
                            <tr>
                                <th>PJ(A 3925) MSL Pickup Date-Finish</th>
                                <th>MS 1899 All Planned Technologies Integrated Actual</th>
                                <th>Outage Approval (Maintenance window Start time and End time)</th>
                                <th>Site Forecast details (INTEGRATION DATE )</th>
                                <th>Market</th>
                                <th>Site ID</th>
                                <th>WORK ORDER # - (Required more information & tool Access)</th>
                                <th>WORK PACKAGE (SMP ID)</th>
                                <th>GC COMPANY</th>
                                <th>Project/Scope of work</th>
                                <th>Aging from Site Forecast Details to Today()</th>
                            </tr>
                            {table_rows}
                        </table>
                    """

            mail_values = {
                'subject': 'GC Picked up Material - Integration Forcast Available - Pre Requisite Pending',
                'body_html': f"""
                                        <p>Dear {full_name},</p>
                                        <p>Kindly find the below summary details,</p>
                                        {table_html}
    
                                        </br>
                                        </br>
                                        <p>Best Regards,<br/>Nokia GSD Nerve Center</p>
                                                                """,
                'email_from': 'digitalgsd.osdp@nokia.com',
                'email_to': recipient_email,
                # 'email_cc': ','.join(recipient),
                'auto_delete': True,
                'model': 'go.email.ri.fc.available',
                'res_id': records[0].id,  # Link to the specific record
                'author_id': records[0].env.user.partner_id.id  # The current user as author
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


class GoEmailRICompleted(models.Model):
    _name = 'go.email.ri.completed'
    _description = 'Go Email RI Completed'
    _rec_name = 's_site_code'

    pj_a3925_msl_pickup_finish = fields.Date('PJ(A 3925) MSL Pickup Date-Finish')
    mt_actualstarttime = fields.Date('MS 1899 All Planned technologies Integrated Actual')
    outage_approval = fields.Date('Outage Approval (Maintenance window Start time and End time)')
    site_forecast_date = fields.Date('Site Forecast details (INTEGRATION DATE )')
    m_market = fields.Char('Market')
    s_site_code = fields.Char('Site Code')
    work_order_number = fields.Char('WORK ORDER # - (Required more information & tool Access)')
    smp_id = fields.Char('WORK PACKAGE ( SMP ID)')
    gc_name = fields.Char('GC COMPANY')
    project_scope_of_work = fields.Char('Project / Scope of work')
    aging = fields.Integer('Aging from Site Forecast details to today()')
    email = fields.Char(compute='_compute_email')

    @api.depends('m_market')
    def _compute_email(self):
        for record in self:
            email_rec = self.env['market.supplier.email'].search([('name', 'ilike', record.m_market)], limit=1)
            record.email = email_rec.email if email_rec else False

    def send_email_ri(self):
        grouped = defaultdict(list)
        for record in self:
            if record.m_market:
                grouped[record.m_market].append(record)

        mail_mail = self.env['mail.mail']

        for market, records in grouped.items():
            recipient_email = records[0].email
            if not recipient_email:
                continue  # Skip if no email
            # Extract the part before the @
            local_part = recipient_email.split('@')[0]
            # Remove common suffixes like ".ext" if needed
            cleaned = local_part.replace('.ext', '')
            # Split by dot and capitalize each part
            name_parts = cleaned.split('.')
            full_name = ' '.join(part.capitalize() for part in name_parts)

            table_rows = ""
            for rec in records:
                table_rows += f"""
                                    <tr>
                    <td>{rec.pj_a3925_msl_pickup_finish.strftime('%Y-%m-%d') if rec.pj_a3925_msl_pickup_finish else ''}</td>
                    <td>{rec.mt_actualstarttime.strftime('%Y-%m-%d') if rec.mt_actualstarttime else ''}</td>
                    <td>{rec.outage_approval if rec.outage_approval else ''}</td>
                    <td>{rec.site_forecast_date.strftime('%Y-%m-%d') if rec.site_forecast_date else ''}</td>
                    <td>{rec.m_market if rec.m_market else ''}</td>
                    <td>{rec.s_site_code if rec.s_site_code else ''}</td>
                    <td>{rec.work_order_number if rec.work_order_number else ''}</td>
                    <td>{rec.smp_id if rec.smp_id else ''}</td>
                    <td>{rec.gc_name if rec.gc_name else ''}</td>
                    <td>{rec.project_scope_of_work if rec.project_scope_of_work else ''}</td>
                    <td>{rec.aging if rec.aging else ''}</td>
                    </tr>"""

            table_html = f"""
                        <table border="1" cellpadding="5" cellspacing="0" style="border-collapse: collapse; width: 50%;">
                            <tr>
                                <th>PJ(A 3925) MSL Pickup Date-Finish</th>
                                <th>MS 1899 All Planned Technologies Integrated Actual</th>
                                <th>Outage Approval (Maintenance window Start time and End time)</th>
                                <th>Site Forecast details (INTEGRATION DATE )</th>
                                <th>Market</th>
                                <th>Site ID</th>
                                <th>WORK ORDER # - (Required more information & tool Access)</th>
                                <th>WORK PACKAGE (SMP ID)</th>
                                <th>GC COMPANY</th>
                                <th>Project/Scope of work</th>
                                <th>Aging from Site Forecast Details to Today()</th>
                            </tr>
                            {table_rows}
                        </table>
                    """

            mail_values = {
                'subject': 'GC Picked up and all Pre - Requisites completed',
                'body_html': f"""
                            <p>Dear {full_name},</p>
                            <p>Kindly find the below summary details,</p>
                            {table_html}
    
                            </br>
                            </br>
                            <p>Best Regards,<br/>Nokia GSD Nerve Center</p>
                                                    """,
                'email_from': 'digitalgsd.osdp@nokia.com',
                'email_to': recipient_email,
                # 'email_cc': ','.join(recipient),
                'auto_delete': True,
                'model': 'go.email.ri.completed',
                'res_id': records[0].id,  # Link to the specific record
                'author_id': records[0].env.user.partner_id.id  # The current user as author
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

class MarketSupplierEmail(models.Model):
    _name = 'market.supplier.email'
    _description = 'Market Supplier Email'

    name = fields.Char()
    email = fields.Char()
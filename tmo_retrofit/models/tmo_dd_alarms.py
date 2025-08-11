from odoo import models, fields, api

class TMODDAlarms(models.Model):
    _name = 'tmo.dd.alarms'
    _description = 'TMO DD Alarms'

    oss = fields.Char('OSS')
    start_datetime = fields.Datetime('Start Date')
    cancel_datetime = fields.Datetime('Cancel Date')
    consec_nbr = fields.Char('Consec NBR')
    mrbts = fields.Char('MRBTS')
    dn = fields.Char('DN')
    bts_name = fields.Char('BTS Name')
    alarm_number = fields.Char('Alarms No.')
    severity = fields.Char('Severity')
    alarm_type = fields.Char('Alarm Type')
    text = fields.Text('Text')
    supplementary_info = fields.Text('Supplementary Info')
    diagnostic_info = fields.Text('Diagnostic Info')
    active_until = fields.Datetime('Active Until')
    duration = fields.Char('Duration')

    def migrate_alarms(self):
        mbt_records = self.env['tmo.ran.mbt.report.central'].search([])
        if not mbt_records:
            return
        mbt_site_codes  = mbt_records.mapped('s_site_code')
        site_codes = set(mbt_site_codes )  # use set for fast lookup
        alarms_records = self.env['dd.alarms'].search([])
        if alarms_records:
            for data in alarms_records:
                trimmed_bts_name = data.bts_name[-8:] if data.bts_name else ''
                if trimmed_bts_name in site_codes:
                    self.env['tmo.dd.alarms'].create({
                        'oss': data.oss,
                        'start_datetime': data.start_datetime,
                        'cancel_datetime': data.cancel_datetime,
                        'consec_nbr': data.consec_nbr,
                        'mrbts': data.mrbts,
                        'dn': data.dn,
                        'bts_name': trimmed_bts_name,
                        'alarm_number': data.alarm_number,
                        'severity': data.severity,
                        'alarm_type': data.alarm_type,
                        'text': data.text,
                        'supplementary_info': data.supplementary_info,
                        'diagnostic_info': data.diagnostic_info,
                        'active_until': data.active_until,
                        'duration': data.duration,
                    })
                    self._cr.commit()

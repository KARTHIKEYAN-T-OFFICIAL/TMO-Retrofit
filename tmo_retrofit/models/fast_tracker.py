import requests
import pandas as pd
from io import BytesIO
from sqlalchemy import create_engine
from odoo import models, fields


class FastTracker(models.Model):
    _name = 'fast.tracker'
    _description = 'FAST Tracker'

    market = fields.Char(string="Market")
    region = fields.Char(string="Region")
    site_id = fields.Char(string="Site ID")
    integration_date = fields.Date(string="Integration Date")
    scope = fields.Char(string="Scope")
    data_test = fields.Char(string="Data Test")
    five_g_call_test = fields.Char(string="5G Call Test")
    sn_of_ahloa = fields.Char(string="SN# Of AHLOA")
    sn_of_ahlob = fields.Char(string="SN# Of AHLOB")
    fourtyeight_hours_monitering_done = fields.Char(string="48HRS Monitering Done")
    site_outage = fields.Char(string="Site Outage (Mins)")
    fe_company = fields.Char(string="FE Company")
    fe_name_contact = fields.Char(string="FE Name/Contact")
    notes_or_troubleshooting = fields.Char(string="Notes/Troubleshooting")
    go_email_responsibility = fields.Char(string="Go-Email/Responsibility")


class IngestionJobFastTracker(models.Model):
    _inherit = "nokia_data_ingestion.job"

    def custom_trigger_scheduler(self):
        self.sudo().trigger_scheduler()

    def run_through_custom_logic(self, job_tracker_id, common_logs):
        """Run through custom logic"""
        result = super(IngestionJobFastTracker, self).run_through_custom_logic(job_tracker_id, common_logs)
        if self.custom_logic_method == "FAST Tracker":
            self.job_fast_tracker(job_tracker_id, common_logs)
        return result


    def get_sharepoint_list_headers(self,site_url,headers):
        """
        site_url: base SharePoint site url (e.g. https://yourtenant.sharepoint.com/sites/yoursite)
        list_name: name of your SharePoint list
        headers: dict of HTTP headers including Authorization & Accept (usually 'application/json;odata=verbose')
        """
        fields_endpoint = site_url
        response = requests.get(fields_endpoint, headers=headers)
        if response.status_code == 200:
            fields_json = response.json()
            columns = []
            for field in fields_json.get('value', []):
                # Filter out system/internal or hidden fields if needed
                if not field.get('Hidden') and not field.get('ReadOnlyField'):
                    columns.append({
                        'InternalName': field['InternalName'],
                        'DisplayName': field['Title']
                    })
            return columns
        else:
            raise Exception(f"Failed to get list fields. Status code: {response.status_code}")


    def job_fast_tracker(self, job_tracker_rec, common_logs):

        """Method to ingest data from SharePoint List"""
        sp_obj = self.get_sharepoint_info(self.data_source_id, common_logs)
        job_tracker_rec.query_last_call = fields.Datetime.now()
        common_logs.append("- %s [INFO] Source SharePoint List -> Target DB Ingestion Started" % fields.Datetime.now())
        list_headers = f"{sp_obj.url}/sites/{sp_obj.site_name}/_api/web/lists/GetByTitle('{sp_obj.file_name}')/fields"

        columns = self.get_sharepoint_list_headers(list_headers, headers=sp_obj.header)
        for col in columns:
            print(f"InternalName: {col['InternalName']}, DisplayName: {col['DisplayName']}")



        list_endpoint = f"{sp_obj.url}/sites/{sp_obj.site_name}/_api/web/lists/GetByTitle('{sp_obj.file_name}')/items"
        try:
            response =  requests.get(list_endpoint, headers=sp_obj.header)
            if response.status_code == 200:


                json_data = response.json().get('value', [])
                df = pd.DataFrame(json_data)

                print(df["Title"])


                print("DEBUG >> Raw SharePoint columns:", df.columns.tolist())


                column_mapping = {
                    'Market': 'market',
                    'Region': 'region',
                    'Title': 'site_id',
                    'SwapComplete': 'integration_date',
                    'Scope': 'scope',
                    'Test': 'data_test',
                    'OData__x0035_GCalltest': 'five_g_call_test',
                    'SN_x0023_ofFaultyHW': 'sn_of_ahloa',
                    'SN_x0023_ofReplacedHW': 'sn_of_ahlob',
                    'OData__x0034_8HRSMonitoringDone': 'fourtyeight_hours_monitering_done',
                    'SiteOutage_x0028_Mins_x0029_': 'site_outage',
                    'FEName': 'fe_company',
                    'FEContact': 'fe_name_contact',
                    'Notes_x002f_Troubleshooting': 'notes_or_troubleshooting',
                    'Go_x002d_Email_x002f_Responsibil': 'go_email_responsibility'
                }

                                


                df = df.rename(columns=column_mapping)

                
                df = df[list(column_mapping.values())]  # Keep only required columns



                # Optional: Clean old records
                self.env.cr.execute("DELETE FROM fast_tracker;")

                # Insert data into PostgreSQL table fast_tracker
                target_db_obj = job_tracker_rec.get_psql_server_info(self.target_source_id, common_logs)
                engine = create_engine(f"postgresql://{target_db_obj.user}:{target_db_obj.password}@{target_db_obj.host}:{target_db_obj.port}/{target_db_obj.database}")
                df.to_sql('fast_tracker', con=engine, if_exists='append', index=False)




                common_logs.append("- %s [INFO] SharePoint List data successfully ingested to fast_tracker" % fields.Datetime.now())
            else:
                raise Exception(f"Failed to fetch list data. Status Code: {response.status_code}")

        except Exception as err:
            raise Exception("Error during FAST Tracker SharePoint List ingestion", err)


# models/nap_api_back_data.py

from odoo import models, fields, api
import requests
from datetime import datetime
import logging
from odoo.exceptions import UserError, ValidationError
import urllib3
_logger = logging.getLogger(__name__) 



class RetrofitNAPAPIData(models.Model):
    _name = 'tmo.retrofit.nap.api.back.data'
    _description = 'Retrofit NAP API Backend Data'

    api_id = fields.Char(string='API ID')
    bts_id = fields.Char(string='BTS ID')
    hardware_type = fields.Char(string='Hardware Type')
    dn = fields.Char(string='DN')
    product_code = fields.Char(string='Product Code')
    product_name = fields.Char(string='Product Name')
    serial_number = fields.Char(string='Serial Number')
    operational_status = fields.Char(string='Operational Status')
    vertical_position = fields.Char(string='Vertical Position')
    horizontal_position = fields.Char(string='Horizontal Position')
    first_seen = fields.Datetime(string='First Seen')
    last_seen = fields.Datetime(string='Last Seen')
    status = fields.Char(string='Status')
    netact = fields.Char(string='NetAct')
    region = fields.Char(string='Region')
    market = fields.Char(string='Market')
    site = fields.Char(string='Site')
    category = fields.Char(string='Category')


    @api.model
    def fetch_nap_api_data(self):

        self.env.cr.execute("TRUNCATE TABLE tmo_retrofit_nap_api_back_data RESTART IDENTITY CASCADE")
        
        api_headers = {"Content-Type": "application/json"}
        params = [{"productname": "AHLOA"},{"productname": "AHLOB"}]
        url = "https://naf-api.int.net.nokia.com/installbase/"

        
        for param in params:
            
            try:
                urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)
                response = requests.get(url, headers=api_headers,params=param,verify=False)
            except requests.exceptions.RequestException as e:
                raise UserError(f"API request failed: {str(e)}")
            if response.status_code == 200:
                lines = response.text.strip().split('\n')
                headers = lines[0].split(',')
                count = 1
                
                _logger.info("Total Count:(%s)- (%s)",param,len(lines))
                
                for line in lines[1:]:
                    values = line.split(',')
                    data = dict(zip(headers, values))
        
                    # Convert datetime fields
                    def parse_date(date_str):
                        try:
                            return datetime.strptime(date_str, '%Y-%m-%d %H:%M:%S')
                        except Exception:
                            return False
        
                    self.create({
                        'api_id': data.get('id'),
                        'bts_id': data.get('bts_id'),
                        'hardware_type': data.get('hardware_type'),
                        'dn': data.get('dn'),
                        'product_code': data.get('product_code'),
                        'product_name': data.get('product_name'),
                        'serial_number': data.get('serial_number'),
                        'operational_status': data.get('operational_status'),
                        'vertical_position': data.get('vertical_position'),
                        'horizontal_position': data.get('horizontal_position'),
                        'first_seen': parse_date(data.get('first_seen')),
                        'last_seen': parse_date(data.get('last_seen')),
                        'status': data.get('status'),
                        'netact': data.get('netact'),
                        'region': data.get('region'),
                        'market': data.get('market'),
                        'site': data.get('site'),
                        'category': data.get('category'),
                    })
                    self.env.cr.commit()
                    count += 1
                    _logger.info("Inserted %s rows successfully: API id (%s)",count,data.get('id'))

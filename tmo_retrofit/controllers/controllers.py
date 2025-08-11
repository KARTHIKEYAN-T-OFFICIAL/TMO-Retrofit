# -*- coding: utf-8 -*-
# from odoo import http


# class TmoRetrofit(http.Controller):
#     @http.route('/tmo_retrofit/tmo_retrofit', auth='public')
#     def index(self, **kw):
#         return "Hello, world"

#     @http.route('/tmo_retrofit/tmo_retrofit/objects', auth='public')
#     def list(self, **kw):
#         return http.request.render('tmo_retrofit.listing', {
#             'root': '/tmo_retrofit/tmo_retrofit',
#             'objects': http.request.env['tmo_retrofit.tmo_retrofit'].search([]),
#         })

#     @http.route('/tmo_retrofit/tmo_retrofit/objects/<model("tmo_retrofit.tmo_retrofit"):obj>', auth='public')
#     def object(self, obj, **kw):
#         return http.request.render('tmo_retrofit.object', {
#             'object': obj
#         })

# -*- coding: utf-8 -*-
from odoo import api,fields,models
import calendar
import datetime
from datetime import timedelta

class CrmLead(models.Model):
    """
        Inherited Model of crm.lead where function to
        get tile contents for CRM Dashboard is implemented.
    """
    _inherit = 'crm.lead'

    @api.model
    def filter_data(self,filter):
        today = fields.date.today()
        filter_data = dict()
        if filter == 'quarterly':
            quarter_start_month = (today.month - 1) // 3 * 3 + 1
            quarter_start_date = datetime.date(
                today.year, quarter_start_month, 1)
            filter_data['start'] = quarter_start_date
            filter_data['end'] = today

        elif filter == 'weekly':
            filter_data['start'] = today - timedelta(days=today.weekday())
            filter_data['end'] = today

        elif filter == 'monthly':
            filter_data['start'] = today.replace(day=1)
            filter_data['end'] = today

        elif filter == 'yearly':
            filter_data['start'] = today.replace(month=1, day=1)
            filter_data['end'] = today

        return filter_data

    def filter_leads(self,filter,leads):
        data = self.filter_data(filter)
        start = data['start']
        end = data['end']
        leads = leads.filtered(lambda r: r.create_date.date() >= start and
                                         r.create_date.date() <= end)

        return leads

    def filter_invoices(self,filter,invoices):
        data = self.filter_data(filter)
        start = data['start']
        end = data['end']
        invoices = invoices.filtered(lambda r: r.create_date.date() >= start and
                                         r.create_date.date() <= end)

        return invoices

    @api.model
    def get_tiles_data(self,filter):
        company_id = self.env.company
        if self.env.user.has_group('crm_dashboard.crm_manager_access'):
            leads = self.sudo().search([('company_id', 'in',
                                         [False,company_id.id])])

            lost_leads = self.sudo().search([('active', '=', False),
                                      ('automated_probability', '=', 0)])

            won_leads = self.sudo().search([('stage_id', '=', 4)])
        else:
            leads = self.search([('company_id', '=', company_id.id),
                                 ('user_id', '=', self.env.user.id)])

            lost_leads = self.search([('user_id', '=', self.env.user.id),
                                    ('active', '=', False),
                                    ('automated_probability', '=', 0)])

            won_leads = self.search([('user_id', '=', self.env.user.id),
                                     ('stage_id','=',4)])

        invoices = self.env['account.move'].search([('user_id', '=',
                                                     self.env.user.id)])
        if filter != 'empty':
            leads = self.filter_leads(filter,leads)
            lost_leads = self.filter_leads(filter,lost_leads)
            won_leads = self.filter_leads(filter,won_leads)
            invoices = self.filter_invoices(filter,invoices)
        my_leads = leads.filtered(lambda r: r.type == 'lead')
        my_opportunity = leads.filtered(lambda r: r.type == 'opportunity')
        currency = company_id.currency_id.symbol
        total_won_leads = len(won_leads)
        total_lost_leads = len(lost_leads)
        if len(my_leads) > 0:
            win_ratio = round((total_won_leads/len(leads)) * 100,2)
        else:
            win_ratio = 0
        expected_revenue = sum(my_opportunity.mapped('expected_revenue'))
        expected_revenue_converted = f"{round(expected_revenue / 1000, 2)}K"
        total_revenue = sum(invoices.mapped('amount_total'))
        total_revenue_converted = f"{round(total_revenue / 1000, 2)}K"

        return {
            'total_leads': len(my_leads),
            'total_opportunity': len(my_opportunity),
            'expected_revenue': expected_revenue_converted,
            'currency': currency,
            'total_revenue' : total_revenue_converted,
            'win_ratio' : win_ratio,
            'total_won_leads' : total_won_leads,
            'total_lost_leads' : total_lost_leads,
        }

    @api.model
    def get_lost_graph_data(self,filter):
        today = fields.date.today()
        user_id = self.env.user.id

        domain = [
            ('user_id', '=', user_id),
            ('active', 'in', [True, False]),
            ('automated_probability', '=', 0),
        ]
        leads = self.search(domain)
        period = self.filter_data(filter)
        start, end = period['start'], period['end']

        leads = leads.filtered(lambda r: r.date_closed and
                                         start <= r.date_closed.date() <= end)
        lost_leads = len(leads.filtered(lambda l: l.type == "lead"))
        lost_opps = len(leads.filtered(lambda l: l.type == "opportunity"))

        if filter == 'quarterly':
            label = (f"Month {start.strftime('%B %Y')} → "
                     f"{end.strftime('%B %Y')}")
        elif filter == 'weekly':
            label = (f"Week {start.strftime('%Y-%m-%d')} → "
                     f"{end.strftime('%Y-%m-%d')}")
        elif filter == 'monthly':
            label = today.strftime('%B %Y')
        elif filter == 'yearly':
            label = today.strftime('%Y')
        else:
            label = "Period"

        return [{
            'label': label,
            'lost_leads': lost_leads,
            'lost_opps': lost_opps,
        }]

    @api.model
    def get_activity_graph_data(self, filter):
        user_id = self.env.user.id
        params = [user_id]

        query = """
                    SELECT activity.name ->> 'en_US' as label,COUNT(*) 
                    as done_activities FROM crm_activity_report as crm
                    INNER JOIN mail_activity_type as activity
                    on crm.mail_activity_type_id = activity.id
                    WHERE crm.user_id = %s AND crm.active = true
                    
                """
        period = self.filter_data(filter)
        start, end = period['start'], period['end']
        query += (""" AND crm.date >= %s AND crm.date <= 
        %s """)
        params.extend([start, end])
        query += """GROUP BY activity.name ->> 'en_US'
                    ORDER BY activity.name ->> 'en_US';"""

        self.env.cr.execute(query, params)
        return self.env.cr.dictfetchall()

    @api.model
    def get_medium_graph_data(self, filter):
        user_id = self.env.user.id
        params = [user_id]
        query = """
                    SELECT utm.name AS label, COUNT(*) as count FROM 
                    crm_lead AS crm INNER JOIN utm_medium as utm  ON 
                    crm.medium_id = utm.id WHERE user_id = %s AND 
                    crm.active = true
                """

        if filter != 'empty':
            period = self.filter_data(filter)
            start, end = period['start'], period['end']
            query += (""" AND crm.create_date >= %s AND crm.create_date <= 
            %s """ )
            params.extend([start,end])

        query += """GROUP BY utm.name ORDER BY utm.name;"""

        self.env.cr.execute(query, params)
        return self.env.cr.dictfetchall()

    @api.model
    def get_campaign_graph_data(self, filter):
        user_id = self.env.user.id
        params = [user_id]
        query = """
                        SELECT utm.name AS label, COUNT(*) as count FROM 
                        crm_lead AS crm INNER JOIN utm_campaign as utm  ON 
                        crm.campaign_id = utm.id WHERE crm.user_id = %s 
                        AND crm.active = true
                    """

        period = self.filter_data(filter)
        start, end = period['start'], period['end']
        query += (""" AND crm.create_date >= %s AND crm.create_date <= 
            %s """)
        params.extend([start, end])
        query += """GROUP BY utm.name ORDER BY utm.name;"""

        self.env.cr.execute(query, params)
        return self.env.cr.dictfetchall()

    @api.model
    def get_table_data(self,filter):
        user_id = self.env.user.id
        params = [user_id]
        query = """
                   SELECT to_char(create_date, 'Month') as month,COUNT(*) 
                   as count FROM crm_lead WHERE user_id = %s AND active = true
                   
                """

        period = self.filter_data(filter)
        start, end = period['start'], period['end']
        query += (""" AND create_date >= %s AND create_date <= 
                %s """)
        params.extend([start, end])

        query += """
                   GROUP BY to_char(create_date, 'Month')
                   ORDER BY MIN(create_date);
                   
                """

        self.env.cr.execute(query, params)
        return self.env.cr.dictfetchall()

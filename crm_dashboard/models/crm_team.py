# -*- coding: utf-8 -*-
from odoo import fields,models

class CrmTeam(models.Model):
    """
        Inherited Model of crm.team where extra field
        to_quotation_lead_state is added.
    """
    _inherit = 'crm.team'

    to_quotation_lead_state_id = fields.Many2one('crm.stage',
                                              domain=[('name','!=','New')])

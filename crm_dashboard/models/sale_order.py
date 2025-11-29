# -*- coding: utf-8 -*-
# -*- coding: utf-8 -*-

from odoo import fields,models

class SaleOrder(models.Model):
    """
        Inherited Model of sale.order where the logic to convert the state in
        sales team when converted to quotation is added.
    """
    _inherit = 'sale.order'

    def action_confirm(self):
        """
            Override the original method to implement the state change logic
        """
        res = super().action_confirm()
        if self.opportunity_id:
            to_state = self.opportunity_id.team_id.to_quotation_lead_state_id
            if to_state and self.opportunity_id.stage_id != to_state.id:
                self.opportunity_id.stage_id = to_state.id

        return res
